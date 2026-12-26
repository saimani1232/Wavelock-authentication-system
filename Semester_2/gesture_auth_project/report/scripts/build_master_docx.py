"""
Build the master Word report: report/WaveLock_Report_MASTER.docx

    python report/scripts/build_master_docx.py            # build + Word field update + PDF preview
    python report/scripts/build_master_docx.py --force    # overwrite even if the .docx was edited by hand

Sources: docs/Report format .docx (template, never modified), report/chapters/*.md,
report/figures/, project_details.md facts (below), notes/. Pending chapters/sections are
generated from the STATUS table in this file so the document always shows what remains.

Safety: the hash of the last build is stored in report/.master_build.json. If the .docx was
changed afterwards (e.g. edited in Word), the build stops instead of overwriting those edits.
"""
import copy
import datetime
import glob
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
PYLIB = os.environ.get("WAVELOCK_PYLIB", "")
if PYLIB:
    sys.path.insert(0, PYLIB)

import docx                                                   # noqa: E402
import docx.text.paragraph                                    # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER   # noqa: E402
from docx.oxml import OxmlElement, parse_xml                  # noqa: E402
from docx.oxml.ns import qn                                   # noqa: E402
from docx.shared import Cm, Pt, RGBColor                      # noqa: E402
from latex2mathml.converter import convert as latex2mml       # noqa: E402
from lxml import etree                                        # noqa: E402

TEMPLATE = os.path.join(PROJECT, "docs", "Report format .docx")
OUT = os.path.join(PROJECT, "report", "WaveLock_Report_MASTER.docx")
PDF = os.path.join(PROJECT, "report", "WaveLock_Report_MASTER_preview.pdf")
STATE = os.path.join(PROJECT, "report", ".master_build.json")
CHAPTERS = os.path.join(PROJECT, "report", "chapters")
FIGS = os.path.join(PROJECT, "report", "figures")
MML2OMML = r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

# ------------------------------------------------------------------ identity facts (project_details.md)
TITLE = "WaveLock"
SUBTITLE = "A Gesture based authentication system"
FULL_TITLE = f"{TITLE}: {SUBTITLE}"
STUDENTS = [("Donthineni Srikar Rao", "AV.SC.U4AIE23011"),
            ("Kandukoori Vedhamsh Pradhyumna", "AV.SC.U4AIE23020"),
            ("Kartika Gautama Sharad Rajavarapu", "AV.SC.U4AIE23022"),
            ("Macherla Sai Mani Kumar", "AV.SC.U4AIE23028")]
GUIDE, GUIDE_DESIG, GUIDE_DEPT = "Dr. K. S. L. Prasanna", "Assistant Professor", "Computer Science and Engineering"
BRANCH = "Computer Science and Engineering-Artificial Intelligence"
PANEL = [("Dr. Balaji T. K.", "Assistant Professor"), ("Dr. K. G. Raghavendra Narayan", "Assistant Professor"),
         ("Dr. P. Ravi Sankar", "Assistant Professor"), ("Dr. Riyanka Manna", "Assistant Professor")]

# ------------------------------------------------------------------ chapter plan and status
# kind: "md" = drafted from markdown files; "pending" = skeleton generated here.
DRAFTED, PENDING = "Drafted", "Pending"
# kind "refs" = reference list generated from the [@key] citations in the chapters (report/references.json).
PLAN = [
    dict(n=1, kind="md", files=["01_introduction.md"]),
    dict(n=2, kind="md", files=["02_literature_survey.md"]),
    dict(n=3, kind="md", files=["03_materials_methods.md"]),
    dict(n=4, kind="md",
         files=["04a_methodology_architecture.md", "04b_gesture_gates.md", "04c_identity_checks.md",
                "04d_complete_flowchart.md"]),
    dict(n=5, kind="md", files=["05_results_discussion.md"]),
    dict(n=6, kind="md", files=["06_conclusion.md"]),
    dict(n=7, title="References", kind="refs", label="ch-references", sections=[]),
]
ABSTRACT_FILE = "00_abstract.md"
PUBLICATIONS_FILE = "08_publications.md"
SYMBOLS_FILE = "09_symbols.md"                       # LIST OF SYMBOLS (front matter, after the abbreviations)
REFERENCES = os.path.join(PROJECT, "report", "references.json")
ALIASES = {"sec:benchmark-results": "sec:quantitative-results"}

ABBREVIATIONS = {
    "CMC": "Carpometacarpal (joint)", "CPU": "Central processing unit", "DIP": "Distal interphalangeal (joint)",
    "DTW": "Dynamic time warping", "FAR": "False acceptance rate", "FRR": "False rejection rate",
    "HTER": "Half total error rate", "IP": "Interphalangeal (joint)", "JSON": "JavaScript Object Notation",
    "MAD": "Median absolute deviation", "MCP": "Metacarpophalangeal (joint)", "ONNX": "Open Neural Network Exchange",
    "PIP": "Proximal interphalangeal (joint)", "RGB": "Red, green, blue (colour image)", "UI": "User interface",
    "CMIM": "Conditional mutual information maximisation", "CNN": "Convolutional neural network",
    "EEG": "Electroencephalography", "EER": "Equal error rate", "GAR": "Genuine accept rate",
    "GMM": "Gaussian mixture model", "HMM": "Hidden Markov model", "IAPMR": "Impostor attack presentation match rate",
    "IMU": "Inertial measurement unit", "KNN": "K-nearest neighbour", "LS-SVM": "Least-squares support vector machine",
    "RBF": "Radial basis function", "SDK": "Software development kit", "ST-GCN": "Spatial-temporal graph convolutional network",
    "SVM": "Support vector machine", "PIN": "Personal identification number",
}

TEMPLATE_NOTES = [
    "The dissertation report should be between 50 and 100 pages with foam/box binding.",
    "Your guide must verify this report before attending and submitting to the final review.",
    "Proposed work can be modified as per your requirements.",
    "Plagiarism report including AI must be less than 20%.",
    "New chapter should start with the new page.",
]


# Short titles for the List of Tables / Figures where the caption's first clause is too long (matched by prefix).
SHORT_CAPTIONS = {
    "The 21 MediaPipe hand landmarks": "The 21 MediaPipe hand landmarks used by WaveLock",
    "The six synthetic cohort gestures": "The six synthetic cohort gestures as per-frame finger states",
    "Wrist paths of the five enrolment": "Wrist paths of the five enrolment recordings of profile res",
    "Mean fingertip speed of enrolment recording 1": "Mean fingertip speed of enrolment recording 1, computed three ways",
    "Pipeline of AirAuth": "Pipeline of AirAuth (Aumi and Kratz)",
    "Pipeline of Leap Password": "Pipeline of Leap Password (Chahar et al.)",
    "Finger states of the five enrolment": "Smoothed finger states of the five enrolment samples of profile res",
    "Mean fingertip speed of enrolment sample 1": "Fingertip speed of a genuine sample and a synthetic jerky impostor",
    "End-to-end flow of registration": "End-to-end flow of registration and authentication",
    "Registration for a test user": "Registration screen",
}


# ================================================================== small XML helpers
def el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


_bm_id = [1000]


def add_bookmark(p_el, name, first=None, last=None):
    _bm_id[0] += 1
    s = el("w:bookmarkStart", **{"w:id": _bm_id[0], "w:name": name})
    e = el("w:bookmarkEnd", **{"w:id": _bm_id[0]})
    if first is None:
        ppr = p_el.find(qn("w:pPr"))
        (ppr.addnext if ppr is not None else (lambda x: p_el.insert(0, x)))(s)
        p_el.append(e)
    else:
        first.addprevious(s)
        last.addnext(e)


def bm_name(label):
    return ("bm_" + re.sub(r"[^A-Za-z0-9_]", "_", label))[:40]


# Child order required by the OOXML schema (Word rejects files with misordered properties).
ORDER = {
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr",
            "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
            "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
            "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
            "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr",
            "sectPr", "pPrChange"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar",
             "textDirection", "tcFitText", "vAlign", "hideMark"],
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize",
              "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"],
    "sectPr": ["headerReference", "footerReference", "footnotePr", "endnotePr", "type", "pgSz", "pgMar",
               "paperSrc", "pgBorders", "lnNumType", "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
               "titlePg", "textDirection", "bidi", "rtlGutter", "docGrid", "printerSettings", "sectPrChange"],
}


def insert_ordered(parent, child):
    """Insert child into a pPr/tcPr/tblPr at its schema position, replacing an existing one."""
    order = ORDER[etree.QName(parent).localname]
    name = etree.QName(child).localname
    for old in parent.findall(qn(f"w:{name}")):
        parent.remove(old)
    pos = order.index(name)
    for i, existing in enumerate(list(parent)):
        ln = etree.QName(existing).localname
        if ln in order and order.index(ln) > pos:
            existing.addprevious(child)
            return child
    parent.append(child)
    return child


def set_shading(pr, fill):
    insert_ordered(pr, el("w:shd", **{"w:val": "clear", "w:color": "auto", "w:fill": fill}))


def para_border(p, color="E0A800"):
    bdr = el("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        bdr.append(el(f"w:{side}", **{"w:val": "single", "w:sz": 8, "w:space": 4, "w:color": color}))
    insert_ordered(p._p.get_or_add_pPr(), bdr)


def table_setup(t, width_twips, border_color=None):
    tblpr = t._tbl.tblPr
    insert_ordered(tblpr, el("w:tblW", **{"w:w": width_twips, "w:type": "dxa"}))
    if border_color:
        b = el("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b.append(el(f"w:{side}", **{"w:val": "single", "w:sz": 4, "w:space": 0, "w:color": border_color}))
        insert_ordered(tblpr, b)
    insert_ordered(tblpr, el("w:tblLayout", **{"w:type": "fixed"}))


def field_run(instr, cached):
    """A complete field as a list of run elements (begin / instr / separate / cached / end)."""
    def r_with(child):
        r = el("w:r"); r.append(child); return r
    b = r_with(el("w:fldChar", **{"w:fldCharType": "begin"}))
    it = el("w:instrText"); it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve"); it.text = f" {instr} "
    i = r_with(it)
    s = r_with(el("w:fldChar", **{"w:fldCharType": "separate"}))
    t = el("w:t"); t.text = cached; c = r_with(t)
    e = r_with(el("w:fldChar", **{"w:fldCharType": "end"}))
    return [b, i, s, c, e]


def page_break_before(p):
    p.paragraph_format.page_break_before = True


def page_numbering(sect, fmt=None):
    """Page numbers of a section restart at 1 in the given format ("lowerRoman", "decimal")."""
    for old in sect.findall(qn("w:pgNumType")):
        sect.remove(old)
    if fmt:
        insert_ordered(sect, el("w:pgNumType", **{"w:fmt": fmt, "w:start": 1}))


def section_break_para(body_sect, fmt=None):
    """An empty paragraph that ends a section (next-page break). It has no header of its own here;
    headers are assigned after the build (see Builder.section_headers)."""
    sect = copy.deepcopy(body_sect)
    for tag in ("w:headerReference", "w:footerReference", "w:titlePg", "w:type"):
        for x in sect.findall(qn(tag)):
            sect.remove(x)
    page_numbering(sect, fmt)
    p = el("w:p"); ppr = el("w:pPr"); p.append(ppr)
    sp = el("w:spacing", **{"w:before": 0, "w:after": 0, "w:line": 240, "w:lineRule": "auto"})
    insert_ordered(ppr, sp)
    insert_ordered(ppr, sect)
    return p


def keep_next(p):
    p.paragraph_format.keep_with_next = True


# ================================================================== math
_xslt = None


def omml(latex, display):
    global _xslt
    if _xslt is None:
        _xslt = etree.XSLT(etree.parse(MML2OMML))
    mml = latex2mml(latex.strip(), display="block" if display else "inline")
    tree = etree.fromstring(mml.encode())
    for node in list(tree.iter("{*}mi", "{*}mo")):     # max, min, median, arccos, ... set upright
        if node.text and len(node.text) > 1 and node.text.isalpha():
            node.tag = etree.QName(node).namespace and f"{{{etree.QName(node).namespace}}}mi" or "mi"
            node.set("mathvariant", "normal")
    res = _xslt(tree).getroot()
    node = parse_xml(etree.tostring(res))
    if display and node.tag != f"{{{M}}}oMathPara":
        para = parse_xml(f'<m:oMathPara xmlns:m="{M}"/>'); para.append(node); node = para
    if not display and node.tag == f"{{{M}}}oMathPara":
        node = node.find(f"{{{M}}}oMath")
    return node


# ================================================================== markdown parsing (subset used in report/chapters)
def parse_md(text):
    blocks, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            i += 1; continue
        m = re.match(r"^(#{1,3})\s+(.*?)\s*(\{#([\w:-]+)\})?\s*$", ln)
        if m:
            blocks.append(dict(t="h", level=len(m.group(1)), text=m.group(2), label=m.group(4))); i += 1; continue
        if s.startswith("::: pending"):
            body = []; i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                body.append(lines[i].strip()); i += 1
            blocks.append(dict(t="pending", text=" ".join(x for x in body if x))); i += 1; continue
        if s == "$$":
            body = []; i += 1
            while not lines[i].strip().startswith("$$"):
                body.append(lines[i]); i += 1
            lab = re.search(r"\{#(eq:[\w-]+)\}", lines[i])
            blocks.append(dict(t="eq", latex="\n".join(body), label=lab.group(1) if lab else None)); i += 1; continue
        if s.startswith("```"):
            hdr = s[3:]; body = []; i += 1
            while not lines[i].strip().startswith("```"):
                body.append(lines[i]); i += 1
            lab = re.search(r"#(lst:[\w-]+)", hdr); cap = re.search(r'caption="([^"]*)"', hdr)
            blocks.append(dict(t="code", lines=body, label=lab.group(1) if lab else None,
                               caption=cap.group(1) if cap else "")); i += 1; continue
        m = re.match(r"^!\[(.*)\]\((.*?)\)\{(.*?)\}\s*$", s)
        if m:
            attrs = m.group(3)
            lab = re.search(r"#(fig:[\w-]+)", attrs); wd = re.search(r"width=([\d.]+)cm", attrs)
            blocks.append(dict(t="fig", caption=m.group(1), path=m.group(2), label=lab.group(1) if lab else None,
                               width=float(wd.group(1)) if wd else 15.8)); i += 1; continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            rows = [r for r in rows if not all(re.fullmatch(r":?-{3,}:?", c) for c in r)]
            cap, lab = "", None
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith(": "):
                cm = re.match(r"^:\s+(.*?)\s*\{#(tbl:[\w-]+)\}\s*$", lines[j].strip())
                cap, lab = (cm.group(1), cm.group(2)) if cm else (lines[j].strip()[2:], None)
                i = j + 1
            blocks.append(dict(t="table", rows=rows, caption=cap, label=lab)); continue
        m = re.match(r"^(\s*)(-|\d+\.)\s+(.*)$", ln)
        if m:
            items = []
            while i < len(lines):
                l2 = lines[i]
                mm = re.match(r"^(\s*)(-|\d+\.)\s+(.*)$", l2)
                if mm:
                    lvl = 1 if len(mm.group(1)) >= 2 else 0
                    items.append(dict(level=lvl, ordered=mm.group(2) != "-", text=mm.group(3))); i += 1
                elif l2.strip() and l2.startswith("   ") and items:
                    if i > 0 and not lines[i - 1].strip():
                        items.append(dict(level=0, ordered=None, text=l2.strip()))   # continuation paragraph
                    else:
                        items[-1]["text"] += " " + l2.strip()
                    i += 1
                elif not l2.strip() and i + 1 < len(lines) and (re.match(r"^(\s*)(-|\d+\.)\s+", lines[i + 1])
                                                                  or lines[i + 1].startswith("   ")):
                    i += 1
                else:
                    break
            blocks.append(dict(t="list", items=items)); continue
        body = [s]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||!\[|```|\$\$|:::|\s*-\s|\s*\d+\.\s)", lines[i]):
            body.append(lines[i].strip()); i += 1
        blocks.append(dict(t="p", text=" ".join(body)))
    return blocks


# ================================================================== the builder
class Builder:
    def __init__(self):
        self.d = docx.Document(TEMPLATE)
        self.refs = {}            # label -> (display text, bookmark)
        self.todo, self.refmarks, self.unresolved = [], [], []
        self.bib = {k: v for k, v in json.load(open(REFERENCES, encoding="utf-8")).items() if not k.startswith("_")}
        self.cite_order, self.bad_cites = [], []
        self.list_num_base = None
        self._num_next = 300

    # -------------------------------------------------------------- styles and numbering
    def prepare_styles(self):
        st = self.d.styles
        st["cfr_Chaptercontent"].font.size = Pt(12)          # body 12 pt (CLAUDE.md / project_details.md)
        st["cfr_Listpoint"].font.size = Pt(12)
        st["Caption"].font.size = Pt(11)
        # Contents levels: number at `num`, title at `text` (hanging indent, so wrapped titles align under the title),
        # page number on a dot-leader right tab at the text width; the right indent keeps titles clear of the numbers.
        text_width = 21.59 - 3.2 - 2.3
        for k, num, text in ((1, 0.0, 0.0), (2, 0.6, 2.0), (3, 1.4, 3.0)):
            pf = st[f"toc {k}"].paragraph_format
            pf.left_indent = Cm(text); pf.first_line_indent = Cm(num - text); pf.right_indent = Cm(1.8)   # 1.8: no title ends where Word would push the page number onto its own line
            pf.space_before = Pt(4); pf.space_after = Pt(0); pf.line_spacing = 1.25
            pf.tab_stops.clear_all()
            if text > num:
                pf.tab_stops.add_tab_stop(Cm(text), WD_TAB_ALIGNMENT.LEFT)
            pf.tab_stops.add_tab_stop(Cm(text_width), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            st[f"toc {k}"].font.bold = k == 1        # only chapter entries bold (front-matter entries: word_finish)
        numbering = self.d.part.numbering_part.element
        defs = {
            90: [("bullet", "\u2022", 1080), ("bullet", "\u2013", 1440)],
            91: [("decimal", "%1.", 1080), ("bullet", "\u2013", 1440)],
        }
        last_abs = numbering.findall(qn("w:abstractNum"))[-1]
        for aid, lvls in defs.items():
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

    def new_num(self, abstract_id):
        numbering = self.d.part.numbering_part.element
        n = self._num_next; self._num_next += 1
        num = el("w:num", **{"w:numId": n}); num.append(el("w:abstractNumId", **{"w:val": abstract_id}))
        ov = el("w:lvlOverride", **{"w:ilvl": 0}); ov.append(el("w:startOverride", **{"w:val": 1})); num.append(ov)
        numbering.append(num)
        return n

    # -------------------------------------------------------------- inline text
    INLINE = re.compile(r"(`[^`]+`|\$[^$]+\$|\*\*.+?\*\*|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*])|"
                        r"\[@[^\]]+\]|@(?:fig|eq|tbl|lst|sec):[\w-]+|\[TODO:[^\]]*\]|\[REF:[^\]]*\])")

    def cite(self, part):
        """[@a; @b] -> '[1], [2]' numbered by first citation (IEEE)."""
        out = []
        for k in (x.strip().lstrip("@") for x in part[1:-1].split(";")):
            if k not in self.bib:
                self.bad_cites.append(k); out.append(f"[cite?: {k}]"); continue
            if k not in self.cite_order:
                self.cite_order.append(k)
            out.append(f"[{self.cite_order.index(k) + 1}]")
        return ", ".join(out)

    def resolve(self, label):
        label = ALIASES.get(label, label)
        return self.refs.get(label)

    def ref_text(self, label):
        r = self.resolve(label)
        if r:
            return r[0]
        self.unresolved.append(label)
        return None

    def sub_refs_in_latex(self, latex):
        def rep(m):
            r = self.resolve(m.group(0)[1:])
            return r[0].replace("Equation ", "Eq. ") if r else "?"
        return re.sub(r"@(?:fig|eq|tbl|lst|sec):[\w-]+", rep, latex)

    def add_inline(self, p, text, bold=False, italic=False, highlight=None, size=None, color=None):
        for part in self.INLINE.split(text):
            if not part:
                continue
            if part.startswith("`") and part.endswith("`"):
                code = re.sub(r"([/_:.])", "\\1\u200b", part[1:-1])     # allow line breaks inside long names
                r = p.add_run(code); r.font.name = "Consolas"; r.font.size = Pt(size - 1.5 if size else 10.5)
                r.bold = bold; r.italic = italic
            elif part.startswith("$") and part.endswith("$") and len(part) > 2:
                p._p.append(omml(self.sub_refs_in_latex(part[1:-1]), display=False))
            elif part.startswith("**") and part.endswith("**"):
                self.add_inline(p, part[2:-2], bold=True, italic=italic, highlight=highlight, size=size, color=color)
            elif part.startswith("*") and part.endswith("*") and len(part) > 2:
                self.add_inline(p, part[1:-1], bold=bold, italic=True, highlight=highlight, size=size, color=color)
            elif part.startswith("[@"):
                txt = self.cite(part)
                r = p.add_run(txt); r.bold = bold
                if "cite?" in txt:
                    r.font.highlight_color = 7
                if size:
                    r.font.size = Pt(size)
            elif part.startswith("@"):
                label = part[1:]; txt = self.ref_text(label)
                if txt:
                    h = el("w:hyperlink", **{"w:anchor": self.resolve(label)[1], "w:history": 1})
                    r = el("w:r"); t = el("w:t"); t.text = txt; r.append(t)
                    if bold:
                        rpr = el("w:rPr"); rpr.append(el("w:b")); r.insert(0, rpr)
                    h.append(r); p._p.append(h)
                else:
                    r = p.add_run(f"[ref pending: {label}]"); r.font.highlight_color = 7   # yellow
            elif part.startswith("[TODO:"):
                self.todo.append(part)
                r = p.add_run(part); r.font.highlight_color = 7; r.bold = bold
            elif part.startswith("[REF:"):
                self.refmarks.append(part)
                r = p.add_run(part); r.font.highlight_color = 3; r.bold = bold          # turquoise
            else:
                r = p.add_run(part); r.bold = bold; r.italic = italic
                if highlight:
                    r.font.highlight_color = highlight
                if size:
                    r.font.size = Pt(size)
                if color:
                    r.font.color.rgb = RGBColor.from_string(color)

    # -------------------------------------------------------------- numbering pass
    def number(self, chapters):
        """Assign numbers to headings, figures, tables, equations and listings (Word shows the same)."""
        for ch in chapters:
            n = ch["n"]; s2 = s3 = 0; cnt = {"fig": 0, "tbl": 0, "eq": 0, "lst": 0}
            self.refs[f"sec:{ch['label']}"] = (f"Chapter {n}", bm_name(f"sec:{ch['label']}"))
            for b in ch["blocks"]:
                if b["t"] == "h" and b["level"] == 2:
                    s2 += 1; s3 = 0; b["num"] = f"{n}.{s2}"
                elif b["t"] == "h" and b["level"] == 3:
                    s3 += 1; b["num"] = f"{n}.{s2}.{s3}"
                elif b["t"] in ("fig", "table", "eq", "code"):
                    key = {"fig": "fig", "table": "tbl", "eq": "eq", "code": "lst"}[b["t"]]
                    cnt[key] += 1; b["num"] = f"{n}.{cnt[key]}"
                if b.get("label") and b.get("num"):
                    word = {"h": "Section", "fig": "Figure", "table": "Table", "eq": "Equation", "code": "Listing"}[b["t"]]
                    self.refs[b["label"]] = (f"{word} {b['num']}", bm_name(b["label"]))

    # -------------------------------------------------------------- block renderers
    def body_para(self, text, style="cfr_Chaptercontent"):
        p = self.d.add_paragraph(style=style)
        self.add_inline(p, text)
        return p

    def heading(self, b, chapter=None):
        if b["level"] == 1:
            p = self.d.add_paragraph(style="Heading 1")
            page_break_before(p)
            r = p.add_run(); r.add_break()
            p.add_run(b["text"])
        else:
            p = self.d.add_paragraph(style=f"Heading {b['level']}")
            self.add_inline(p, b["text"], bold=True)       # add_inline writes bold explicitly; headings are bold
        if b.get("label"):
            add_bookmark(p._p, bm_name(b["label"]))
        return p

    def pending_box(self, text):
        p = self.d.add_paragraph(style="cfr_Chaptercontent")
        p.paragraph_format.first_line_indent = Cm(0)
        set_shading(p._p.get_or_add_pPr(), "FFF4CC"); para_border(p)
        if text.startswith("PENDING"):
            head, _, rest = text.partition(":")
            r = p.add_run(head + ":"); r.bold = True; r.font.color.rgb = RGBColor(0x9C, 0x5B, 0x00)
            self.add_inline(p, rest, italic=False)
        else:
            self.add_inline(p, text)
        return p

    def caption(self, kind, num, label, text, above):
        p = self.d.add_paragraph(style="Caption")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.left_indent = Cm(0); p.paragraph_format.first_line_indent = Cm(0)
        chap, seq = num.split(".")
        r0 = p.add_run(f"{kind} {chap}.")
        for fr in field_run(f"SEQ {kind} \\* ARABIC \\s 1", seq):
            p._p.append(fr)
        p.add_run(": ")
        self.add_inline(p, text, bold=False)
        if label:
            add_bookmark(p._p, bm_name(label), first=r0._r, last=p._p[-1])
        # The template's Caption style has keep-with-next on. Above a table that is right; below a figure it chained
        # figure + caption to the next paragraph and pushed whole figures to the next page.
        p.paragraph_format.keep_with_next = bool(above)
        return p

    def figure(self, b):
        path = os.path.normpath(os.path.join(CHAPTERS, b["path"]))
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; keep_next(p)
        p.paragraph_format.space_before = Pt(6)
        # single spacing: with the Normal style's 1.15 multiple spacing Word stretches the picture line by 15%
        p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(path, width=Cm(min(15.8, b["width"])))
        self.caption("Figure", b["num"], b["label"], b["caption"], above=False)

    def table(self, b):
        self.caption("Table", b["num"], b["label"], b["caption"], above=True)
        rows = b["rows"]; ncol = len(rows[0])
        t = self.d.add_table(rows=len(rows), cols=ncol)
        table_setup(t, 8958, "808080")                                     # 15.8 cm wide
        lens = [max(len(re.sub(r"[`*$\\{}]", "", r[c])) for r in rows) + 4 for c in range(ncol)]
        widths = [max(1100, int(8958 * L / sum(lens))) for L in lens]
        scale = 8958 / sum(widths); widths = [int(w * scale) for w in widths]
        for ri, row in enumerate(rows):
            tr = t.rows[ri]
            if ri == 0:
                trpr = tr._tr.get_or_add_trPr(); trpr.append(el("w:tblHeader"))
            for ci in range(ncol):
                cell = tr.cells[ci]
                cell.width = docx.shared.Twips(widths[ci])
                if ri == 0:
                    set_shading(cell._tc.get_or_add_tcPr(), "E7E6E6")
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.line_spacing = 1.0
                txt = row[ci] if ci < len(row) else ""
                self.add_inline(p, txt, bold=(ri == 0), size=10)
                for r in p.runs:
                    if r.font.size is None:
                        r.font.size = Pt(10)
        self.d.add_paragraph().paragraph_format.space_after = Pt(4)

    def equation(self, b):
        t = self.d.add_table(rows=1, cols=3)
        table_setup(t, 9100)
        for w, cell in zip((500, 7400, 1200), t.rows[0].cells):
            cell.width = docx.shared.Twips(w)
            insert_ordered(cell._tc.get_or_add_tcPr(), el("w:vAlign", **{"w:val": "center"}))
        mid = t.rows[0].cells[1].paragraphs[0]; mid.alignment = WD_ALIGN_PARAGRAPH.CENTER
        mid._p.append(omml(self.sub_refs_in_latex(b["latex"]), display=True))
        right = t.rows[0].cells[2].paragraphs[0]; right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = right.add_run(f"({b['num']})")
        if b.get("label"):
            add_bookmark(right._p, bm_name(b["label"]), first=r0._r, last=r0._r)

    def code(self, b):
        self.caption("Listing", b["num"], b["label"], b["caption"], above=True)
        for k, line in enumerate(b["lines"]):
            p = self.d.add_paragraph()
            pf = p.paragraph_format
            pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.0; pf.left_indent = Cm(0.4)
            pf.keep_with_next = k < len(b["lines"]) - 1
            set_shading(p._p.get_or_add_pPr(), "F2F2F2")
            r = p.add_run(line if line else " "); r.font.name = "Consolas"; r.font.size = Pt(8.5)
        self.d.add_paragraph().paragraph_format.space_after = Pt(4)

    def list_block(self, b):
        cur = None                                            # (numId, ordered) of the current top-level list
        for it in b["items"]:
            if it["ordered"] is None:                         # continuation paragraph inside a list
                p = self.d.add_paragraph(style="cfr_Listpoint")
                p.paragraph_format.left_indent = Cm(1.9); p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_after = Pt(4)
                self.add_inline(p, it["text"]); continue
            lvl = it["level"]
            if lvl == 0 and (cur is None or cur[1] != it["ordered"]):
                cur = (self.new_num(91 if it["ordered"] else 90), it["ordered"])
            if cur is None:
                cur = (self.new_num(90), False)
            num_id = cur[0]
            p = self.d.add_paragraph(style="cfr_Listpoint")
            numpr = el("w:numPr"); numpr.append(el("w:ilvl", **{"w:val": lvl})); numpr.append(el("w:numId", **{"w:val": num_id}))
            insert_ordered(p._p.get_or_add_pPr(), numpr)
            p.paragraph_format.left_indent = Cm(1.9 if lvl == 0 else 2.54)
            p.paragraph_format.first_line_indent = Cm(-0.635)
            p.paragraph_format.space_after = Pt(3)
            self.add_inline(p, it["text"])

    def reference_list(self):
        """IEEE numeric list in order of first citation (only verified entries from references.json)."""
        for n, key in enumerate(self.cite_order, 1):
            p = self.d.add_paragraph(style="cfr_ReferDetail")
            pf = p.paragraph_format
            pf.left_indent = Cm(1.0); pf.first_line_indent = Cm(-1.0); pf.space_after = Pt(4)
            add_bookmark(p._p, ("bm_ref_" + re.sub(r"[^A-Za-z0-9_]", "_", key))[:40])
            self.add_inline(p, f"[{n}]\t" + self.bib[key], size=11)

    def render(self, blocks):
        for b in blocks:
            {"h": self.heading, "p": lambda x: self.body_para(x["text"]), "pending": lambda x: self.pending_box(x["text"]),
             "fig": self.figure, "table": self.table, "eq": self.equation, "code": self.code,
             "list": self.list_block}[b["t"]](b)

    # -------------------------------------------------------------- front matter
    @staticmethod
    def set_text(p, text, keep_bold=None):
        runs = [r for r in p.runs if not r._r.xpath(".//w:drawing|.//w:pict")]
        if not runs:
            p.add_run(text); return
        runs[0].text = text
        runs[0].font.color.rgb = None            # template placeholders are red; filled text uses the style colour
        runs[0].font.highlight_color = None
        for r in runs[1:]:
            r._r.getparent().remove(r._r)

    def fill_front_matter(self):
        ps = self.d.paragraphs
        find = lambda s: next(p for p in ps if s in p.text)
        title = ps[0]
        self.set_text(title, TITLE.upper())
        sub = copy.deepcopy(title._p); title._p.addnext(sub)
        subp = docx.text.paragraph.Paragraph(sub, title._parent); self.set_text(subp, SUBTITLE)
        for r in subp.runs:
            r.font.size = Pt(14); r.bold = False
        students = [p for p in ps if re.match(r"Student name ?\d", p.text.strip())]
        # The template styles the student lines as Heading 3, which puts them into the contents.
        # Give them a copy of Heading 3's formatting without numbering / outline level.
        styles_el = self.d.styles.element
        h3 = next(s for s in styles_el.findall(qn("w:style")) if s.get(qn("w:styleId")) == "Heading3")
        sn = copy.deepcopy(h3); sn.set(qn("w:styleId"), "cfrStudentLine")
        sn.find(qn("w:name")).set(qn("w:val"), "cfr_StudentLine")
        for tag in ("w:pPr/w:numPr", "w:pPr/w:outlineLvl", "w:next", "w:link"):
            for x in sn.findall(qn(tag) if "/" not in tag else "/".join(qn(t) for t in tag.split("/"))):
                x.getparent().remove(x)
        h3.addnext(sn)
        for p, (name, reg) in zip(students, STUDENTS):
            self.set_text(p, f"{name} [{reg}]")
            p._p.get_or_add_pPr().get_or_add_pStyle().set(qn("w:val"), "cfrStudentLine")
        abstract = next(p for p in ps if p.text.strip() == "ABSTRACT")
        insert_ordered(abstract._p.get_or_add_pPr(), el("w:outlineLvl", **{"w:val": 0}))
        self.set_text(find("Guide Name"), GUIDE)
        self.set_text(find("computer science and engineering/"), BRANCH)
        cert = find("This is to certify")
        names = ", ".join(f"{n} ({r})" for n, r in STUDENTS[:-1]) + f" and {STUDENTS[-1][0]} ({STUDENTS[-1][1]})"
        self.set_text(cert, f"This is to certify that the project report entitled \u201c{FULL_TITLE}\u201d submitted by "
                            f"{names} in partial fulfillment of the requirements for the award of Degree Bachelor of "
                            f"Technology in {BRANCH} is a Bonafide record of the work carried out under our guidance "
                            f"and supervision at School of Computing, Amrita Vishwa Vidyapeetham, Amaravati.")
        g = find("Name of the Guide"); self.set_text(g, g.text.replace("Name of the Guide", GUIDE))
        dsg = find("Designation :"); self.set_text(dsg, dsg.text.replace("Designation :", GUIDE_DESIG))
        for p, (n, d) in zip([p for p in ps if p.text.strip() == "Name/designation/sign with date"], PANEL):
            self.set_text(p, f"{n}/{d}/sign with date")
        dec = find("We the undersigned")
        t = dec.text.replace("<Title of the Project>", f"\u201c{FULL_TITLE}\u201d")
        t = t.replace("Guide Name, Designation, Computer Science and Engineering/ Computer Science and Engineering-Artificial Intelligence",
                      f"{GUIDE}, {GUIDE_DESIG}, {GUIDE_DEPT}")
        self.set_text(dec, t)
        # Declaration signatures: the template's tab-aligned lines broke with real names; use a borderless table
        sig_ps = [p for p in ps if re.match(r"Student name\d", p.text.strip())]
        t = self.d.add_table(rows=len(STUDENTS) + 1, cols=2)
        sig_ps[0]._p.addprevious(t._tbl)
        table_setup(t, 9000)
        for ri, row in enumerate([("Name of the Student", "Signature")] + [(f"{n} ({r})", "") for n, r in STUDENTS]):
            tr = t.rows[ri]
            trpr = tr._tr.get_or_add_trPr()
            trpr.append(el("w:trHeight", **{"w:val": 400 if ri == 0 else 680, "w:hRule": "atLeast"}))
            for ci, (cell, w) in enumerate(zip(tr.cells, (6700, 2300))):
                cell.width = docx.shared.Twips(w)
                insert_ordered(cell._tc.get_or_add_tcPr(), el("w:vAlign", **{"w:val": "bottom"}))
                if ci == 1 and ri > 0:                       # dotted line to sign on
                    b = el("w:tcBorders")
                    b.append(el("w:bottom", **{"w:val": "dotted", "w:sz": 6, "w:space": 0, "w:color": "808080"}))
                    insert_ordered(cell._tc.get_or_add_tcPr(), b)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.0
                r = p.add_run(row[ci]); r.font.size = Pt(12); r.bold = ri == 0; r.font.name = "Times New Roman"
        for p in sig_ps:
            p._p.getparent().remove(p._p)
        ack_runs = [r for p in ps if p.style.name == "cfr_Ackcontent" and "Nageswara Rao" in p.text for r in p.runs]
        for r_prev, r in zip(ack_runs, ack_runs[1:]):
            if r.text.startswith(". M. Nageswara Rao") and r_prev.text == "Prof":
                r_prev.text = "Dr"                           # chairperson is "Dr." (confirmed by the team)
        ack = find("We wish to record")
        panel_txt = ", ".join(f"{n}, {d}" for n, d in PANEL[:-1]) + f" and {PANEL[-1][0]}, {PANEL[-1][1]}"
        t = ack.text.replace("Guide Name, Designation", f"{GUIDE}, {GUIDE_DESIG}").replace("his / her", "her")
        t = t.replace("<all Panel members Name, Designation>", panel_txt).replace("helped me", "helped us")
        self.set_text(ack, t)
        ack_names = [p for p in ps if re.match(r"Student\d NAme", p.text.strip())]
        for p, (n, _) in zip(ack_names, STUDENTS):
            self.set_text(p, n)
            # the template's 10 cm indent leaves too narrow a column: long names wrapped onto an extra page
            pf = p.paragraph_format
            pf.left_indent = Cm(0); pf.first_line_indent = Cm(0)
            pf.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            pf.space_before = Pt(0); pf.space_after = Pt(0); pf.keep_with_next = p is not ack_names[-1]
        # empty template paragraphs after the names spill onto a blank page (CONTENTS has page-break-before)
        nxt = ack_names[-1]._p.getnext()
        while (nxt is not None and nxt.tag == qn("w:p") and not "".join(nxt.itertext()).strip()
               and not nxt.findall(".//" + qn("w:sectPr")) and not nxt.findall(".//" + qn("w:drawing"))):
            gone, nxt = nxt, nxt.getnext(); gone.getparent().remove(gone)
        for s in ("Maximum of 250 Words", "with font size 12"):
            p = find(s); p._p.getparent().remove(p._p)
        self.set_text(find("October- 2026"), "October 2026")
        # the template marks placeholders in red; filled front matter uses normal ink (incl. list numbers)
        for p in self.d.paragraphs:
            if p.text.strip() == "CONTENTS":
                break
            for c in p._p.xpath(".//w:color"):
                if c.get(qn("w:val"), "").upper() in ("FF0000", "C00000", "RED", "EE0000"):
                    c.getparent().remove(c)
        abs_p = next(p for p in self.d.paragraphs if p.style.name == "cfr_Abstract")
        paras = [b["text"] for b in parse_md(open(os.path.join(CHAPTERS, ABSTRACT_FILE), encoding="utf-8").read())
                 if b["t"] == "p"]
        self.abstract_words = sum(len(t.split()) for t in paras)
        anchor = abs_p
        for k, t in enumerate(paras):
            p = abs_p if k == 0 else docx.text.paragraph.Paragraph(copy.deepcopy(abs_p._p), abs_p._parent)
            if k:
                for r in p.runs:
                    r._r.getparent().remove(r._r)
                anchor._p.addnext(p._p); anchor = p
            self.add_inline(p, t, size=12)

    @staticmethod
    def short_caption(text):
        """List-of-tables/figures title: the caption's first clause, without parentheses, citations or markup."""
        t = re.sub(r"\s*\[@[^\]]+\]", "", text)
        t = re.sub(r"[`*]|\\", "", t)
        t = re.sub(r"\s*\([^()]*\)", "", t)
        t = re.split(r"(?<=[a-z0-9)])\.\s|:\s", t)[0].rstrip(". ")
        for prefix, short in SHORT_CAPTIONS.items():
            if t.startswith(prefix):
                return short
        return t

    def caption_list_table(self, kind, chapters):
        """List of tables / figures as a real table: number, short title, page (PAGEREF to the caption bookmark)."""
        key = {"Table": "table", "Figure": "fig"}[kind]
        items = [b for ch in chapters for b in ch.get("blocks", []) if b["t"] == key]
        t = self.d.add_table(rows=len(items) + 1, cols=3)
        table_setup(t, 9000, "A0A0A0")
        widths = (1400, 6350, 1250)
        for ri in range(len(items) + 1):
            tr = t.rows[ri]
            if ri == 0:
                tr._tr.get_or_add_trPr().append(el("w:tblHeader"))
            for ci, cell in enumerate(tr.cells):
                cell.width = docx.shared.Twips(widths[ci])
                insert_ordered(cell._tc.get_or_add_tcPr(), el("w:vAlign", **{"w:val": "center"}))
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.0
                if ci != 1:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if ri == 0:
                    set_shading(cell._tc.get_or_add_tcPr(), "E7E6E6")
                    r = p.add_run((f"{kind} No.", "Title", "Page No.")[ci]); r.bold = True; r.font.size = Pt(11)
                    continue
                b = items[ri - 1]
                if ci == 0:
                    r = p.add_run(b["num"]); r.font.size = Pt(11)
                elif ci == 1:
                    r = p.add_run(self.short_caption(b["caption"])); r.font.size = Pt(11)
                else:
                    for fr in field_run(f"PAGEREF {bm_name(b['label'])} \\h", "?"):
                        p._p.append(fr)
                    for rr in p._p.findall(qn("w:r")):
                        rpr = el("w:rPr"); rpr.append(el("w:sz", **{"w:val": 22})); rr.insert(0, rpr)
        return t._tbl

    def replace_contents(self, chapters):
        body = self.d.element.body
        contents = next(p for p in self.d.paragraphs if p.text.strip() == "CONTENTS")
        tbl = contents._p.getnext()
        assert tbl.tag == qn("w:tbl")
        anchor = contents._p
        def heading_like(text, listed=True):
            h = copy.deepcopy(contents._p)
            hp = docx.text.paragraph.Paragraph(h, contents._parent); self.set_text(hp, text)
            hp.paragraph_format.page_break_before = True
            if listed:
                insert_ordered(h.find(qn("w:pPr")), el("w:outlineLvl", **{"w:val": 0}))   # listed in contents
            return h
        self.heading_like = heading_like
        def field_para(instr, hint):
            p = el("w:p")
            for fr in field_run(instr, hint):
                p.append(fr)
            return p
        # Front-matter order (team decision 2026-10-02, following the senior batch's report): Title, Certificate,
        # Declaration (unnumbered pages), then CONTENTS, Acknowledgement, List of Figures, List of Tables,
        # List of Symbols, List of Abbreviations, Abstract (pages i, ii, ...). Chapter 1 starts at page 1.
        abs_h = next(p for p in self.d.paragraphs if p.text.strip() == "ABSTRACT")
        block, nxt = [abs_h._p], abs_h._p.getnext()
        while nxt is not None and not nxt.xpath('.//w:br[@w:type="page"]'):
            block.append(nxt); nxt = nxt.getnext()
        decl = nxt.getnext()                       # template: empty page-break paragraph, then DECLARATION
        nxt.getparent().remove(nxt)
        docx.text.paragraph.Paragraph(decl, contents._parent).paragraph_format.page_break_before = True
        for e in block:
            e.getparent().remove(e)
        docx.text.paragraph.Paragraph(abs_h._p, contents._parent).paragraph_format.page_break_before = True
        decl_block, e = [], decl                   # Declaration + Acknowledgement: everything up to CONTENTS
        while e is not contents._p:
            assert not e.findall(".//" + qn("w:sectPr")), "section break inside declaration/acknowledgement"
            decl_block.append(e); e = e.getnext()
        for e in decl_block:
            e.getparent().remove(e)
        def is_empty(e):
            return (e.tag == qn("w:p") and not "".join(t.text or "" for t in e.iter(qn("w:t"))).strip()
                    and not e.findall(".//" + qn("w:sectPr")) and not e.findall(".//" + qn("w:drawing"))
                    and not e.findall(".//" + qn("w:br")))
        # spacer paragraphs: one after the certificate gave a blank page; eleven before ACKNOWLEDGEMENT
        # pushed it to a new page only by filling the page (and pushed the names off its end)
        while contents._p.getprevious() is not None and is_empty(contents._p.getprevious()):
            contents._p.getparent().remove(contents._p.getprevious())
        ack = next(e for e in decl_block if "".join(t.text or "" for t in e.iter(qn("w:t"))).strip() == "ACKNOWLEDGEMENT")
        k = decl_block.index(ack)
        while k > 0 and is_empty(decl_block[k - 1]):
            decl_block.pop(k - 1); k -= 1
        ack_p = docx.text.paragraph.Paragraph(ack, contents._parent)
        ack_p.paragraph_format.page_break_before = True
        insert_ordered(ack.get_or_add_pPr(), el("w:outlineLvl", **{"w:val": 0}))       # listed in contents
        tbl_i = next(i for i, e in enumerate(decl_block) if e.tag == qn("w:tbl"))
        while all(is_empty(decl_block[tbl_i - j]) for j in (1, 2, 3)):              # keep two spacer lines
            decl_block.pop(tbl_i - 1); tbl_i -= 1
        k = decl_block.index(ack)
        decl_part, ack_part = decl_block[:k], decl_block[k:]
        # Declaration stays before CONTENTS and is not listed in it (as in the senior report). The template
        # styles its title as Heading 1, which the TOC would pick up: use the plain CONTENTS-style title.
        dh = heading_like("DECLARATION", listed=False)
        decl_part[0] = dh
        for e in decl_part:
            contents._p.addprevious(e)
        # Section 1 (status page, title, certificate, declaration) ends here: no page numbers
        contents._p.addprevious(section_break_para(body.find(qn("w:sectPr"))))
        contents.paragraph_format.page_break_before = False         # the section break starts the new page
        new = [field_para('TOC \\o "1-3" \\h \\z \\u', "Contents: update fields in Word to refresh."),
               *ack_part,
               heading_like("LIST OF FIGURES"), self.caption_list_table("Figure", chapters),
               heading_like("LIST OF TABLES"), self.caption_list_table("Table", chapters)]
        for e in new:
            anchor.addnext(e); anchor = e
        self.abstract_block = block                  # placed after the lists in build()
        body.remove(tbl)
        # instructions note: removed from the body (shown on the status page)
        for p in list(self.d.paragraphs):
            if p.text.strip().startswith("Note : INSTRUCTIONS") or p.text.strip() in TEMPLATE_NOTES or \
               p.text.strip().replace("\xa0", " ") in TEMPLATE_NOTES:
                p._p.getparent().remove(p._p)
        return anchor

    def symbols_list(self, after, heading_template):
        """LIST OF SYMBOLS (front matter, listed in the contents) from report/chapters/09_symbols.md:
        symbol | meaning | where it is defined (@eq / @sec references, resolved like body text)."""
        rows = []
        for ln in open(os.path.join(CHAPTERS, SYMBOLS_FILE), encoding="utf-8").read().splitlines():
            if ln.startswith("|") and not re.fullmatch(r"\|(\s*-+\s*\|)+", ln.strip()):
                rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
        h = copy.deepcopy(heading_template)
        hp = docx.text.paragraph.Paragraph(h, self.d._body)
        self.set_text(hp, "LIST OF SYMBOLS")
        hp.paragraph_format.page_break_before = True
        after.addnext(h)
        t = self.d.add_table(rows=len(rows), cols=3)
        table_setup(t, 9000, "A0A0A0")
        h.addnext(t._tbl)
        for ri, row in enumerate(rows):
            tr = t.rows[ri]
            if ri == 0:
                tr._tr.get_or_add_trPr().append(el("w:tblHeader"))
            for ci, (cell, w) in enumerate(zip(tr.cells, (2100, 5100, 1800))):
                cell.width = docx.shared.Twips(w)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.line_spacing = 1.0
                if ri == 0:
                    set_shading(cell._tc.get_or_add_tcPr(), "E7E6E6")
                    r = p.add_run(row[ci]); r.bold = True; r.font.size = Pt(11)
                else:
                    if ci == 0:     # a paragraph holding only an equation is shown centred as display math
                        p.add_run("​")
                    self.add_inline(p, row[ci], size=11)
                    for rr in p._p.iter(qn("w:r")):          # cross-reference field runs carry no size
                        rpr = rr.find(qn("w:rPr"))
                        if rpr is None:
                            rpr = el("w:rPr"); rr.insert(0, rpr)
                        if rpr.find(qn("w:sz")) is None:
                            rpr.append(el("w:sz", **{"w:val": 22}))
        return t._tbl

    def abbreviations(self, used_text):
        rows = [["Abbreviation", "Meaning"]] + [[k, v] for k, v in sorted(ABBREVIATIONS.items())
                                                 if re.search(rf"\b{k}\b", used_text)]
        return rows

    # -------------------------------------------------------------- status page
    def status_page(self, chapters, figs_used, todo_by_file):
        first = self.d.paragraphs[0]
        made = []
        def P(text="", bold=False, size=11, color=None, hl=None, align=None):
            p = first.insert_paragraph_before()
            p.paragraph_format.space_after = Pt(4); p.paragraph_format.line_spacing = 1.0
            if align:
                p.alignment = align
            if text:
                self.add_inline(p, text, bold=bold, size=size, color=color, highlight=hl)
            made.append(p); return p
        today = datetime.date.today().isoformat()
        P("WORKING COPY: REPORT STATUS", bold=True, size=16, color="C00000", align=WD_ALIGN_PARAGRAPH.CENTER)
        P(f"Master version generated {today} from report/chapters/*.md by report/scripts/build_master_docx.py. "
          "Delete this page before printing or submitting.", size=10, color="595959", align=WD_ALIGN_PARAGRAPH.CENTER)
        P("Pages in this file: [[PAGES]] in total; chapter body (Chapters 1-7): [[BODY]] pages. Target for the final body: 50-100 pages.",
          bold=True, size=11)
        P("Legend: Drafted = written, verified against the code, waiting for your review and the yellow [TODO] items. "
          "Pending = not written yet; the yellow box in that section says what it will contain and what it needs. "
          "Yellow highlight = information needed from you; turquoise = reference still to be verified.", size=10)
        rows = [["Part", "Status", "Notes / what is needed"]]
        rows.append(["Front matter", "Drafted",
                     "Title page, certificate, declaration, acknowledgement (from project_details.md); contents, "
                     f"abstract ({self.abstract_words} words, limit 250), lists of tables / figures / abbreviations / symbols. "
                     "Order (as in the senior report): title, certificate, declaration (no page numbers); contents, "
                     "acknowledgement, lists of figures / tables / symbols / abbreviations, abstract (pages i, ii, ...); "
                     "Chapter 1 starts at page 1."])
        for ch in chapters:
            if ch["kind"] == "md":
                secs = [b for b in ch["blocks"] if b["t"] == "h" and b["level"] == 2]
                pend = [b for b in secs if any(x["t"] == "pending" for x in ch["sec_blocks"][b["num"]])]
                state = DRAFTED if not pend else "Drafted (part pending)"
                n_todo = sum(todo_by_file.get(f, 0) for f in ch["files"])
                note = f"{len(secs) - len(pend)} of {len(secs)} sections drafted"
                if pend:
                    note += "; pending: " + ", ".join(f"{b['num']} {b['text']}" for b in pend)
                note += f"; {n_todo} [TODO] items"
                rows.append([f"Chapter {ch['n']} {ch['title']}", state, note])
                for b in secs:
                    st = PENDING if b in pend else DRAFTED
                    rows.append([f"   {b['num']} {b['text']}", st, ""])
            elif ch["kind"] == "refs":
                rows.append([f"Chapter {ch['n']} {ch['title']}", DRAFTED,
                             f"generated: {len(self.cite_order)} references in order of first citation, all verified "
                             "(notes/papers_index.md)"])
        rows.append(["List of Publications", "Drafted (part pending)", "team manuscript listed; its publication status is needed from you"])
        rows.append(["Plagiarism report (first page)", PENDING, "added after the plagiarism check"])
        self._status_table(first, rows)
        P()
        P("Figures and results", bold=True, size=11)
        all_figs = sorted(os.path.basename(f) for f in glob.glob(os.path.join(FIGS, "*.png"))
                          + glob.glob(os.path.join(FIGS, "screenshots", "*.png")))
        unused = [f for f in all_figs if f not in figs_used]
        P(f"{len(figs_used)} figures placed (all generated figures and the four real screenshots)"
          + (f"; not placed: {', '.join(unused)}." if unused else "; none left unplaced."), size=10)
        P("Results used: synthetic benchmarks (notes/results/benchmarks_2026-10-02.md), FAR audit "
          "(far_audit_2026-10-02.md), self-tests 18/18 (test_wavelock_2026-10-02.txt), enrolment of profile res. "
          "Still missing: any real multi-user attempt data (planned for semester 2).", size=10)
        P(f"Open items in the text: {len(self.todo)} yellow [TODO] markers (details in notes/todo_for_me.md), "
          "consent for the person in the face-alert screenshot, plagiarism report, publication status.", size=10)
        P()
        P("College template instructions (moved here from the template)", bold=True, size=11)
        for t in TEMPLATE_NOTES:
            P("\u2022 " + t, size=10)
        brk = P(); brk.add_run().add_break(WD_BREAK.PAGE)

    def section_headers(self):
        """Three sections: 1 = status page, title, certificate, declaration (no page number);
        2 = contents ... abstract (i, ii, ...); 3 = Chapter 1 to the end (1, 2, ...). All use the
        template's top-right PAGE header except section 1, which gets an empty header."""
        secs = self.d.sections
        assert len(secs) == 3, f"expected 3 sections, found {len(secs)}"
        page_numbering(secs[2]._sectPr, "decimal")
        src = secs[2].header._element
        for s, numbered in ((secs[0], False), (secs[1], True)):
            s.header.is_linked_to_previous = False
            hdr = s.header._element
            for c in list(hdr):
                hdr.remove(c)
            if numbered:
                for c in src:
                    hdr.append(copy.deepcopy(c))
            else:
                hdr.append(el("w:p"))

    def _status_table(self, before_p, rows):
        t = self.d.add_table(rows=len(rows), cols=3)
        before_p._p.addprevious(t._tbl)
        table_setup(t, 9000, "A0A0A0")
        fills = {DRAFTED: "D9F2D9", PENDING: "FDE2E1", "Drafted (part pending)": "FFF0C2"}
        for ri, row in enumerate(rows):
            for ci, (cell, w) in enumerate(zip(t.rows[ri].cells, (4200, 1500, 3300))):
                cell.width = docx.shared.Twips(w)
                p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
                r = p.add_run(row[ci]); r.font.size = Pt(9); r.bold = (ri == 0) or (ci == 0 and not row[0].startswith("   "))
                if ri == 0:
                    set_shading(cell._tc.get_or_add_tcPr(), "D0D0D0")
                elif ci == 1 and row[1] in fills:
                    set_shading(cell._tc.get_or_add_tcPr(), fills[row[1]])

    # -------------------------------------------------------------- chapters
    def load_chapters(self):
        chapters = []
        for ch in PLAN:
            ch = dict(ch)
            if ch["kind"] == "md":
                blocks = []
                for f in ch["files"]:
                    blocks += parse_md(open(os.path.join(CHAPTERS, f), encoding="utf-8").read())
                h1 = blocks[0]
                assert h1["t"] == "h" and h1["level"] == 1, f"chapter {ch['n']} must start with '# Title'"
                ch["label"] = h1["label"].split(":", 1)[1]; ch["title"] = h1["text"]
                ch["blocks"] = blocks[1:]
            else:                                   # "refs": rendered after all chapters have been cited
                ch["blocks"] = []
            chapters.append(ch)
        return chapters

    def build(self):
        self.prepare_styles()
        self.fill_front_matter()
        chapters = self.load_chapters()
        self.number(chapters)
        for ch in chapters:                                     # section -> blocks map for status
            cur, m = None, {}
            for b in ch["blocks"]:
                if b["t"] == "h" and b["level"] == 2:
                    cur = b["num"]; m[cur] = []
                elif cur:
                    m[cur].append(b)
            ch["sec_blocks"] = m
        lists_end = self.replace_contents(chapters)            # ... LIST OF TABLES table
        sym_tbl = self.symbols_list(after=lists_end, heading_template=self.heading_like("LIST OF SYMBOLS"))
        all_md = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(CHAPTERS, "*.md")))
        abbr_rows = self.abbreviations(all_md)
        abbr_h = self.heading_like("LIST OF ABBREVIATIONS")
        sym_tbl.addnext(abbr_h)
        t = self.d.add_table(rows=len(abbr_rows), cols=2)
        table_setup(t, 9000, "A0A0A0")
        abbr_h.addnext(t._tbl)
        for ri, row in enumerate(abbr_rows):
            if ri == 0:
                t.rows[0]._tr.get_or_add_trPr().append(el("w:tblHeader"))
            for ci, cell in enumerate(t.rows[ri].cells):
                cell.width = docx.shared.Twips(2000 if ci == 0 else 7000)
                r = cell.paragraphs[0].add_run(row[ci]); r.bold = ri == 0; r.font.size = Pt(11)
                cell.paragraphs[0].paragraph_format.space_after = Pt(2)
        anchor = t._tbl
        for e in self.abstract_block:                           # Abstract: last page before Chapter 1
            anchor.addnext(e); anchor = e
        # chapters
        for ch in chapters:
            if ch["n"] == 1:
                # Section 2 (contents ... abstract) ends here: pages i, ii, ...; Chapter 1 restarts at 1
                self.d.element.body.find(qn("w:sectPr")).addprevious(
                    section_break_para(self.d.element.body.find(qn("w:sectPr")), "lowerRoman"))
            h = self.heading(dict(level=1, text=ch["title"], label=f"sec:{ch['label']}"))
            if ch["n"] == 1:
                h.paragraph_format.page_break_before = False    # the section break starts the new page
                add_bookmark(h._p, "body_start")
            if ch["kind"] == "refs":
                self.reference_list()
            else:
                self.render(ch["blocks"])
        end = self.d.add_paragraph(); add_bookmark(end._p, "body_end")
        p = self.d.add_paragraph(style="cfr_ReferHead"); page_break_before(p); p.add_run("LIST OF PUBLICATIONS")
        self.render(parse_md(open(os.path.join(CHAPTERS, PUBLICATIONS_FILE), encoding="utf-8").read()))
        p = self.d.add_paragraph(style="cfr_ReferHead"); page_break_before(p); p.add_run("PLAGIARISM REPORT")
        self.pending_box("PENDING: first page of the plagiarism report including AI (must be below 20%), added after the check.")
        figs_used = {os.path.basename(b["path"]) for ch in chapters for b in ch["blocks"] if b["t"] == "fig"}
        todo_by_file = {os.path.basename(f): open(f, encoding="utf-8").read().count("[TODO")
                        for f in glob.glob(os.path.join(CHAPTERS, "*.md"))}
        self.status_page(chapters, figs_used, todo_by_file)
        self.section_headers()
        self.d.core_properties.title = FULL_TITLE
        self.d.save(OUT)
        return chapters


# ================================================================== Word post-processing (fields, page count, PDF)
def contents_style(doc):
    """Team's contents format: chapter entries as '1 Introduction' (no word 'Chapter'), bold; every other
    entry (front matter, sections) regular. Word builds the entries from the heading numbering
    ('Chapter %1'), so this runs after the last TOC update. Updating the contents by hand in Word
    brings 'Chapter' back; rebuild instead."""
    # Two passes by index: editing text while iterating Range.Paragraphs left entries out of step.
    for toc in doc.TablesOfContents:
        f = toc.Range.Find
        f.ClearFormatting(); f.Replacement.ClearFormatting()
        # FindText, MatchCase, WholeWord, Wildcards, SoundsLike, AllForms, Forward, Wrap(0=stop), Format,
        # ReplaceWith, Replace(2=all)
        f.Execute("Chapter ([0-9]@)", True, False, True, False, False, True, 0, False, "\\1", 2)
    for toc in doc.TablesOfContents:
        paras = toc.Range.Paragraphs
        for k in range(1, paras.Count + 1):
            p = paras(k)
            if str(p.Style.NameLocal).lower() == "toc 1":
                p.Range.Font.Bold = -1 if re.match(r"\d+ ", p.Range.Text) else 0


def word_finish(path, pdf):
    import win32com.client as w32
    word = w32.DispatchEx("Word.Application"); word.Visible = False; word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(path))
        def refresh():
            # Repaginate first: without it Word can compute TOC / PAGEREF page numbers from a stale layout
            # (seen as headings listed one or two pages late).
            doc.Repaginate()
            doc.Fields.Update()
            for toc in doc.TablesOfContents:
                toc.Update()
            for tof in doc.TablesOfFigures:
                tof.Update()
            doc.Repaginate()
        for _ in range(2):
            refresh()
        pages = doc.ComputeStatistics(2)
        b0 = doc.Bookmarks("body_start").Range.Information(3)
        b1 = doc.Bookmarks("body_end").Range.Information(3)
        for tok, val in (("[[PAGES]]", str(pages)), ("[[BODY]]", f"{b1 - b0 + 1} (printed pages 1-{b1 - b0 + 1}; file pages {b0}-{b1})")):
            f = doc.Content.Find
            f.ClearFormatting(); f.Replacement.ClearFormatting()
            # positional: FindText, MatchCase, MatchWholeWord, MatchWildcards, MatchSoundsLike,
            # MatchAllWordForms, Forward, Wrap(1=continue), Format, ReplaceWith, Replace(2=all)
            if not f.Execute(tok, False, False, False, False, False, True, 1, False, val, 2):
                print(f"  warning: status token {tok} not found")
        refresh()                                       # final pass after the status tokens were filled in
        contents_style(doc)
        doc.Save()
        doc.ExportAsFixedFormat(os.path.abspath(pdf), 17)
        doc.Close(False)
        return pages, b0, b1
    finally:
        word.Quit()


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


if __name__ == "__main__":
    force = "--force" in sys.argv
    if os.path.exists(OUT) and os.path.exists(STATE) and not force:
        if json.load(open(STATE)).get("sha256") != sha(OUT):
            sys.exit("STOP: WaveLock_Report_MASTER.docx was changed after the last build (edited in Word?). "
                     "Nothing was overwritten. Move those edits into report/chapters/*.md, or rerun with --force.")
    if os.path.exists(OUT):
        try:
            shutil.copy2(OUT, OUT.replace(".docx", "_previous.docx"))
        except PermissionError:                  # _previous.docx is open in Word: keep a dated backup instead
            bak = OUT.replace(".docx", datetime.datetime.now().strftime("_previous_%H%M%S.docx"))
            shutil.copy2(OUT, bak); print(f"  _previous.docx is open; backup written to {os.path.basename(bak)}")
    b = Builder()
    chapters = b.build()
    pages, b0, b1 = word_finish(OUT, PDF)
    json.dump({"sha256": sha(OUT), "built": datetime.datetime.now().isoformat(timespec="seconds"),
               "pages": pages, "body_pages": [b0, b1]}, open(STATE, "w"), indent=1)
    print(f"built {OUT}\n  pages {pages}; body (Ch 1-7) pages {b0}-{b1} = {b1 - b0 + 1}")
    print(f"  [TODO] markers rendered: {len(b.todo)}; [REF] markers: {len(b.refmarks)}; unresolved refs: {sorted(set(b.unresolved))}")
    print(f"  citations: {len(b.cite_order)} references cited; unknown keys: {sorted(set(b.bad_cites))}; "
          f"never cited: {sorted(set(b.bib) - set(b.cite_order))}; abstract words: {b.abstract_words}")
    print(f"  preview PDF: {PDF}")
