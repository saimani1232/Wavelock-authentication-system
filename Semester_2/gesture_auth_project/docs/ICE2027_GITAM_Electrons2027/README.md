# ICE2027 (GITAM's ELECTRONS 2027) submission

The WaveLock conference paper (`../wavelock_paper.tex`, left unchanged) re-set in the
conference's own Word template. Built 2026-11-28.

| File | What it is |
|---|---|
| `WaveLock_ICE2027.docx` | The submission paper (Word, on the ICE2027 template) |
| `WaveLock_ICE2027.pdf` | The same, exported by Word: 6 pages, A4 |
| `template/conference-template-a4_ICE2027.docx` | The template as received from the conference |
| `template/template_transitional.docx` | The same template re-saved by Word (Strict -> Transitional XML) so the build script can read it; content and styles unchanged |
| `figures/` | Copies of the paper's two figures |
| `make_ice2027.py` | Build script (reads `../wavelock_paper.tex`, writes the .docx) |
| `wavelock_paper.aux` | Section / figure / table / equation numbers from a LaTeX run of the original paper |

## Why a new version was needed

The existing paper (`../wavelock_paper.tex` and its PDF) does not match the ICE2027 template:

- it is US Letter (612 x 792 pt); the template is A4 ("tailored for output on the A4 paper size");
- it has no GITAM ELECTRONS 2027 logo, which the template carries in the first-page header;
- it is LaTeX (IEEEtran); the conference supplies a Word template;
- its references are numbered in bibliography order ([15] is cited first), while the template asks
  for citations "numbered consecutively".

## What changed (format only)

- A4 page, margins, two columns, fonts and every paragraph style taken from the template: paper title,
  Author, Abstract, Keywords, Heading 1/2 (numbered I., A. by the template), Body Text, bullet list,
  equation, figure caption ("Fig. n."), table head ("TABLE n"), references.
- Author block in the template's layout: six authors, three per row, each with the template's lines
  (name; department; organization; city, country; e-mail). The affiliation words are the same,
  joined onto fewer lines.
- "Index Terms" is labelled "Keywords", as in the template.
- References renumbered in order of first citation; the entries themselves are unchanged.
- Equations are Word equations (editable), numbered (1)-(10) as in the original.

The text, numbers, tables, figures and references are the same as the original paper: a word-by-word
comparison of the two PDFs found only hyphenation/line-break differences and the Keywords label.

## Check before submitting

1. **Earlier submission.** The original paper was already submitted to another conference
   (`notes/todo_for_me.md`). Most conferences, IEEE-sponsored ones included, forbid submitting
   the same paper to two venues at once. Confirm its status (withdrawn / rejected) first.
2. **The paper describes the 2026-10-16 version of WaveLock.** The current code has things the paper says
   are missing or does not mention: the liveness challenge (the abstract says "liveness detection is not
   implemented"), temporal trim, Standard/Relaxed check level, owner-verified profile changes, encryption
   at rest, the aging drift anchor. Also, "A denied attempt reports every failed condition" is now true
   only in developer mode. The text was kept as it is, as requested.
3. Read the call for papers for the page limit, whether review is blind (the template includes author
   names), and whether they want .docx, PDF or both (IEEE PDF eXpress?).
4. The template asks for equations in Times New Roman or Symbol; these are Word equations (Cambria Math),
   which Word's equation editor uses. Change only if the organizers insist.

## Rebuild

```
python make_ice2027.py wavelock_paper.aux
```
then open the .docx in Word and save as PDF (or run Word's export) to refresh `WaveLock_ICE2027.pdf`.
