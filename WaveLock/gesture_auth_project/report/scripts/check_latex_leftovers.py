"""Find LaTeX that leaked into the rendered PDF (backslash commands, [6pt]-style spacers, stray $)."""
import io, re, sys
import pymupdf as fitz
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
d = fitz.open(sys.argv[1])
pat = re.compile(r"\\[A-Za-z]+|\\\\|\[\d+(?:pt|em)\]|\$[^$\s]")
hits = 0
for i, pg in enumerate(d):
    for line in pg.get_text().split("\n"):
        if pat.search(line):
            hits += 1
            print(i + 1, repr(line.strip()[:90]))
print("latex leftovers:", hits)
