# WaveLock journal paper: what a journal paper is, and the plan for ours

## Update 2026-10-19 (evening): journal-template format

The manuscript `wavelock_journal.tex` now follows the templates in `journal formats/`:
- `Journal-template-free-format2.docx` (main model): A4, single column, Times, 2.54 cm margins,
  line numbers, title + authors with lettered affiliations + correspondence, one-paragraph
  Abstract, 5-7 lowercase keywords, numbered IMRaD sections (1 Introduction, 2 Literature Review,
  3 Materials and Methods, 4 Results, 5 Discussion, 6 Conclusions), "Figure n:" captions below
  figures and "Table n:" captions above tables, algorithm boxes with Input / Output / Step rows,
  then the unnumbered sections Conflict of Interest, Author Contributions, Funding,
  Acknowledgments, Ethical Statements, Data and Code Availability, Declaration of Generative AI
  Usage, References, and the appendices.
- `How-to-Write-Guide-v10-2014.pdf` (Bates College): abstract in one paragraph, past tense,
  purpose-methods-results-conclusion; Introduction from general to specific; Results objective
  (interpretation moved to the Discussion); no data shown twice; no "significant" without a test.
- `435376514-Manu-Script-Temp.docx` (Research Publish Journal) asks for 5-8 pages; it was used
  only for conventions that do not conflict with the free-format template: the conclusion keeps
  to its 150-350 words. Its rule of placing appendices before the acknowledgments was not
  followed, because the free-format template puts appendices after the references.

Result: 27 pages, 9 tables, 6 figures, 3 algorithms, 38 references, no [TODO] markers left.
Team decisions (2026-10-20): corresponding author M. Sai Mani; no conflict of interest (confirmed);
no consent/ethics statement (only hand landmarks were stored, no images of people); the sections
Author Contributions, Funding, Acknowledgments and Ethical Statements removed; recordings can never
be shared (they belong to the users registered on their own computers); the version described
will be published on GitHub; the generative-AI declaration is confirmed as written.
Author order (2026-10-29, also in the conference paper `../wavelock_paper.tex`): M. Sai Mani (corresponding),
D. Srikar Rao, Rajavarapu Gautama, Kandukoori Vedhamsh, V Lakshmi Chetana (added,
s_lakshmichetana@av.amrita.edu), Kamepalli S. L. Prasanna (moved from first to last).
Word version (2026-10-20): `wavelock_journal.docx`, 26 pages, generated from the LaTeX by
`make_word.py` on `Journal-template-free-format2.docx`; equations are editable Word equations;
cross-references and citation numbers are plain text (regenerate after editing the .tex).

Team decision (2026-10-19): the article is written as a new implementation. It does not cite or
mention the conference paper, and it has no line numbers. (If the conference paper is published,
check the target journal's rules on prior publication before submitting.)
The previous IEEE two-column version is kept in `ieee_twocolumn/` (for an IEEE journal such as
IEEE Access).


Written 2026-10-19. Source files: `wavelock_journal.tex`, `references.bib`, `figures/`.
Build: see "Building" at the end.

## 1. What a journal paper is (and how it differs from the conference paper)

A journal article is a complete, self-contained record of a piece of research. A reader
should be able to understand the problem, repeat the method and judge every claim from the
article alone. Compared with the 6-page conference paper:

| | Conference paper (ours: 6 pages) | Journal paper (target: 14-18 pages) |
|---|---|---|
| Purpose | Announce an idea and first results | Complete, archival account |
| Length | Strict page limit | No hard limit (IEEE Access: "under 20 pages recommended") |
| Related work | Short | Organised survey with a comparison table |
| Method | Main equations | Every step needed to reproduce it, with all constants |
| Threat model | One paragraph | Explicit attacker classes, assumptions, what is out of scope |
| Evaluation | Main result | Protocols, baselines, ablations, statistics, failure analysis |
| Discussion | Short | Limitations and threats to validity in their own subsection |
| Review | One round, accept/reject | Several rounds of major/minor revision |

Typical structure (IEEE journals; most other publishers use the same order):

1. Title, authors, affiliations, corresponding author
2. Abstract (one paragraph, about 150-250 words) and Index Terms (3-10 keywords)
3. Introduction: problem, gap in existing work, research questions, list of contributions,
   statement that this extends a conference paper (if so), organisation of the paper
4. Related work
5. Threat model / problem definition
6. Proposed method (system overview figure first, then each component)
7. Implementation
8. Experimental methodology (data, protocols, metrics, baselines)
9. Results
10. Discussion, limitations, threats to validity
11. Conclusion and future work
12. Acknowledgment; declarations (ethics/consent, data availability) as the journal requires
13. References
14. Author biographies (required by IEEE Access, below the references)

### Rules that matter for our paper

- **IEEE Access submission checklist** (official PDF, Sept 2025): IEEE Access LaTeX or Word
  template, double column; LaTeX source and PDF must match; 3-10 keywords; short biographies
  of ALL authors after the references; every abbreviation defined at first use even if the
  abstract defined it; no page limit but under 20 pages recommended; no duplicate submission;
  the submitting author needs a public ORCID.
- **Extended version of a conference paper.** Our conference paper ("WaveLock: Multilayer
  Gesture Authentication Using Hand Anthropometrics and Neuromotor Kinematics") was submitted
  and has been through review. IEEE leaves "substantial new material" to the editor (about
  30 % new content is the figure most often quoted). The journal version must cite the
  conference paper, say in the introduction what is new, and the cover letter must list the
  differences. It must not be submitted while the same content is under review elsewhere
  without that disclosure. Section 3 below lists the new material.

## 2. Target venue

Default: **IEEE Access** (broad scope, accepts system papers with honest evaluations,
two-column IEEE format). The paper is written with the standard `IEEEtran` class in journal
mode, which has the same two-column layout; before submission the content is moved into the
official IEEE Access template (download from the IEEE Author Center; it adds the IEEE Access
header, the "Digital Object Identifier" line and the photo-biography layout). Other fitting
journals (same content, different template): Elsevier *Computers & Security*, Springer
*Multimedia Tools and Applications*, IET *Biometrics*.

## 3. What the journal version adds to the conference paper (new material)

From semester 2 (all in the code on branch `semester2-features`):

1. **Liveness challenge** (random finger count, all five fingers counted; head-turn cue from
   YuNet landmarks; the most frontal challenge face bound to the enrolled face; user-started
   recording within 20 s), with the thumb rule derived from the real recordings.
2. **Temporal alignment failure mode and fix**: live sign-ins failed because the gesture
   started at another moment of the window; diagnosis on live scores, a shift experiment on the
   real recordings, and the temporal trim (motion-span) that fixes it.
3. **Per-profile check level** (standard / relaxed kinematics) as an explicit
   security/usability trade-off.
4. **Template-aging drift anchor and audit log**; owner-verified profile changes; encryption at
   rest (DPAPI); spaced, identity-checked face enrolment.
5. **Corrected evaluation**: per-attack reporting with intervals, held-out genuine probes,
   the pause-erasure bug of the conference benchmark fixed, DTW-KNN baseline, full ablation on
   real recordings, 13 matcher variants tested (negative results), mirror / handedness test,
   operating-point (DTW floor) trade-off, latency.
6. **Implementation**: desktop and browser front ends, local-only server hardening, a test
   suite with simulated camera and simulated user (35 + 15 tests + browser run).

## 4. Evidence we have, and how it is labelled

| Evidence | Label | Where |
|---|---|---|
| Leave-one-out on 25 real enrolment recordings of 5 people; 100 cross-user trials | MEASURED (single session, face off) | `notes/results/journal/real_*.json` |
| Timing-shift test (real recordings, shifted in software) | MEASURED data, SIMULATED shift | `timing_shift.json` |
| Mirror test, thumb distribution | MEASURED data | `mirror_attack.json`, `thumb_reach.json` |
| Attack benchmarks (replay, photo, look-alike, jerky) | SIMULATED | `bench_*_<user>.txt` |
| Live sign-ins of one participant before/after the trim | MEASURED, one person, few attempts | attempt log + developer-mode scores |
| Liveness against real photos / videos / deepfakes | NOT TESTED | stated as a limitation |
| Login error rates across days / many users | NOT AVAILABLE | stated as a limitation |

Reviewers will see the small sample (5 people, one session) and the simulated attacks. The
paper therefore claims a system design, a set of measured properties and a documented
failure mode, not real-world error rates.

## 5. Section plan (target lengths in the two-column format)

| Section | Content | Pages |
|---|---|---|
| Abstract, Index Terms | | 0.3 |
| I Introduction | gaps, RQ1-RQ4, contributions, relation to the conference paper | 1.2 |
| II Related Work | in-air gesture auth (table), hand geometry, skeleton recognition, face PAD and liveness, template update, template protection, evaluation standards | 1.8 |
| III Threat Model | attacker classes A0-A5, assumptions, out of scope | 0.7 |
| IV System Overview | architecture figure, sign-in sequence | 1.0 |
| V Method | acquisition + temporal trim, gesture layers, order, hand biometrics + check level, face (spaced enrolment), liveness, decision, enrolment/calibration, guarded aging, profile protection | 4.5 |
| VI Implementation | front ends, server hardening, data stored, test infrastructure | 0.8 |
| VII Experimental Methodology | data, protocols, metrics, baselines, simulated attacks | 1.2 |
| VIII Results | real recordings + ablation, timing shift, simulated attacks, operating point, liveness properties, negative results, latency, deployment case | 3.5 |
| IX Discussion | findings per RQ, limitations, threats to validity, ethics/privacy | 1.3 |
| X Conclusion | | 0.4 |
| References, biographies | about 45 references | 1.6 |

## 6. Items only the team can supply (all resolved 2026-10-20, see the top of this file)

- Author list and order for the journal (the .tex copies the conference paper's five
  authors), corresponding author, ORCID iDs.
- Author biographies (and photos for the IEEE Access template).
- Citation of the conference paper (venue, year) or its status.
- Ethics statement: informed consent of the participants whose recordings were used
  (who gave consent, when, whether an ethics committee was involved).
- Funding statement (or "no funding").
- Data availability (can the landmark recordings be shared? they are biometric data).
- Decision on the target journal.

## Building

From `docs/journal/`:
```
python figures/make_journal_figures.py
pdflatex wavelock_journal
bibtex wavelock_journal
pdflatex wavelock_journal
pdflatex wavelock_journal
python make_word.py      # Word version; needs the .aux and .bbl from the steps above
```
(MiKTeX: `C:\Users\asus\AppData\Local\Programs\MiKTeX\miktex\bin\x64\`.)
