WaveLock - Project Report Workspace
Purpose

Write a 50+ page B.Tech project report (Word) for WaveLock: multimodal biometric authentication (face anchor YuNet+SFace; gesture gates: DTW, finger state, transition order, segment max; hand anthropometrics; kinematics; score fusion; template aging). Code: gesture_.py, cohort_library.py, enroll_face.py, evaluate_.py, utils/.

Read at the start of EVERY session
project_details.md - identity and format facts only (names, IDs, guide, panel). Never invent a missing identity field; list it in notes/todo_for_me.md.
docs/Report_format_.docx and notes/report_structure.md
notes/project_summary.md, notes/facts.md, notes/discrepancies.md, notes/papers_index.md, notes/report_plan.md, notes/progress.md, notes/todo_for_me.md
Rules (most important)
The CODE is the source of truth. Never describe behavior, constants or formulas from docs/*.md or memory. Open the .py file and confirm. Cite as file.py:function_name.
If code and docs disagree, code wins; log it in notes/discrepancies.md.
Never invent names, dates, numbers, references, results or experiments. Every number comes from the code, config.json, or notes/results/. If something is missing (real user/trial counts, hardware setup, screenshots, personal motivation, publication status, guide details), write [TODO: what is needed] in the text, append it to notes/todo_for_me.md, and continue. Do not stop the session for it.
Label every result honestly: SIMULATED (synthetic impostors / synthetic face embeddings) vs MEASURED (real people). Never present simulated results as real-world testing.
Always include limitations: synthetic benchmarks, thumb excluded from Gate 3, soft-consensus override in authenticate_with_details(), mask use untested, small number of real users.
Never edit any .py file unless my prompt explicitly authorizes that exact change.
Do not print or paste contents of templates/**/*.npy or face images. Scripts may load them locally for plots.
References: only real, verifiable sources. If you cannot verify one, mark it [UNVERIFIED] and do not put it in the reference list.
One chapter per session. Update notes/progress.md at the end.
Do not re-read the PDFs in "Research papers/" after the index is built; use notes/papers_index.md. Open a PDF only to verify a specific claim.
Format (from the college template)

Word, US Letter, Times New Roman 12 pt body, headings bold ~14-16 pt, margins: left 3.2 cm, right 2.3 cm, top 1.5 cm, bottom 2.0 cm. Page numbers top right. New chapter starts on a new page. Figure width max 16 cm. Every figure/table has a numbered caption and is referenced in the text. Headings follow notes/report_structure.md exactly. Chapters 1-7: Introduction, Literature Survey, Materials and Methods, Methodology, Results and Discussion, Conclusion and Future Directions, References.

Style

Formal academic English, third person, past tense for work done, British spelling. Define each term at first use. No marketing words ("zero-trust", "bulletproof", "enterprise-grade"). Prefer specific numbers and file/function names over adjectives. ~350-400 words per page; meet the page budget in notes/report_plan.md.

Output pipeline

Chapters: report/chapters/NN_name.md (Markdown, LaTeX-style math allowed). Figures: PNG, 300 dpi, report/figures/ (no Mermaid; use matplotlib/graphviz). Build: pandoc with docs/Report_format_.docx as --reference-doc, merged behind the filled-in front matter of the college template (keep logo, header page numbers, certificate layout). Convert to PDF with LibreOffice and report the REAL page count. Never hand-type page numbers or figure numbers.


Humanizing rules (apply whenever polishing prose)
Use the humanizer skill in file mode on report/chapters/*.md only.
Edit PROSE only. Never change: numbers (including percentages, decimals, counts), units, equations ($...$ and $$...$$), thresholds, file/function/ variable names, code blocks and inline code, citations like [12] or [3, 7], figure/table/section references, headings, captions' numbering, [TODO] markers, and the words SIMULATED / MEASURED.
Never add facts, examples, numbers, dates, names, sources or claims that are not already in the chapter. No new adjectives that strengthen a claim.
Never soften or delete limitation statements, uncertainty or scope caveats.
Keep terminology consistent across chapters (use notes/facts.md names).
Keep chapter length within +/-8% of the original word count.
Keep formal academic register, British spelling, third person, past tense for work done. No contractions, no slang, no rhetorical questions.
After each chapter: run tools/check_humanize.py and fix every mismatch.