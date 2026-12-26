"""
Build the semester-2 Word report: report/WaveLock_Report_S2.docx (+ PDF).

    set WAVELOCK_PYLIB=<folder holding latex2mathml>
    python report/scripts/build_report_s2.py

Format source: the submitted semester-1 report, report/WaveLock_Report_MASTER.docx
(read only). Its final layout was edited in place after the last scripted build
(sessions 14-16: title page, certificate, declaration, acknowledgement, the
template's bordered Contents table, list tables, footer page numbers i, ii, ...
then 1, 2, ..., chapter headings, equation tables). Starting from a copy of that
file keeps the semester-2 report in exactly the same format. This script:

  - keeps the front matter, replaces the abstract and the submission date;
  - rebuilds the List of Tables / Figures / Abbreviations / Symbols tables
    in place (same row formatting);
  - removes the semester-1 chapters and renders report/chapters_s2/*.md with
    the renderer of build_master_docx.py (same styles, captions, SEQ fields);
  - re-anchors the Contents table's bookmarks (toc_chN, toc_sN_M), whose rows
    are the template sections and do not change;
  - replaces the publications list and the plagiarism pages (semester-1
    Turnitin pages are not reused: a pending note is left);
  - lets Word update every field, counts pages and exports the PDF.
"""
import copy
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_master_docx as bm                                    # noqa: E402
from build_master_docx import el, add_bookmark, bm_name, insert_ordered, parse_md, qn   # noqa: E402
import docx                                                       # noqa: E402
from docx.shared import Pt                                        # noqa: E402

PROJECT = bm.PROJECT
SRC = os.path.join(PROJECT, "report", "WaveLock_Report_MASTER.docx")
OUT = os.path.join(PROJECT, "report", "WaveLock_Report_S2.docx")
PDF = os.path.join(PROJECT, "report", "WaveLock_Report_S2.pdf")
STATE = os.path.join(PROJECT, "report", ".s2_build.json")
SUBMISSION_DATE = "[TODO: month and year of submission]"
# guide changed for semester 2 (team instruction, 2026-10-29); front matter only, not the author lists
FRONT_MATTER_REPLACE = [("Dr. K. S. L. Prasanna", "V Lakshmi Chetana"),
                        ("for her keen interest", "for the keen interest")]

bm.TEMPLATE = SRC
bm.CHAPTERS = os.path.join(PROJECT, "report", "chapters_s2")
bm.FIGS = os.path.join(PROJECT, "report", "figures_s2")
bm.REFERENCES = os.path.join(PROJECT, "report", "references_s2.json")
bm.PLAN = [
    dict(n=1, kind="md", files=["01_introduction.md"]),
    dict(n=2, kind="md", files=["02_literature_survey.md"]),
    dict(n=3, kind="md", files=["03_materials_methods.md"]),
    dict(n=4, kind="md", files=["04a_methodology_architecture.md", "04b_proposed_design.md",
                                "04c_complete_flowchart.md"]),
    dict(n=5, kind="md", files=["05_results_discussion.md"]),
    dict(n=6, kind="md", files=["06_conclusion.md"]),
    dict(n=7, title="References", kind="refs", label="ch-references", sections=[]),
]
bm.ALIASES = {}
bm.SHORT_CAPTIONS = {
    "Overview of WaveLock after the second semester": "Overview of WaveLock after the second semester",
    "Topics of the literature survey": "Topics of the literature survey",
    "Storage of one user profile": "Storage of one user profile after the second semester",
    "Temporal trim on a stored enrolment recording": "Temporal trim on a stored enrolment recording",
    "Sideways reach of the thumb tip": "Sideways reach of the thumb tip over the enrolment frames",
    "Architecture of WaveLock at the end of the first semester": "Architecture of WaveLock at the end of the first semester",
    "The on-device mobile application": "The on-device mobile application",
    "Decision rule of WaveLock after the second semester": "Decision rule of WaveLock after the second semester",
    "Registration after the second semester": "Registration after the second semester",
    "The liveness challenge on the Sign in page": "The liveness challenge in the web application",
    "What happens after the decision": "Attempt limit and template aging after the decision",
    "Complete sign-in flow after the second semester": "Complete sign-in flow after the second semester",
    "Evidence map": "Evidence map of the system",
    "The local web application with the SIMULATED camera": "The local web application (simulated camera)",
    "The mobile application at phone size": "The mobile application (synthetic input)",
    "Genuine acceptance of each layer and baseline": "Genuine acceptance per layer and baseline",
    "Genuine trials accepted": "Genuine acceptance under a timing shift",
    "Acceptance per synthetic cohort": "Acceptance per synthetic cohort",
    "The stored profiles on the development computer": "The stored profiles of the nine users",
    "Trial sets built from the stored enrolment recordings": "Trial sets built from the stored recordings",
    "Libraries of the desktop programs": "Libraries of the desktop and web programs",
    "Sources added in the second semester": "Sources added in the second semester",
    "Leave-one-out genuine trials and cross-user zero-effort trials": "Leave-one-out evaluation of the nine users",
    "Synthetic benchmark acceptances summed": "Synthetic benchmark acceptances per cohort",
    "Genuine leave-one-out trials accepted for the code as described": "Temporal trim and check level on the stored recordings",
}
ABBREVIATIONS = dict(bm.ABBREVIATIONS)
ABBREVIATIONS.update({
    "PAD": "Presentation attack detection", "PWA": "Progressive web application",
    "DPAPI": "Data Protection API (Windows)", "API": "Application programming interface",
    "HTER": "Half total error rate", "LBP": "Local binary pattern", "HTTP": "Hypertext Transfer Protocol",
    "AES": "Advanced Encryption Standard", "CORS": "Cross-origin resource sharing",
    "CSP": "Content Security Policy", "DNS": "Domain Name System", "JPEG": "Joint Photographic Experts Group (image format)",
    "MJPEG": "Motion JPEG", "ISO": "International Organization for Standardization",
    "IEC": "International Electrotechnical Commission", "SVM": "Support vector machine",
})


class S2Builder(bm.Builder):
    def heading(self, b, chapter=None):
        p = super().heading(b, chapter)
        if b["level"] == 2 and b.get("num"):
            add_bookmark(p._p, "toc_s" + b["num"].replace(".", "_"))
        return p

    def equation(self, b):
        """Display equation in the semester-1 final format: 60 / 8262 / 800 twips, no cell padding."""
        t = self.d.add_table(rows=1, cols=3)
        bm.table_setup(t, 9122)
        for w, cell in zip((60, 8262, 800), t.rows[0].cells):
            cell.width = docx.shared.Twips(w)
            tcpr = cell._tc.get_or_add_tcPr()
            mar = el("w:tcMar")
            mar.append(el("w:left", **{"w:w": 0, "w:type": "dxa"}))
            mar.append(el("w:right", **{"w:w": 0, "w:type": "dxa"}))
            insert_ordered(tcpr, mar)
            insert_ordered(tcpr, el("w:vAlign", **{"w:val": "center"}))
        mid = t.rows[0].cells[1].paragraphs[0]; mid.alignment = 1
        mid._p.append(bm.omml(self.sub_refs_in_latex(b["latex"]), display=True))
        right = t.rows[0].cells[2].paragraphs[0]; right.alignment = 2
        r0 = right.add_run(f"({b['num']})")
        if b.get("label"):
            add_bookmark(right._p, bm_name(b["label"]), first=r0._r, last=r0._r)


# ---------------------------------------------------------------- helpers on the copied document
def find_p(d, pred):
    for p in d.paragraphs:
        if pred(p):
            return p
    raise LookupError("paragraph not found")


def replace_in_runs(p_el, old, new):
    """Replace text that may be split over several runs; the first run keeps its formatting."""
    ts = [t for r in p_el.findall(qn("w:r")) for t in r.findall(qn("w:t"))]
    full = "".join(t.text or "" for t in ts)
    n = 0
    while old in full:
        i = full.index(old); j = i + len(old); pos = 0; done = False
        for t in ts:
            s = t.text or ""; a, z = pos, pos + len(s); pos = z
            if z <= i or a >= j:
                continue
            keep_l, keep_r = s[:max(0, i - a)], s[max(0, j - a):]
            t.text = keep_l + ("" if done else new) + keep_r
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            done = True
        full = "".join(t.text or "" for t in ts); n += 1
    return n


def has_bookmark(e, name):
    return any(x.get(qn("w:name")) == name for x in e.iter(qn("w:bookmarkStart")))


def set_cell_text(tc, text):
    """Keep the first paragraph and its first run's formatting; replace the text."""
    p = tc.find(qn("w:p"))
    for extra in tc.findall(qn("w:p"))[1:]:
        tc.remove(extra)
    runs = p.findall(qn("w:r"))
    keep = copy.deepcopy(runs[0]) if runs else el("w:r")
    for r in list(p):
        if r.tag in (qn("w:r"), qn("w:hyperlink"), qn("w:bookmarkStart"), qn("w:bookmarkEnd"),
                     "{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath"):
            p.remove(r)
    for c in list(keep):
        if c.tag != qn("w:rPr"):
            keep.remove(c)
    t = el("w:t"); t.text = text; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    keep.append(t); p.append(keep)
    return p


def set_cell_pageref(tc, bookmark):
    p = tc.find(qn("w:p"))
    rpr = None
    for r in p.findall(qn("w:r")):
        if r.find(qn("w:rPr")) is not None:
            rpr = copy.deepcopy(r.find(qn("w:rPr")))
        p.remove(r)
    for r in bm.field_run(f"PAGEREF {bookmark} \\h", "?"):
        if rpr is not None:
            r.insert(0, copy.deepcopy(rpr))
        p.append(r)


def rebuild_rows(tbl, n):
    """Keep the header row and n copies of the first data row; returns the data rows."""
    rows = tbl.findall(qn("w:tr"))
    tmpl = copy.deepcopy(rows[1])
    for r in rows[1:]:
        tbl.remove(r)
    out = []
    for _ in range(n):
        r = copy.deepcopy(tmpl); tbl.append(r); out.append(r)
    return out


def table_after(d, title):
    p = find_p(d, lambda p: p.text.strip() == title)
    nxt = p._p.getnext()
    assert nxt.tag == qn("w:tbl"), title
    return nxt


# ---------------------------------------------------------------- build
def build():
    b = S2Builder()
    d = b.d
    body = d.element.body
    # list numbering for the new chapters (abstract ids 90/91; num ids above the existing ones)
    numbering = d.part.numbering_part.element
    last_abs = numbering.findall(qn("w:abstractNum"))[-1]
    for aid, lvls in {90: [("bullet", "•", 1080), ("bullet", "–", 1440)],
                      91: [("decimal", "%1.", 1080), ("bullet", "–", 1440)]}.items():
        a = el("w:abstractNum", **{"w:abstractNumId": aid})
        a.append(el("w:multiLevelType", **{"w:val": "hybridMultilevel"}))
        for k, (fmt, txt, left) in enumerate(lvls):
            lv = el("w:lvl", **{"w:ilvl": k})
            lv.append(el("w:start", **{"w:val": 1})); lv.append(el("w:numFmt", **{"w:val": fmt}))
            lv.append(el("w:lvlText", **{"w:val": txt})); lv.append(el("w:lvlJc", **{"w:val": "left"}))
            ppr = el("w:pPr"); ppr.append(el("w:ind", **{"w:left": left, "w:hanging": 360})); lv.append(ppr)
            rpr = el("w:rPr"); rpr.append(el("w:rFonts", **{"w:ascii": "Times New Roman", "w:hAnsi": "Times New Roman"}))
            lv.append(rpr); a.append(lv)
        last_abs.addnext(a); last_abs = a
    b._num_next = 1 + max(int(n.get(qn("w:numId"))) for n in numbering.findall(qn("w:num")))

    # ---- front matter: date and abstract
    date_p = find_p(d, lambda p: p.text.strip() == "October 2026")
    b.set_text(date_p, SUBMISSION_DATE)
    abs_ps = [p for p in d.paragraphs if p.style.name == "cfr_Abstract"]
    for extra in abs_ps[1:]:
        extra._p.getparent().remove(extra._p)
    ap = abs_ps[0]
    for r in list(ap._p):
        if r.tag != qn("w:pPr"):
            ap._p.remove(r)
    abstract = [x["text"] for x in parse_md(open(os.path.join(bm.CHAPTERS, "00_abstract.md"), encoding="utf-8").read())
                if x["t"] == "p"]
    b.abstract_words = sum(len(t.split()) for t in abstract)
    b.add_inline(ap, abstract[0], size=12)
    # guide name in the title page, certificate, declaration and acknowledgement
    counts = {old: 0 for old, _ in FRONT_MATTER_REPLACE}
    for e in body:
        if has_bookmark(e, "toc_ch1"):
            break
        for p_el in e.iter(qn("w:p")):
            for old, new in FRONT_MATTER_REPLACE:
                counts[old] += replace_in_runs(p_el, old, new)
    assert counts["Dr. K. S. L. Prasanna"] == 4 and counts["for her keen interest"] == 1, counts

    # ---- remove the semester-1 chapters (from the Chapter 1 heading to body_end, exclusive)
    kids = list(body)
    i0 = next(i for i, e in enumerate(kids) if has_bookmark(e, "toc_ch1"))
    i1 = next(i for i, e in enumerate(kids) if has_bookmark(e, "body_end"))
    for e in kids[i0:i1]:
        body.remove(e)
    body_end = next(e for e in body if has_bookmark(e, "body_end"))

    # ---- chapters
    chapters = b.load_chapters()
    b.number(chapters)
    before = set(body)
    for ch in chapters:
        h = b.heading(dict(level=1, text=ch["title"], label=f"sec:{ch['label']}"))
        add_bookmark(h._p, f"toc_ch{ch['n']}")
        if ch["n"] == 1:
            h.paragraph_format.page_break_before = False     # the section break starts the page
            add_bookmark(h._p, "body_start")
        if ch["kind"] == "refs":
            b.reference_list()
        else:
            b.render(ch["blocks"])
    new = [e for e in body if e not in before and e.tag != qn("w:sectPr")]
    for e in new:
        body_end.addprevious(e)

    # ---- publications: replace the items, keep the conference-submission screenshot after item 1
    pub_h = next(e for e in body if has_bookmark(e, "toc_pub"))
    e = pub_h.getnext()
    old_items, shot = [], None
    while e is not None and e.find(".//" + qn("w:sectPr")) is None:
        if e.find(".//" + qn("w:drawing")) is not None:
            shot = e
        elif "".join(t.text or "" for t in e.iter(qn("w:t"))).strip():
            old_items.append(e)
        e = e.getnext()
    for x in old_items:
        x.getparent().remove(x)
    before = set(body)
    b.render(parse_md(open(os.path.join(bm.CHAPTERS, "08_publications.md"), encoding="utf-8").read()))
    items = [x for x in body if x not in before and x.tag != qn("w:sectPr")]
    anchor = pub_h
    for k, x in enumerate(items):
        anchor.addnext(x); anchor = x
        if k == 0 and shot is not None:
            anchor.addnext(shot); anchor = shot

    # ---- plagiarism pages: semester-1 Turnitin images removed, pending note added
    # the last section break ends the body section; the plagiarism pages follow it
    sect_p = [x for x in body if x.tag == qn("w:p") and x.find(".//" + qn("w:sectPr")) is not None][-1]
    tail = []
    e = sect_p.getnext()
    while e is not None and e.tag != qn("w:sectPr"):
        tail.append(e); e = e.getnext()
    for x in tail:
        body.remove(x)
    before = set(body)
    note = b.pending_box("PENDING: first page of the plagiarism report including AI for this semester-2 report "
                         "(must be below 20%), added after the college's check. The semester-1 report's pages are not reused.")
    add_bookmark(note._p, "toc_plag")
    sect_p.addnext(note._p)

    # ---- list of tables / figures (same table, rebuilt rows)
    for kind, title in (("table", "LIST OF TABLES"), ("fig", "LIST OF FIGURES")):
        items = [x for ch in chapters for x in ch.get("blocks", []) if x["t"] == kind]
        tbl = table_after(d, title)
        for row, x in zip(rebuild_rows(tbl, len(items)), items):
            tcs = row.findall(qn("w:tc"))
            set_cell_text(tcs[0], x["num"])
            set_cell_text(tcs[1], b.short_caption(x["caption"]))
            set_cell_pageref(tcs[2], bm_name(x["label"]))

    # ---- abbreviations
    used = "".join(open(os.path.join(bm.CHAPTERS, f), encoding="utf-8").read()
                   for f in os.listdir(bm.CHAPTERS) if f.endswith(".md"))
    abbr = [(k, v) for k, v in sorted(ABBREVIATIONS.items()) if re.search(rf"\b{re.escape(k)}\b", used)]
    tbl = table_after(d, "LIST OF ABBREVIATIONS")
    for row, (k, v) in zip(rebuild_rows(tbl, len(abbr)), abbr):
        tcs = row.findall(qn("w:tc"))
        set_cell_text(tcs[0], k); set_cell_text(tcs[1], v)

    # ---- symbols
    rows = []
    for ln in open(os.path.join(bm.CHAPTERS, "09_symbols.md"), encoding="utf-8").read().splitlines():
        if ln.startswith("|") and not re.fullmatch(r"\|(\s*-+\s*\|)+", ln.strip()):
            rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
    tbl = table_after(d, "LIST OF SYMBOLS")
    for row, cells in zip(rebuild_rows(tbl, len(rows) - 1), rows[1:]):
        for ci, (tc, text) in enumerate(zip(row.findall(qn("w:tc")), cells)):
            p_el = set_cell_text(tc, "​" if ci == 0 else "")
            p = docx.text.paragraph.Paragraph(p_el, d._body)
            b.add_inline(p, text, size=11)
            for rr in p_el.iter(qn("w:r")):
                rpr = rr.find(qn("w:rPr"))
                if rpr is None:
                    rpr = el("w:rPr"); rr.insert(0, rpr)
                if rpr.find(qn("w:sz")) is None:
                    rpr.append(el("w:sz", **{"w:val": 22}))

    d.core_properties.title = d.paragraphs[0].text.strip()
    d.core_properties.subject = "Semester-2 project report"
    d.save(OUT)
    return b, chapters


def word_finish(path, pdf):
    import win32com.client as w32
    word = w32.DispatchEx("Word.Application"); word.Visible = False; word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(path))
        for _ in range(3):
            doc.Repaginate(); doc.Fields.Update(); doc.Repaginate()
        pages = doc.ComputeStatistics(2)
        b0 = doc.Bookmarks("body_start").Range.Information(3)
        b1 = doc.Bookmarks("body_end").Range.Information(3)
        doc.Save()
        doc.ExportAsFixedFormat(os.path.abspath(pdf), 17)
        doc.Close(False)
        return pages, b0, b1
    finally:
        word.Quit()


if __name__ == "__main__":
    b, chapters = build()
    pages, b0, b1 = word_finish(OUT, PDF)
    json.dump({"built": datetime.datetime.now().isoformat(timespec="seconds"), "pages": pages,
               "body_pages_file": [b0, b1]}, open(STATE, "w"), indent=1)
    print(f"built {OUT}\n  pages {pages}; body (Ch 1-7) file pages {b0}-{b1} = {b1 - b0 + 1}")
    print(f"  [TODO] markers: {len(b.todo)}; unresolved refs: {sorted(set(b.unresolved))}")
    print(f"  citations: {len(b.cite_order)} cited; unknown keys: {sorted(set(b.bad_cites))}; "
          f"never cited: {sorted(set(b.bib) - set(b.cite_order))}; abstract words: {b.abstract_words}")
    print(f"  PDF: {PDF}")
