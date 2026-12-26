"""Check that a humanised Markdown chapter kept every protected item of the original.

Usage:  python tools/check_humanize.py <before.md> <after.md>

Protected items are extracted from both files and compared as multisets (counts matter):
  numbers (incl. decimals and percentages), fenced code blocks, inline code, LaTeX math ($...$, $$...$$),
  citation markers ([12], [3, 7], [@key; @key2]), figure/table/section references ("Figure 4.2",
  "Table 5.1", "Section 3.2", "@fig:x" ...), Markdown headings, image links and {#...} labels,
  [TODO ...] markers, the words SIMULATED and MEASURED, and file / function names (x.py, name()).

Extraction runs in a fixed order and removes each item from the working text once it is captured,
so an item is counted in exactly one category (a number inside an equation is protected as part of
the equation, not again as a number).

Exit status: 0 = every protected item matches and the word count changed by at most 8%;
             1 = a protected item differs or the word count changed by more than 8%;
             2 = usage or file error.
"""
import re
import sys
from collections import Counter

WORD_LIMIT = 8.0   # maximum allowed change of the word count, in percent

# (category, pattern). Order matters: earlier categories are removed before later ones are searched.
PATTERNS = [
    ("code block",            re.compile(r"^(```|~~~)[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)),
    ("inline code",           re.compile(r"`[^`\n]+`")),
    ("display math",          re.compile(r"\$\$.+?\$\$", re.S)),
    ("inline math",           re.compile(r"(?<![\\$])\$(?!\s)[^$\n]+?(?<![\s\\])\$(?!\d)")),
    ("image link",            re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)")),     # the target path is protected
    ("label",                 re.compile(r"\{#[^}\s]+[^}]*\}")),                   # {#fig:x width=..}, {#tbl:x}, {#eq:x}
    ("TODO marker",           re.compile(r"\[TODO[^\]]*\]")),
    ("citation",              re.compile(r"\[@[^\]]+\]|\[\d+(?:\s*[,–—-]\s*\d+)*\]")),
    ("cross-reference",       re.compile(r"\b(?:Figures?|Fig\.|Tables?|Sections?|Equations?|Eq\.|Listings?|Chapters?|Appendix)"
                                         r"\s+\d+(?:\.\d+)*\b|@(?:fig|tbl|sec|eq|lst):[\w-]+")),
    ("file / function name",  re.compile(r"[\w./\\-]*\w\.py\b(?::\w+)?|\b[A-Za-z_][\w.]*\(\)")),
    ("SIMULATED / MEASURED",  re.compile(r"\b(?:SIMULATED|MEASURED)\b")),
    ("number",                re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?%?|(?<![\w.])\d+(?:\.\d+)?%?|(?<=[A-Za-z])\d+(?:\.\d+)?")),
]
HEADING = re.compile(r"^#{1,6}[ \t].*$", re.M)
FENCE = PATTERNS[0][1]
WORD = re.compile(r"[A-Za-z0-9À-ɏ]+(?:['’-][A-Za-z0-9À-ɏ]+)*")


def extract(text):
    """Return {category: Counter(items)} for one document."""
    found = {}
    # Headings are compared as whole lines (text, numbering and label together) before anything is removed.
    headings = [h.strip() for h in HEADING.findall(FENCE.sub("", text))]
    work = text
    for name, pat in PATTERNS:
        items = []
        def take(m):
            item = m.group(1) if name == "image link" else m.group(0)
            items.append(" ".join(item.split()))          # whitespace-insensitive comparison
            return " "
        work = pat.sub(take, work)
        found[name] = Counter(items)
    found["heading"] = Counter(headings)
    return found


def word_count(text):
    return len(WORD.findall(FENCE.sub(" ", text)))


def main(argv):
    if len(argv) != 3:
        print(__doc__.strip().splitlines()[2])
        return 2
    try:
        before, after = (open(p, encoding="utf-8").read() for p in argv[1:3])
    except OSError as e:
        print(f"error: {e}")
        return 2

    a, b = extract(before), extract(after)
    failed = False
    print(f"before: {argv[1]}\nafter:  {argv[2]}\n")
    for name in [n for n, _ in PATTERNS] + ["heading"]:
        missing, added = a[name] - b[name], b[name] - a[name]
        total = sum(a[name].values())
        if not missing and not added:
            print(f"[ok]   {name}: {total} item(s) match")
            continue
        failed = True
        print(f"[DIFF] {name}: {total} before, {sum(b[name].values())} after")
        for item, n in sorted(missing.items()):
            print(f"         only in before: {item!r}" + (f" (x{n})" if n > 1 else ""))
        for item, n in sorted(added.items()):
            print(f"         only in after:  {item!r}" + (f" (x{n})" if n > 1 else ""))

    wb, wa = word_count(before), word_count(after)
    change = (wa - wb) / wb * 100 if wb else (0.0 if wa == 0 else 100.0)
    over = abs(change) > WORD_LIMIT
    print(f"\nwords: before {wb}, after {wa}, change {change:+.1f}% "
          f"({'OVER' if over else 'within'} the {WORD_LIMIT:.0f}% limit)")
    failed |= over
    print("RESULT:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
