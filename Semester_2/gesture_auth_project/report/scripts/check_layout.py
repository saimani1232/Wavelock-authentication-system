"""Page-by-page layout audit of the report PDF: blank space, figures pushed to the next page, list/TOC page checks."""
import io, re, sys
import pymupdf as fitz
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

pdf = sys.argv[1]
d = fitz.open(pdf)
H = d[0].rect.height
BOTTOM = H - 2.0 / 2.54 * 72          # bottom margin 2.0 cm
TOP = 1.5 / 2.54 * 72 + 40            # below header line (page number)


def blocks(pg):
    out = []
    for b in pg.get_text("dict")["blocks"]:
        y0, y1 = b["bbox"][1], b["bbox"][3]
        if y1 < TOP - 10:                # page-number header
            continue
        if b["type"] == 1:
            out.append(("img", y0, y1, ""))
        else:
            t = " ".join(s["text"] for l in b["lines"] for s in l["spans"]).strip()
            if t:
                out.append(("txt", y0, y1, t))
    # vector drawings (tables, figure borders) count as content too
    for dr in pg.get_drawings():
        r = dr["rect"]
        if r.y1 > TOP - 10 and r.height < 700:
            out.append(("drw", r.y0, r.y1, ""))
    return sorted(out, key=lambda x: x[1])


BODY0 = next(i for i, pg in enumerate(d) if re.search(r"CHAPTER\s+1\b", pg.get_text()[:80]))
cap_page = {}
head_page = {}
report = []
for i, pg in enumerate(d):
    bl = blocks(pg)
    if not bl:
        report.append((i + 1, "EMPTY PAGE", 0)); continue
    last = max(b[2] for b in bl)
    free = BOTTOM - last
    txt = pg.get_text() if i >= BODY0 else ""
    for m in re.finditer(r"(Figure|Table) (\d+\.\d+): ", txt):
        cap_page.setdefault((m.group(1), m.group(2)), i + 1)
    for pb in pg.get_text("dict")["blocks"] if txt else []:
        if pb["type"] == 0:
            line = " ".join(s["text"] for l in pb["lines"] for s in l["spans"]).strip()
            m = re.match(r"^(\d+\.\d+(?:\.\d+)?)\s+[A-Z]", line)
            if m and len(pb["lines"]) <= 2 and len(line) < 95 and not line.endswith("."):
                head_page.setdefault(m.group(1), i + 1)
    for m in re.finditer(r"CHAPTER\s+(\d+)\b", txt[:80]):
        head_page.setdefault("ch" + m.group(1), i + 1)
    nxt = blocks(d[i + 1]) if i + 1 < len(d) else []
    first_next = nxt[0] if nxt else None
    starts_with_img = bool(first_next and first_next[0] == "img")
    starts_chapter = "CHAPTER" in d[i + 1].get_text()[:40] if i + 1 < len(d) else True
    report.append((i + 1, f"free {free / 72 * 2.54:4.1f} cm" + (" | next page starts with FIGURE" if starts_with_img else "")
                   + (" | next = new chapter/part" if starts_chapter else ""), free))

print("== pages with > 4 cm free at the bottom ==")
for p, msg, free in report:
    if free > 4 / 2.54 * 72 or msg == "EMPTY PAGE":
        # height of the figure that opens the next page (image + caption)
        extra = ""
        if "FIGURE" in msg:
            nb = blocks(d[p])
            img = next(b for b in nb if b[0] == "img")
            cap = next((b for b in nb if b[0] == "txt" and b[3].startswith("Figure")), None)
            need = (cap[2] if cap else img[2]) - img[1] + 12
            extra = f" | figure+caption needs {need / 72 * 2.54:4.1f} cm"
        print(p, msg + extra)

# list pages: read the List of Tables / Figures tables and the contents
print("\n== list / contents checks ==")
lists = {}
for i, pg in enumerate(d[:20]):
    t = pg.get_text()
    if "LIST OF TABLES" in t or "LIST OF FIGURES" in t:
        kind = "Table" if "LIST OF TABLES" in t else "Figure"
        rows = re.findall(r"^(\d+\.\d+)\n(.+?)\n(\d+)$", t, re.M | re.S)
        # table cells come out as num / title (maybe 2 lines) / page
        cells = [l.strip() for l in t.split("\n") if l.strip()]
        k = 0
        while k < len(cells):
            if re.fullmatch(r"\d+\.\d+", cells[k]):
                j = k + 1
                while j < len(cells) and not re.fullmatch(r"\d+", cells[j]):
                    j += 1
                if j < len(cells):
                    lists[(kind, cells[k])] = int(cells[j])
                k = j + 1
            else:
                k += 1
bad = 0
for key, pg in sorted(lists.items()):
    real = cap_page.get(key)
    if real != pg:
        bad += 1; print("MISMATCH", key, "listed", pg, "actual", real)
print(f"list entries checked: {len(lists)}, mismatches: {bad}; captions found: {len(cap_page)}")

toc = {}
for i, pg in enumerate(d[:20]):
    t = pg.get_text()
    for m in re.finditer(r"^(\d+(?:\.\d+){1,2})\s*\n(.+?)[ .]*?(\d+)\s*$", t, re.M | re.S):
        toc[m.group(1)] = int(m.group(3))
    for m in re.finditer(r"^Chapter (\d+) .+?\.{3,}\s*(\d+)\s*$", t, re.M):
        toc["ch" + m.group(1)] = int(m.group(2))
bad = 0
for k, pg in toc.items():
    real = head_page.get(k)
    if real is not None and real != pg:
        bad += 1; print("TOC MISMATCH", k, "listed", pg, "actual", real)
print(f"toc entries parsed: {len(toc)}, compared: {sum(1 for k in toc if k in head_page)}, mismatches: {bad}")

# Robust check: every contents / list entry is a hyperlink; the printed page number must equal the link target page.
print("\n== hyperlink check (contents, list of tables, list of figures) ==")
n = bad = 0
for i in range(BODY0):
    pg = d[i]
    for ln in pg.get_links():
        if ln.get("kind") != fitz.LINK_GOTO and "page" not in ln:
            continue
        r = ln["from"]
        words = [w for w in pg.get_text("words") if fitz.Rect(w[:4]).intersects(r)]
        nums = [w[4] for w in words if re.fullmatch(r"\d+", w[4])]
        if not nums or ln.get("page", -1) < 0:
            continue
        n += 1
        printed, target = int(nums[-1]), ln["page"] + 1
        if printed != target:
            bad += 1
            print("LINK MISMATCH page", i + 1, " ".join(w[4] for w in words)[:70], "printed", printed, "target", target)
print(f"hyperlinked entries checked: {n}, mismatches: {bad}")
