"""
Build the Word version of the WaveLock journal article (wavelock_journal.docx)
from wavelock_journal.tex, on top of the free-format journal template
(journal formats/Journal-template-free-format2.docx: its styles, page setup,
self-numbering headings and caption / equation / algorithm conventions).

Numbers of sections, figures, tables, equations, algorithms and citations are
read from the LaTeX run (wavelock_journal.aux), and the reference list from
wavelock_journal.bbl, so compile the PDF first. Mathematics is converted
LaTeX -> MathML (subset used in the article) -> Office Math (Word's own
MML2OMML.XSL), so every equation stays editable in Word.

Run from docs/journal/:  python make_word.py
"""
import copy
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "wavelock_journal.tex")
AUX = os.path.join(HERE, "wavelock_journal.aux")
BBL = os.path.join(HERE, "wavelock_journal.bbl")
TEMPLATE = os.path.join(HERE, "journal formats", "Journal-template-free-format2.docx")
OUT = os.path.join(HERE, "wavelock_journal.docx")
XSL = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
TEXT_WIDTH_CM = 15.92
MML = "http://www.w3.org/1998/Math/MathML"
OMML = "http://schemas.openxmlformats.org/officeDocument/2006/math"

# ======================================================================= labels and citations
aux = open(AUX, encoding="utf-8").read()
LABELS = {m.group(1): m.group(2) for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux)}
CITES = {m.group(1): int(m.group(2)) for m in re.finditer(r"\\bibcite\{([^}]+)\}\{(\d+)\}", aux)}


def cite_text(keys):
    nums = sorted(CITES[k.strip()] for k in keys.split(","))
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f"{nums[i]}\u2013{nums[j]}")
        else:
            parts.extend(str(n) for n in nums[i:j + 1])
        i = j + 1
    return "[" + ",".join(parts) + "]"


# ======================================================================= LaTeX math -> MathML
GREEK = {"tau": "τ", "delta": "δ", "psi": "ψ", "rho": "ρ", "sigma": "σ", "theta": "θ", "Delta": "Δ"}
OPS = {"le": "≤", "ge": "≥", "wedge": "∧", "vee": "∨", "times": "×", "cdot": "⋅", "in": "∈",
       "leftarrow": "←", "iff": "⟺", "sim": "∼", "mapsto": "↦", "pm": "±", "exists": "∃",
       "ldots": "…", "circ": "∘", "lceil": "⌈", "rceil": "⌉", "{": "{", "}": "}", "|": "‖", "%": "%"}
SPACES = {",": "0.17em", ";": "0.28em", "quad": "1em", "qquad": "2em"}
BB = {"R": "ℝ"}
ACCENTS = {"hat": "^", "tilde": "˜", "bar": "¯"}
FUNCS = {"max", "min"}


def mel(tag, text=None, **attrs):
    e = etree.Element(f"{{{MML}}}{tag}", nsmap={None: MML})
    for k, v in attrs.items():
        e.set(k, v)
    if text is not None:
        e.text = text
    return e


class MathParser:
    TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[{}^_&]|\s+|\d+(?:\.\d+)?|.", re.S)

    def __init__(self, src):
        self.toks = self.TOKEN.findall(src)
        self.i = 0
        self._raw = False

    def peek(self):
        while self.i < len(self.toks) and self.toks[self.i].isspace() and not self._raw:
            self.i += 1
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self):
        t = self.peek()
        self.i += 1
        return t

    def raw_group(self):
        """Raw text of the next {...} group (for \\text, \\mathbf, \\label)."""
        assert self.take() == "{", "expected {"
        depth, out = 1, []
        self._raw = True
        while True:
            t = self.take()
            if t == "{":
                depth += 1
            elif t == "}":
                depth -= 1
                if depth == 0:
                    break
            out.append(t)
        self._raw = False
        return out

    def parse_list(self, stop=None):
        nodes = []
        while self.peek() is not None and self.peek() != stop:
            n = self.atom()
            if n is not None:
                nodes.append(self.scripts(n))
        if stop is not None and self.peek() == stop:
            self.take()
        return nodes

    def group_or_atom(self):
        if self.peek() == "{":
            self.take()
            return row(self.parse_list("}"))
        a = self.atom()
        return a if a is not None else mel("mrow")

    def scripts(self, base):
        sub = sup = None
        while self.peek() in ("^", "_"):
            t = self.take()
            arg = self.group_or_atom()
            if t == "_":
                sub = arg
            else:
                sup = arg
        if sub is None and sup is None:
            return base
        big = base.tag == f"{{{MML}}}mo" and base.text == "∑"
        if big:
            e = mel("munderover" if sup is not None else "munder")
            e.append(base); e.append(sub if sub is not None else mel("mrow"))
            if sup is not None:
                e.append(sup)
            return e
        if sub is not None and sup is not None:
            e = mel("msubsup"); e.append(base); e.append(sub); e.append(sup)
        elif sub is not None:
            e = mel("msub"); e.append(base); e.append(sub)
        else:
            e = mel("msup"); e.append(base); e.append(sup)
        return e

    def atom(self):
        t = self.take()
        if t is None:
            return None
        if t == "{":
            return row(self.parse_list("}"))
        if t in ("&", "}"):
            return None
        if t in ("^", "_"):
            self.i -= 1                      # script without a base: empty base
            return mel("mrow")
        if t.startswith("\\"):
            name = t[1:]
            if name == "frac":
                e = mel("mfrac"); e.append(self.group_or_atom()); e.append(self.group_or_atom()); return e
            if name == "sqrt":
                e = mel("msqrt"); e.append(self.group_or_atom()); return e
            if name == "text":
                txt = "".join(self.raw_group()).replace("~", " ")
                return mel("mtext", txt.replace(" ", "\u00a0"))
            if name == "mathbf":
                txt = "".join(self.raw_group())
                return mel("mn" if txt.isdigit() else "mi", txt, mathvariant="bold")
            if name == "mathbb":
                txt = "".join(self.raw_group())
                return mel("mi", BB.get(txt, txt))
            if name in ACCENTS:
                e = mel("mover", accent="true"); e.append(self.group_or_atom()); e.append(mel("mo", ACCENTS[name])); return e
            if name in ("big", "Big", "left", "right", "!", "label"):
                if name == "label":
                    self.raw_group()
                return None
            if name in SPACES:
                return mel("mspace", width=SPACES[name])
            if name in FUNCS:
                return mel("mi", name, mathvariant="normal")
            if name == "sum":
                return mel("mo", "∑")
            if name in GREEK:
                return mel("mi", GREEK[name])
            if name in OPS:
                return mel("mo", OPS[name])
            raise ValueError(f"unsupported math command {t}")
        if re.fullmatch(r"\d+(?:\.\d+)?", t):
            return mel("mn", t)
        if t.isalpha():
            return mel("mi", t)
        sym = {"-": "−", "'": "′"}.get(t, t)
        return mel("mo", sym)


def row(nodes):
    e = mel("mrow")
    for n in nodes:
        e.append(n)
    return e


_XSLT = etree.XSLT(etree.parse(XSL))


def omath(latex):
    """LaTeX math (one line) -> <m:oMath> element."""
    math = mel("math")
    math.append(row(MathParser(latex).parse_list()))
    res = _XSLT(etree.ElementTree(math)).getroot()
    if res.tag != f"{{{OMML}}}oMath":
        res = res.find(f".//{{{OMML}}}oMath")
    return res


def omath_lines(latex):
    """Display math, possibly a split environment with \\\\ rows -> list of oMath."""
    latex = re.sub(r"\\label\{[^}]*\}", "", latex)
    latex = latex.replace(r"\begin{split}", "").replace(r"\end{split}", "")
    rows = [r for r in re.split(r"\\\\", latex) if r.strip()]
    return [omath(r) for r in rows]


# ======================================================================= inline LaTeX text -> runs
def find_group(s, i):
    """s[i] == '{'; return (content, index after the closing brace)."""
    assert s[i] == "{", s[i:i + 20]
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{" and (j == 0 or s[j - 1] != "\\"):
            depth += 1
        elif s[j] == "}" and s[j - 1] != "\\":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    raise ValueError("unbalanced braces: " + s[i:i + 60])


def typo(t):
    t = t.replace("---", "\u2014").replace("--", "\u2013").replace("``", "\u201c").replace("''", "\u201d")
    t = t.replace("`", "\u2018").replace("~", "\u00a0")
    return re.sub(r"\s+", " ", t)


def inline(s, fmt=None):
    """Return segments: ('t', text, fmt) | ('m', latex) | ('br',)."""
    fmt = dict(fmt or {})
    s = s.replace("$^\\circ$", "\u00b0")          # a bare degree sign
    out, buf, i = [], [], 0

    def flush():
        if buf:
            out.append(("t", typo("".join(buf)), dict(fmt)))
            buf.clear()

    while i < len(s):
        c = s[i]
        if c == "$":
            j = s.index("$", i + 1)
            flush(); out.append(("m", s[i + 1:j])); i = j + 1
            continue
        if c == "{":
            g, i = find_group(s, i)
            flush(); out.extend(inline(g, fmt))
            continue
        if c == "}":
            i += 1
            continue
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)\*?|\\(.)", s[i:])
            name = m.group(1) or m.group(2)
            i += m.end()
            if m.group(2):
                if name == "\\":
                    flush(); out.append(("br",))
                elif name in "%&_#${}":
                    buf.append(name)
                elif name == ",":
                    buf.append("\u2009")
                continue
            styles = {"textbf": {"b": True}, "textit": {"i": True}, "emph": {"i": True},
                      "texttt": {"mono": True}, "textsuperscript": {"sup": True}}
            if name in styles:
                g, i = find_group(s, i)
                flush(); out.extend(inline(g, {**fmt, **styles[name]}))
            elif name == "TODO":
                g, i = find_group(s, i)
                flush(); out.extend(inline("[TODO: " + g + "]", {**fmt, "red": True}))
            elif name == "url":
                g, i = find_group(s, i)
                flush(); out.append(("t", g, {**fmt, "mono": True}))
            elif name == "cite":
                g, i = find_group(s, i)
                buf.append(cite_text(g))
            elif name in ("ref", "eqref"):
                g, i = find_group(s, i)
                num = LABELS[g]
                buf.append(f"({num})" if name == "eqref" else num)
            elif name == "label":
                _, i = find_group(s, i)
            elif name in ("textcolor",):
                _, i = find_group(s, i)
                g, i = find_group(s, i)
                flush(); out.extend(inline(g, {**fmt, "red": True}))
            elif name in ("quad", "qquad"):
                buf.append(" ")
            elif name in ("small", "centering", "par", "noindent", "newblock", "BIBentryALTinterwordspacing",
                          "BIBentrySTDinterwordspacing", "bfseries", "LARGE", "large", "medskip"):
                pass
            elif name == "vspace":
                _, i = find_group(s, i)
            else:
                raise ValueError(f"unsupported text command \\{name}")
            continue
        buf.append(c)
        i += 1
    flush()
    return out


def add_runs(p, segs, size=None, bold_all=False):
    for seg in segs:
        if seg[0] == "br":
            p.add_run().add_break(WD_BREAK.LINE)
        elif seg[0] == "m":
            om = omath(seg[1])
            if size:
                for r in om.iter(f"{{{OMML}}}r"):
                    rpr = r.find(qn("w:rPr"))
                    if rpr is None:
                        rpr = etree.SubElement(r, qn("w:rPr"))
                        r.insert(0, rpr) if r.find(f"{{{OMML}}}rPr") is None else r.insert(1, rpr)
                    for tag in ("w:sz", "w:szCs"):
                        e = etree.SubElement(rpr, qn(tag)); e.set(qn("w:val"), str(int(size * 2)))
            p._p.append(om)
        else:
            _, text, f = seg
            if not text:
                continue
            r = p.add_run(text)
            r.bold = True if (f.get("b") or bold_all) else None
            r.italic = True if f.get("i") else None
            if f.get("mono"):
                r.font.name = "Courier New"
            if f.get("sup"):
                r.font.superscript = True
            if f.get("red"):
                r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
            if size:
                r.font.size = Pt(size)


# ======================================================================= document helpers
def strip_comments(s):
    return re.sub(r"(?<!\\)%.*", "", s)


def set_unnumbered(p):
    ppr = p._p.get_or_add_pPr()
    num = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl"); ilvl.set(qn("w:val"), "0")
    nid = OxmlElement("w:numId"); nid.set(qn("w:val"), "0")
    num.append(ilvl); num.append(nid)
    ppr.insert(0, num)


def para(doc, segs=None, style=None, align=None, size=None, space_after=None, indent=None, bold_all=False):
    p = doc.add_paragraph(style=style)
    if segs:
        add_runs(p, segs, size=size, bold_all=bold_all)
    if align is not None:
        p.alignment = align
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if indent:
        p.paragraph_format.left_indent = Cm(indent[0])
        p.paragraph_format.first_line_indent = Cm(-indent[1])
    return p


def borders(cell, top=None, bottom=None, left=None, right=None):
    tcpr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for side, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        e = OxmlElement(f"w:{side}")
        if val:
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(val)); e.set(qn("w:color"), "000000")
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    tcpr.append(b)


def cell_text(cell, segs, align=None, size=10, bold_all=False):
    p = cell.paragraphs[0]
    add_runs(p, segs, size=size, bold_all=bold_all)
    # a paragraph holding only math is laid out as display math by Word:
    # keep it aligned like the column
    if segs and all(sg[0] == "m" for sg in segs):
        jc_val = "center" if align == WD_ALIGN_PARAGRAPH.CENTER else "left"
        maths = p._p.findall(f"{{{OMML}}}oMath")
        mpara = etree.SubElement(p._p, f"{{{OMML}}}oMathPara")
        ppr = etree.SubElement(mpara, f"{{{OMML}}}oMathParaPr")
        jc = etree.SubElement(ppr, f"{{{OMML}}}jc"); jc.set(f"{{{OMML}}}val", jc_val)
        for m in maths:
            mpara.append(m)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.space_before = Pt(1)
    if align is not None:
        p.alignment = align


def no_table_borders(table):
    tblpr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "nil"); b.append(e)
    tblpr.append(b)


def set_widths(table, widths_cm):
    table.autofit = False
    for row in table.rows:
        for c, w in zip(row.cells, widths_cm):
            c.width = Cm(w)


def caption(doc, kind, num, text):
    p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    r = p.add_run(f"{kind} {num}"); r.bold = True; r.font.size = Pt(11)
    r = p.add_run(": "); r.font.size = Pt(11)
    add_runs(p, inline(text), size=11)
    return p


# ======================================================================= block builders
def build_equation(doc, latex, number):
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(t, [TEXT_WIDTH_CM - 1.6, 1.6])
    c0, c1 = t.rows[0].cells
    p = c0.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lines = omath_lines(latex)
    if len(lines) == 1:
        para_el = etree.SubElement(p._p, f"{{{OMML}}}oMathPara")
        para_el.append(lines[0])
    else:
        para_el = etree.SubElement(p._p, f"{{{OMML}}}oMathPara")
        om = etree.SubElement(para_el, f"{{{OMML}}}oMath")
        arr = etree.SubElement(om, f"{{{OMML}}}eqArr")
        for ln in lines:
            e = etree.SubElement(arr, f"{{{OMML}}}e")
            for child in list(ln):
                e.append(child)
    cell_text(c1, [("t", f"({number})", {})], align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
    for c in (c0, c1):
        borders(c, top=4, bottom=4, left=4, right=4)
    para(doc, space_after=0)


def parse_colspec(spec):
    cols = []
    for m in re.finditer(r"([LC])\{([\d.]+)cm\}", spec):
        cols.append((m.group(1), float(m.group(2))))
    return cols


def split_cells(row):
    out, depth, cur = [], 0, []
    i = 0
    while i < len(row):
        ch = row[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "&" and depth == 0 and (i == 0 or row[i - 1] != "\\"):
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur))
    return out


def build_table(doc, block):
    cap = re.search(r"\\caption\{", block)
    cap_text, _ = find_group(block, cap.end() - 1)
    label = re.search(r"\\label\{([^}]+)\}", block).group(1)
    caption(doc, "Table", LABELS[label], cap_text)
    spec_m = re.search(r"\\begin\{tabular\}\{", block)
    spec, after = find_group(block, spec_m.end() - 1)
    cols = parse_colspec(spec)
    body = block[after:block.index(r"\end{tabular}")]
    body = body.replace(r"\toprule", "").replace(r"\bottomrule", "")
    raw_rows = [r for r in re.split(r"\\\\", body)]
    rows, rule_after = [], set()
    for r in raw_rows:
        r = r.strip()
        if not r:
            continue
        if r.startswith(r"\cmidrule"):
            r = re.sub(r"\\cmidrule\([^)]*\)\{[^}]*\}", "", r).strip()
        if r.startswith(r"\midrule"):
            rule_after.add(len(rows) - 1)
            r = r[len(r"\midrule"):].strip()
            if not r:
                continue
        rows.append(r)
    total = sum(w for _, w in cols)
    scale = min(1.0, (TEXT_WIDTH_CM - 0.35 * len(cols)) / total)
    t = doc.add_table(rows=len(rows), cols=len(cols))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_table_borders(t)
    widths = [w * scale + 0.35 for _, w in cols]
    set_widths(t, widths)
    header_rows = min(rule_after) + 1 if rule_after else 1
    for ri, r in enumerate(rows):
        cells = split_cells(r)
        ci = 0
        for raw in cells:
            raw = raw.strip()
            span = 1
            mc = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{", raw)
            if mc:
                span = int(mc.group(1))
                raw, _ = find_group(raw, mc.end() - 1)
            cell = t.cell(ri, ci)
            if span > 1:
                cell = cell.merge(t.cell(ri, ci + span - 1))
            align = WD_ALIGN_PARAGRAPH.CENTER if cols[ci][0] == "C" or span > 1 else WD_ALIGN_PARAGRAPH.LEFT
            cell_text(cell, inline(raw.replace(r"\quad", "    ")), align=align)
            ci += span
    for ci in range(len(cols)):
        borders(t.cell(0, ci), top=12, bottom=6 if header_rows == 1 else None)
        borders(t.cell(len(rows) - 1, ci), bottom=12, top=6 if (len(rows) - 2) in rule_after and len(rows) - 2 >= header_rows else None)
        for ra in rule_after:
            if 0 < ra < len(rows) - 1:
                borders(t.cell(ra, ci), bottom=6, top=12 if ra == 0 else None)
    if header_rows > 1:
        for ci in range(len(cols)):
            borders(t.cell(header_rows - 1, ci), bottom=6)
            borders(t.cell(0, ci), top=12)
    para(doc, space_after=0)


def build_figure(doc, block):
    m = re.search(r"\\includegraphics\[width=([\d.]*)\\textwidth\]\{([^}]+)\}", block)
    frac = float(m.group(1) or 1.0)
    name = m.group(2)
    path = None
    for ext in (".png", ".jpg"):
        cand = os.path.join(HERE, "figures", name + ext)
        if os.path.exists(cand):
            path = cand
            break
    p = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    p.add_run().add_picture(path, width=Cm(TEXT_WIDTH_CM * frac))
    cap = re.search(r"\\caption\{", block)
    cap_text, _ = find_group(block, cap.end() - 1)
    label = re.search(r"\\label\{([^}]+)\}", block).group(1)
    caption(doc, "Figure", LABELS[label], cap_text)


def build_algo(doc, block):
    title, after = find_group(block, block.index("{"))
    label = re.search(r"\\label\{([^}]+)\}", block).group(1)
    body = re.sub(r"\\label\{[^}]+\}", "", block[after:])
    parts = re.split(r"\\\\", body)
    rows, rule_after = [], set()
    for r in parts:
        r = r.strip()
        if r.startswith(r"\midrule"):
            rule_after.add(len(rows) - 1)
            r = r[len(r"\midrule"):].strip()
        if r:
            rows.append(split_cells(r))
    t = doc.add_table(rows=len(rows) + 1, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    no_table_borders(t)
    set_widths(t, [2.0, 0.4, 12.0])
    head = t.cell(0, 0).merge(t.cell(0, 2))
    p = head.paragraphs[0]
    r = p.add_run(f"Algorithm {LABELS[label]}: "); r.bold = True; r.font.size = Pt(10)
    add_runs(p, inline(title), size=10)
    for ri, cells in enumerate(rows, start=1):
        cell_text(t.cell(ri, 0), inline(cells[0].strip()), size=10, bold_all=ri <= 2)
        cell_text(t.cell(ri, 1), [("t", ":", {})], size=10)
        cell_text(t.cell(ri, 2), inline(cells[1].strip()), size=10)
    for ci in range(3):
        borders(t.cell(0, ci), top=12, bottom=6)
        borders(t.cell(len(rows), ci), bottom=12)
        for ra in rule_after:
            borders(t.cell(ra + 1, ci), bottom=6)
    para(doc, space_after=0)


def build_list(doc, block, opts):
    items = [it.strip() for it in re.split(r"\\item\b", block)[1:]]
    m = re.search(r"label=([^,\]]+)", opts or "")
    start = int(re.search(r"start=(\d+)", opts).group(1)) if opts and "start=" in opts else 1
    for k, it in enumerate(items):
        n = start + k
        lab = m.group(1).replace(r"\arabic*", str(n)) if m else f"{n}."
        p = para(doc, indent=(1.2, 0.9))
        p.add_run(lab + "\t")
        add_runs(p, inline(it))
        p.paragraph_format.tab_stops.add_tab_stop(Cm(1.2))
        p.paragraph_format.space_after = Pt(3)


# ======================================================================= main
def main():
    src = strip_comments(open(TEX, encoding="utf-8").read())
    body = src[src.index(r"\begin{document}") + len(r"\begin{document}"):src.index(r"\end{document}")]

    doc = Document(TEMPLATE)
    bodyel = doc.element.body
    sect = bodyel.find(qn("w:sectPr"))
    for child in list(bodyel):
        if child is not sect:
            bodyel.remove(child)
    # no line numbers; same footer (page number) on every page
    for tag in ("w:lnNumType", "w:titlePg"):
        e = sect.find(qn(tag))
        if e is not None:
            sect.remove(e)
    for ref in sect.findall(qn("w:footerReference")):
        if ref.get(qn("w:type")) == "first":
            sect.remove(ref)
    cp = doc.core_properties
    cp.title = "WaveLock: A Layered Multimodal Framework for Contactless In-Air Gesture Authentication Using a Commodity Webcam"
    cp.author = "M. Sai Mani; D. Srikar Rao; Rajavarapu Gautama; Kandukoori Vedhamsh; V Lakshmi Chetana; Kamepalli S. L. Prasanna"
    cp.subject = cp.keywords = cp.comments = ""

    # ---------------- front matter (the center block)
    c0 = body.index(r"\begin{center}")
    c1 = body.index(r"\end{center}")
    front = body[c0:c1]
    title = re.search(r"\{\\LARGE\\bfseries (.+?)\\par\}", front, re.S).group(1)
    authors = re.search(r"\{\\large (.+?)\\par\}", front, re.S).group(1)
    affil = re.search(r"\\vspace\{6pt\}\s*(\\textsuperscript\{a\}Department.+?)\\par", front, re.S).group(1)
    corr = re.search(r"\{\\small (.+?)\\par\}", front, re.S).group(1)
    p = para(doc, inline(title), style="Heading 1", align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, inline(authors), align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=4)
    para(doc, inline(affil), align=WD_ALIGN_PARAGRAPH.CENTER, size=11, space_after=4)
    para(doc, inline(corr), align=WD_ALIGN_PARAGRAPH.CENTER, size=9)
    rest = body[c1 + len(r"\end{center}"):]

    # ---------------- blocks
    pos, appendix, eqno = 0, False, 0
    block_re = re.compile(r"\\(section|subsection)(\*?)\{|\\begin\{(equation|figure|table|algo|enumerate)\}|\\bibliography\{|\\appendix|\\bibliographystyle\{")
    paragraph_buf = []

    def flush_par():
        text = " ".join(paragraph_buf).strip()
        paragraph_buf.clear()
        for chunk in re.split(r"\n\s*\n", text):
            chunk = re.sub(r"\\label\{[^}]+\}", "", chunk).strip()
            if chunk:
                para(doc, inline(chunk), align=WD_ALIGN_PARAGRAPH.JUSTIFY)

    while True:
        m = block_re.search(rest, pos)
        if not m:
            paragraph_buf.append(rest[pos:])
            flush_par()
            break
        paragraph_buf.append(rest[pos:m.start()])
        # paragraph text before a block that starts inside a paragraph stays one paragraph
        flush_par()
        if m.group(1):
            star = m.group(2) == "*"
            heading, end = find_group(rest, m.end() - 1)
            lab = re.match(r"\s*\\label\{([^}]+)\}", rest[end:])
            if lab:
                end += lab.end()
            if appendix and m.group(1) == "section":
                letter = LABELS[lab.group(1)] if lab else ""
                hp = para(doc, inline(f"Appendix {letter}. {heading}"), style="Heading 2")
                set_unnumbered(hp)
            else:
                hp = para(doc, inline(heading), style="Heading 2" if m.group(1) == "section" else "Heading 3")
                if star:
                    set_unnumbered(hp)
            pos = end
        elif m.group(3):
            env = m.group(3)
            endtag = r"\end{" + env + "}"
            e = rest.index(endtag, m.end())
            block = rest[m.end():e]
            if env == "equation":
                eqno += 1
                lab = re.search(r"\\label\{([^}]+)\}", block)
                build_equation(doc, block, LABELS[lab.group(1)] if lab else eqno)
            elif env == "figure":
                build_figure(doc, block)
            elif env == "table":
                build_table(doc, block)
            elif env == "algo":
                build_algo(doc, block)
            elif env == "enumerate":
                opts = None
                if block.lstrip().startswith("["):
                    b = block.lstrip()
                    opts = b[1:b.index("]")]
                    block = b[b.index("]") + 1:]
                build_list(doc, block, opts)
            pos = e + len(endtag)
        elif m.group(0).startswith(r"\bibliographystyle"):
            _, pos = find_group(rest, m.end() - 1)
        elif m.group(0).startswith(r"\bibliography"):
            _, pos = find_group(rest, m.end() - 1)
            hp = para(doc, [("t", "References", {})], style="Heading 2")
            set_unnumbered(hp)
            build_references(doc)
        elif m.group(0) == r"\appendix":
            appendix = True
            pos = m.end()
    doc.save(OUT)
    print("wrote", OUT)


def build_references(doc):
    bbl = open(BBL, encoding="utf-8").read()
    items = re.split(r"\\bibitem\{([^}]+)\}", bbl)
    entries = {}
    for k in range(1, len(items), 2):
        key, text = items[k], items[k + 1]
        text = text.replace(r"\end{thebibliography}", "")
        text = re.sub(r"\\hskip[^\\]*\\relax", " ", text)      # IEEEtran spacing commands
        text = text.replace(r"\relax", "")
        entries[key] = text.strip()
    for key, num in sorted(CITES.items(), key=lambda kv: kv[1]):
        if key not in entries:
            continue
        p = para(doc, style="Bibliography", indent=(1.0, 1.0), size=None)
        p.add_run(f"[{num}]\t")
        add_runs(p, inline(entries[key]), size=11)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(1.0))
        p.paragraph_format.space_after = Pt(2)


if __name__ == "__main__":
    sys.exit(main())
