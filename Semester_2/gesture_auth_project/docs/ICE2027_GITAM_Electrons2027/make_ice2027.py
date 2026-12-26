"""
Build the ICE2027 (GITAM's ELECTRONS 2027) submission of the WaveLock conference
paper: the content of ../wavelock_paper.tex (unchanged) poured into the
conference's own Word template (template/conference-template-a4_ICE2027.docx,
A4, IEEE two-column styles, GITAM ELECTRONS 2027 logo in the first-page header).

../wavelock_paper.tex is only read, never written.

- Styles are the template's own: paper title, Author, Abstract, Keywords,
  Heading 1/2 (numbered by the template: I., A.), Body Text, bullet list,
  equation (centre / right tab stops), figure caption ("Fig. n."), table head
  ("TABLE n"), table col head / table copy, Heading 5 and references ([n]).
- References are renumbered in order of first citation, as the template asks
  ("number citations consecutively"); the reference entries are unchanged.
- Mathematics: LaTeX -> MathML -> Office Math with Word's MML2OMML.XSL, so
  every equation stays editable in Word.
- Section, figure, table and equation numbers come from a LaTeX run of the
  original paper (wavelock_paper.aux, passed as the first argument).

Run:  python make_ice2027.py <path to wavelock_paper.aux>
Input template: template/template_transitional.docx (the conference template
re-saved by Word from Strict to Transitional Office Open XML, which python-docx
can read; content and styles unchanged).
"""
import copy
import os
import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, Twips
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "wavelock_paper.tex")
TEMPLATE = os.path.join(HERE, "template", "template_transitional.docx")
OUT = os.path.join(HERE, "WaveLock_ICE2027.docx")
FIGS = os.path.join(HERE, "figures")
XSL = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
MML = "http://www.w3.org/1998/Math/MathML"
OMML = "http://schemas.openxmlformats.org/officeDocument/2006/math"
COL_TWIPS = 4866            # one column: (595.3 pt - 2 x 45.35 pt - 18 pt) / 2 = 243.3 pt
TEXT_TWIPS = 10092          # both columns: 595.3 pt - 2 x 45.35 pt = 504.6 pt
MATH_PT = 10                # inline mathematics, as the body text
DISPLAY_PT = 9              # displayed equations, so that the longest fit one column with their number

aux = open(sys.argv[1], encoding="utf-8").read()
LABELS = {m.group(1): m.group(2) for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux)}

src = open(TEX, encoding="utf-8").read()
src = re.sub(r"(?<!\\)%.*", "", src)

# ======================================================================= citations (order of first citation)
body_src = src[src.index(r"\maketitle"):src.index(r"\begin{thebibliography}")]
ORDER = []
for m in re.finditer(r"\\cite\{([^}]+)\}", body_src):
    for k in m.group(1).split(","):
        k = k.strip()
        if k not in ORDER:
            ORDER.append(k)
CITES = {k: i + 1 for i, k in enumerate(ORDER)}


def cite_text(keys):
    nums = sorted(CITES[k.strip()] for k in keys.split(","))
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append(f"[{nums[i]}]\u2013[{nums[j]}]")
        else:
            parts.extend(f"[{n}]" for n in nums[i:j + 1])
        i = j + 1
    return ", ".join(parts)


# ======================================================================= LaTeX math -> MathML -> OMML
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


def row(nodes):
    e = mel("mrow")
    for n in nodes:
        e.append(n)
    return e


class MathParser:
    TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[{}^_&]|\s+|\d+(?:\.\d+)?|.", re.S)

    def __init__(self, s):
        self.toks = self.TOKEN.findall(s)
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
        lim = base.tag == f"{{{MML}}}mi" and base.text in FUNCS
        if big or (lim and sup is None):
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
            self.i -= 1
            return mel("mrow")
        if t.startswith("\\"):
            name = t[1:]
            if name == "frac":
                e = mel("mfrac"); e.append(self.group_or_atom()); e.append(self.group_or_atom()); return e
            if name == "binom":
                f = mel("mfrac", linethickness="0"); f.append(self.group_or_atom()); f.append(self.group_or_atom())
                return row([mel("mo", "("), f, mel("mo", ")")])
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
        return mel("mo", {"-": "−", "'": "′"}.get(t, t))


_XSLT = etree.XSLT(etree.parse(XSL))


def omath(latex, size=MATH_PT):
    math = mel("math")
    math.append(row(MathParser(latex).parse_list()))
    res = _XSLT(etree.ElementTree(math)).getroot()
    if res.tag != f"{{{OMML}}}oMath":
        res = res.find(f".//{{{OMML}}}oMath")
    for r in res.iter(f"{{{OMML}}}r"):          # math at the body text size
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = etree.Element(qn("w:rPr"))
            mrpr = r.find(f"{{{OMML}}}rPr")
            r.insert(1 if mrpr is not None else 0, rpr)
        f = etree.SubElement(rpr, qn("w:rFonts"))      # not the equation style's Symbol font
        for k in ("ascii", "hAnsi", "cs"):
            f.set(qn(f"w:{k}"), "Cambria Math")
        for tag in ("w:sz", "w:szCs"):
            e = etree.SubElement(rpr, qn(tag)); e.set(qn("w:val"), str(int(size * 2)))
    return res


# ======================================================================= inline LaTeX text -> runs
def find_group(s, i):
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


ACUTE = {"e": "é", "a": "á", "o": "ó", "i": "í", "u": "ú"}


def inline(s, fmt=None):
    """Segments: ('t', text, fmt) | ('m', latex) | ('br',)."""
    fmt = dict(fmt or {})
    s = s.replace("$^\\circ$", "\u00b0")
    s = re.sub(r"\\'\{?\\?([aeiou])\}?", lambda m: ACUTE[m.group(1)], s)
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
            elif name == "cite":
                g, i = find_group(s, i)
                buf.append(cite_text(g))
            elif name in ("ref", "eqref"):
                g, i = find_group(s, i)
                buf.append(f"({LABELS[g]})" if name == "eqref" else LABELS[g])
            elif name == "label":
                _, i = find_group(s, i)
            elif name in ("small", "scriptsize", "centering", "par", "noindent", "newblock"):
                pass
            else:
                raise ValueError(f"unsupported text command \\{name}")
            continue
        buf.append(c)
        i += 1
    flush()
    return out


def add_runs(p, segs):
    for seg in segs:
        if seg[0] == "br":
            p.add_run().add_break(WD_BREAK.LINE)
        elif seg[0] == "m":
            p._p.append(omath(seg[1]))
        else:
            _, text, f = seg
            if not text:
                continue
            r = p.add_run(text)
            if f.get("b"):
                r.bold = True
            if f.get("i"):
                r.italic = True
            if f.get("mono"):
                r.font.name = "Courier New"
            if f.get("sup"):
                r.font.superscript = True


def strip_lead(segs):
    """Drop leading spaces of the first text segment (a paragraph start)."""
    for k, seg in enumerate(segs):
        if seg[0] == "t":
            t = seg[1].lstrip()
            segs[k] = ("t", t, seg[2])
            if t:
                break
        else:
            break
    return segs


# ======================================================================= document helpers
doc = Document(TEMPLATE)
body = doc.element.body
kids = list(body)


def ptext(p):
    return "".join(p.itertext())


TITLE, AUTHOR_FIRST = kids[0], kids[3]
END_AUTHORS_ROW1, END_AUTHORS_ROW2 = kids[6], kids[7]
ABSTRACT, KEYWORDS = kids[8], kids[9]
LAST_BODY = kids[88]                        # carries the two-column section break
assert "Paper Title" in ptext(TITLE) and "Abstract" in ptext(ABSTRACT)
assert LAST_BODY.find(".//" + qn("w:sectPr")) is not None


def new_par(style, segs=None, before=None):
    p = doc.add_paragraph(style=style)
    if segs:
        add_runs(p, segs)
    el = p._p
    (before if before is not None else LAST_BODY).addprevious(el)
    return p


def set_text(p_el, segs):
    for r in p_el.findall(qn("w:r")):
        p_el.remove(r)
    from docx.text.paragraph import Paragraph
    add_runs(Paragraph(p_el, doc._body), segs)


# ---------------------------------------------------------------- title
title = re.search(r"\\title\{(.+?)\}\s*\n", src).group(1)
set_text(TITLE, inline(title))

# ---------------------------------------------------------------- authors (two rows of three)
authors = []
for m in re.finditer(r"\\IEEEauthorblockN\{([^}]*)\}\s*\\IEEEauthorblockA\{(.*?)\}\s*(?=\\and|\\linebreakand|\}\s*\\maketitle|$)",
                     src[src.index(r"\author{"):src.index(r"\maketitle")], re.S):
    lines = [l.strip() for l in re.split(r"\\\\", m.group(2))]
    authors.append((m.group(1).strip(), [l for l in lines if l]))
assert len(authors) == 6, len(authors)


def author_par(name, lines):
    p = copy.deepcopy(AUTHOR_FIRST)
    for r in p.findall(qn("w:r")):
        p.remove(r)
    from docx.text.paragraph import Paragraph
    para = Paragraph(p, doc._body)
    def run(text, italic=False, br=False):
        r = para.add_run()
        if br:
            r.add_break(WD_BREAK.LINE)
        r.add_text(text)
        r.font.size = Pt(9)
        if italic:
            r.italic = True
    # the template's five lines: name; dept.; organization; city, country; e-mail
    if name in AUTHOR_UPDATES:
        five = AUTHOR_UPDATES[name]
    else:
        plain = ["".join(s[1] for s in inline(l) if s[0] == "t").strip() for l in lines]
        assert len(plain) == 7, plain      # dept. (2 lines), school, university, campus, state, e-mail
        five = (plain[0] + " " + plain[1], plain[2] + ", " + plain[3], plain[4] + ", " + plain[5], plain[6])
    run(name)
    run(five[0], italic=True, br=True)
    run(five[1], italic=True, br=True)
    run(five[2], br=True)
    run(five[3], br=True)
    return p


# Affiliation set out in the template lines (updated by the authors 2026-11-28, also in ../wavelock_paper.tex):
# department, organization, city / country, e-mail
AUTHOR_UPDATES = {
    "Kamepalli S. L. Prasanna": ("School of Computer Science and Engineering", "VIT-AP University",
                                 "Amaravati, Andhra Pradesh 522237, India", "kamepalli.prasanna1718@gmail.com"),
}


for r in END_AUTHORS_ROW2.findall(qn("w:r")):      # the template's empty second row ends in a column break
    END_AUTHORS_ROW2.remove(r)
old_authors = kids[3:6]
for k, (name, lines) in enumerate(authors):
    p = author_par(name, lines)
    ppr = p.find(qn("w:pPr"))
    sp = ppr.find(qn("w:spacing"))
    if sp is not None:
        ppr.remove(sp)
    sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "0"); sp.set(qn("w:after"), "0" if k < 3 else "240")
    ppr.find(qn("w:pStyle")).addnext(sp)
    if k % 3 != 0:                                   # this author starts the next column
        r = OxmlElement("w:r"); b = OxmlElement("w:br"); b.set(qn("w:type"), "column"); r.append(b)
        ppr.addnext(r)
    (END_AUTHORS_ROW1 if k < 3 else END_AUTHORS_ROW2).addprevious(p)
for p in old_authors:
    body.remove(p)

# ---------------------------------------------------------------- abstract and keywords
abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", src, re.S).group(1).strip()
runs = ABSTRACT.findall(qn("w:r"))
for r in runs[2:]:                                   # keep "Abstract" + "—"
    ABSTRACT.remove(r)
from docx.text.paragraph import Paragraph
add_runs(Paragraph(ABSTRACT, doc._body), inline(abstract))
keywords = re.search(r"\\begin\{IEEEkeywords\}(.*?)\\end\{IEEEkeywords\}", src, re.S).group(1).strip()
runs = KEYWORDS.findall(qn("w:r"))
for r in runs[1:]:                                   # keep "Keywords—"
    KEYWORDS.remove(r)
add_runs(Paragraph(KEYWORDS, doc._body), inline(keywords))

# remove the template's guidance text (everything between keywords and the last body paragraph)
for el in list(body)[list(body).index(KEYWORDS) + 1:list(body).index(LAST_BODY)]:
    body.remove(el)
after = list(body)[list(body).index(LAST_BODY) + 1:]
for el in after:                                     # the trailing text-box note, keep the final sectPr
    if el.tag != qn("w:sectPr"):
        body.remove(el)


# ======================================================================= body blocks
def frame(p_el, top=True):
    """Make a paragraph part of a frame that spans both columns at the top of the page."""
    ppr = p_el.get_or_add_pPr()
    fp = OxmlElement("w:framePr")
    for k, v in (("w", str(TEXT_TWIPS)), ("hSpace", "0"), ("vSpace", "180"), ("wrap", "notBeside"),
                 ("vAnchor", "margin"), ("hAnchor", "margin"), ("xAlign", "center"), ("yAlign", "top")):
        fp.set(qn(f"w:{k}"), v)
    st = ppr.find(qn("w:pStyle"))
    if st is not None:
        st.addnext(fp)
    else:
        ppr.insert(0, fp)


def no_indent(p):
    p.paragraph_format.first_line_indent = Twips(0)


def picture_par(path, width_in, wide):
    p = new_par("Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(path, width=Inches(width_in))
    if wide:
        frame(p._p)
    return p


def caption_par(style, text, wide=False):
    p = new_par(style, strip_lead(inline(text)))
    if wide:
        frame(p._p)
    return p


def borders(cell, top=0, bottom=0):
    tcpr = cell._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for side, val in (("top", top), ("left", 0), ("bottom", bottom), ("right", 0)):
        e = OxmlElement(f"w:{side}")
        if val:
            e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(val)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        else:
            e.set(qn("w:val"), "nil")
        b.append(e)
    tcpr.append(b)


def table_block(tex):
    cap = re.search(r"\\caption\{(.*?)\}\s*\n", tex, re.S).group(1)
    caption_par("table head", cap).paragraph_format.keep_with_next = True
    spec = re.search(r"\\begin\{tabular\}\{(.*?)\}\s*\n", tex, re.S).group(1)
    cols = re.findall(r"([LC])\{([\d.]+)cm\}", spec)
    inner = tex[tex.index(r"\toprule") + len(r"\toprule"):tex.index(r"\bottomrule")]
    rows = []
    for line in re.split(r"\\\\", inner):
        line = line.replace(r"\midrule", "").strip()
        if line:
            rows.append([c.strip() for c in re.split(r"(?<!\\)&", line)])
    total = sum(float(w) for _, w in cols)
    widths = [int(COL_TWIPS * float(w) / total) for _, w in cols]
    t = doc.add_table(rows=len(rows), cols=len(cols))
    LAST_BODY.addprevious(t._tbl)
    t.alignment = 1
    tblpr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblpr.append(lay)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for tr in t._tbl.findall(qn("w:tr")):
        tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for ri, cells in enumerate(rows):
        for ci, text in enumerate(cells):
            cell = t.cell(ri, ci)
            cell.width = Twips(widths[ci])
            p = cell.paragraphs[0]
            p.style = doc.styles["table col head" if ri == 0 else "table copy"]
            add_runs(p, strip_lead(inline(text)))
            p.paragraph_format.keep_with_next = ri < len(rows) - 1
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (cols[ci][0] == "C" or ri == 0) else WD_ALIGN_PARAGRAPH.LEFT
            borders(cell, top=8 if ri == 0 else 0, bottom=4 if ri == 0 else (8 if ri == len(rows) - 1 else 0))
            mar = OxmlElement("w:tcMar")
            for side in ("left", "right"):
                e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), "40"); e.set(qn("w:type"), "dxa"); mar.append(e)
            cell._tc.get_or_add_tcPr().append(mar)
    sp = new_par("Normal")                       # space below the table
    sp.paragraph_format.space_after = Pt(4)


def equation_block(tex):
    label = re.search(r"\\label\{([^}]*)\}", tex)
    num = LABELS[label.group(1)] if label else None
    tex = re.sub(r"\\label\{[^}]*\}", "", tex)
    tex = tex.replace(r"\begin{split}", "").replace(r"\end{split}", "")
    lines = [l for l in re.split(r"\\\\", tex) if l.strip()]
    for k, l in enumerate(lines):
        p = new_par("equation")
        if len(lines) > 1:
            p.paragraph_format.space_before = Pt(12 if k == 0 else 0)
            p.paragraph_format.space_after = Pt(12 if k == len(lines) - 1 else 2)
        p.add_run("\t")
        p._p.append(omath(l, DISPLAY_PT))
        if k == len(lines) - 1:
            n = EQ_NUM()
            assert num is None or num == n, (num, n)
            r = p.add_run("\t(" + n + ")")
            r.font.name = "Times New Roman"


_eq = [0]


def EQ_NUM():
    _eq[0] += 1
    return str(_eq[0])


def list_block(tex, kind):
    items = re.split(r"\\item", tex)[1:]
    for it in items:
        it = it.strip()
        if kind == "itemize":
            new_par("bullet list", strip_lead(inline(it)))
        else:
            m = re.match(r"\[([^\]]*)\]\s*(.*)", it, re.S)
            p = new_par("Body Text", [("t", m.group(1) + "\t", {})] + strip_lead(inline(m.group(2))))
            pf = p.paragraph_format
            pf.left_indent = Twips(576); pf.first_line_indent = Twips(-576)
            pf.tab_stops.add_tab_stop(Twips(576))
            pf.space_after = Pt(2)


def text_block(chunk, after_eq):
    paras = [p for p in re.split(r"\n\s*\n", chunk) if p.strip()]
    for k, ptxt in enumerate(paras):
        p = new_par("Body Text", strip_lead(inline(ptxt.strip())))
        if k == 0 and after_eq:
            no_indent(p)


main = src[src.index(r"\maketitle") + len(r"\maketitle"):src.index(r"\bibliographystyle")]
main = re.sub(r"\\begin\{abstract\}.*?\\end\{abstract\}", "", main, flags=re.S)
main = re.sub(r"\\begin\{IEEEkeywords\}.*?\\end\{IEEEkeywords\}", "", main, flags=re.S)
TOKEN = re.compile(r"\\(section|subsection)\{([^}]*)\}(\s*\\label\{[^}]*\})?"
                   r"|\\begin\{(figure\*?|table|equation|enumerate|itemize)\}(.*?)\\end\{\4\}", re.S)
pos, after_eq = 0, False
for m in TOKEN.finditer(main):
    pre = main[pos:m.start()]
    if pre.strip():
        text_block(pre, after_eq and not re.match(r"\s*\n\s*\n", pre))
    after_eq = False
    pos = m.end()
    if m.group(1):
        new_par("Heading 1" if m.group(1) == "section" else "Heading 2", strip_lead(inline(m.group(2))))
        continue
    env, tex = m.group(4), m.group(5)
    if env.startswith("figure"):
        wide = env == "figure*"
        g = re.search(r"\\includegraphics\[width=([\d.]+)in\]\{([^}]+)\}", tex)
        width = min(float(g.group(1)), 6.9 if wide else 3.35)
        picture_par(os.path.join(FIGS, g.group(2)), width, wide)
        caption_par("figure caption", re.search(r"\\caption\{(.*)\}\s*\\label", tex, re.S).group(1), wide)
    elif env == "table":
        table_block(tex)
    elif env == "equation":
        equation_block(tex)
        after_eq = True
    else:
        list_block(tex, env)
tail = main[pos:]
if tail.strip():
    text_block(tail, after_eq)

# ---------------------------------------------------------------- references
new_par("Heading 5", [("t", "References", {})])
bib = src[src.index(r"\begin{thebibliography}"):src.index(r"\end{thebibliography}")]
entries = {m.group(1): m.group(2).strip() for m in
           re.finditer(r"\\bibitem\{([^}]+)\}(.*?)(?=\\bibitem|$)", bib, re.S)}
assert set(entries) == set(ORDER), set(entries) ^ set(ORDER)
for k, key in enumerate(ORDER):
    segs = strip_lead(inline(entries[key]))
    if k < len(ORDER) - 1:
        p = new_par("references", segs)
    else:                                            # the last one keeps the section break
        ppr = LAST_BODY.find(qn("w:pPr"))
        sect = ppr.find(qn("w:sectPr"))
        for ch in list(ppr):
            ppr.remove(ch)
        st = OxmlElement("w:pStyle"); st.set(qn("w:val"), "references")
        ppr.append(st)
        ppr.append(sect)
        set_text(LAST_BODY, segs)
        p = Paragraph(LAST_BODY, doc._body)
    p.paragraph_format.left_indent = Twips(354)
    p.paragraph_format.first_line_indent = Twips(-354)

cp = doc.core_properties
cp.title = title.replace("~", " ")
cp.author = authors[0][0]
cp.last_modified_by = authors[0][0]
cp.subject = "ICE2027 (GITAM's ELECTRONS 2027) submission"
doc.save(OUT)
print("saved", OUT, "| equations:", _eq[0], "| references:", len(ORDER))
