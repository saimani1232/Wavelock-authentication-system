# Report plan: WaveLock B.Tech project report

Built 2026-10-02 from notes/report_structure.md, notes/format_facts.md, notes/codebase_map.md, notes/facts.md, notes/discrepancies.md and project_details.md; reviewed and corrected the same day (log in §6). No chapter text written yet.

**Framing (agreed 2026-10-02):** this is the **semester-1 report** of a two-semester project. Semester 1 = design and implementation of the multimodal system plus a *preliminary simulated evaluation*. Semester 2 = a rigorous real-user evaluation and liveness (presentation-attack) detection, with its own report. Chapter 5 therefore reports no system FAR/FRR/EER; Section 6.2 is the semester-2 plan. Basis: notes/results/far_audit_2026-10-02.md.

---

## 0. Ground rules

**Chapter numbering.** The template's contents table is mis-numbered (Methodology sections printed 3.2-3.6; Results "4"; Conclusion "5"; References "6"). Renumbering sequentially gives exactly the seven chapters in CLAUDE.md: 1 Introduction, 2 Literature Survey, 3 Materials and Methods, 4 Methodology, 5 Results and Discussion, 6 Conclusion and Future Directions, 7 References. The template's five Methodology items become 4.1-4.5. Section titles are kept word for word except the typo "Ttabular" → "Tabular". Proposed; awaiting guide confirmation (notes/todo_for_me.md).

**Page arithmetic.** US Letter; margins 3.2/2.3/1.5/2.0 cm; Times New Roman 12 pt; 1.5 line spacing (project_details.md) → 350-400 words per full text page (CLAUDE.md); 375 used below. Non-text allowances: ordinary figure 0.4 page; multi-panel figure 0.5; full-page flowchart 1.0; table 0.3-0.6 (stated per table); code listing 0.2; display equation 0.07. For every section: pages ≈ words/375 + non-text allowance.

**Labels.** Every result is tagged MEASURED (real person) or SIMULATED (synthetic). Figures drawn from `templates/res` say "enrolled profile res" in the caption and are MEASURED only once you confirm `res` is a real registration (todo_for_me.md). Every number cites `file.py:function` or a file in notes/results/.

**Figures and numbering.** PNG, 300 dpi, max width 16 cm, in report/figures/, made by new plotting scripts in report/scripts/ (matplotlib or graphviz; no Mermaid). Scripts may import project modules and load templates/res/*.npy locally; they never print or copy the arrays; no existing .py file is edited. File names are descriptive and carry **no numbers**; figure, table, listing and equation numbers (chapter-prefixed, e.g. "Figure 4.3") are generated at build time. Pandoc does not number equations or chapter-prefix captions by itself, so the build needs the **pandoc-crossref** filter (added to the install list in todo_for_me.md) or an equivalent post-processing step.

---

## 1. Page budget summary

| Part | Pages |
|---|---|
| Ch 1 Introduction | 6 |
| Ch 2 Literature Survey | 11.5 |
| Ch 3 Materials and Methods | 9 |
| Ch 4 Methodology | 18.5 |
| Ch 5 Results and Discussion | 11.5 |
| Ch 6 Conclusion and Future Directions | 3.5 |
| **Body, Chapters 1-6** | **60** |
| Ch 7 References (~25-30 IEEE entries) | 2.5 |
| **Body including references** | **62.5** |
| Front matter (title, certificate, abstract, declaration, acknowledgement, contents, list of tables/figures/abbreviations) | ~11, not counted |
| End matter (List of Publications, plagiarism first page) | ~2, not counted |

Chapters 1-6 alone carry a 10-page margin over 50; the worst-case shortfall (§5) is 4 pages. Each chapter starts on a new page; partly empty last pages are not counted.

---

## 2. Chapter-by-chapter plan

"Need from you" items appear in the text as `[TODO: …]` until supplied and are listed in notes/todo_for_me.md.

### Front matter (no page budget)
**Order (decided 2026-10-02, session 5, at the team's request):** Title page, Certificate, Declaration, Acknowledgement, **Contents**, then Abstract, List of Tables, List of Figures, List of Abbreviations, Chapters 1-7, List of Publications, Plagiarism report. This places the Abstract after the Contents, which overrides the template order in project_details.md. Declaration and Acknowledgement were kept before the Contents (they are listed in it as entries).

**Measured length (session 5):** body Ch 1-7 is 76 pages against the ~60 planned here; the whole file is 97 pages including the 2-page status page (about 95 after deleting it), close to the 100-page limit.
| Item | Source | Facts from project_details.md |
|---|---|---|
| Title page | template (logo kept) | title "WaveLock"; subtitle "A Gesture based authentication system"; 4 students with register numbers in cover order; guide Dr. K. S. L. Prasanna; Bachelor of Technology; "Computer Science and Engineering-Artificial Intelligence" (the "Computer Science and Engineering /" alternative deleted); October 2026 |
| Certificate | template | title; 4 names + roll numbers; branch; guide name + designation (Assistant Professor); 4 panel members + designations; chairperson as printed in template |
| Abstract (≤ 250 words, 12 pt) | written last, from Ch 4-6; describes the evaluation as preliminary and SIMULATED, quotes no FAR/FRR/EER, names liveness detection and real-user evaluation as semester-2 work | none |
| Declaration | template | title; guide name, designation, department (CSE); branch; 4 names |
| Acknowledgement | template | guide name, designation, "her"; panel names + designations; 4 names |
| Contents / List of Tables / List of Figures | Word fields at build | none |
| List of Abbreviations | collected while writing (expected: DTW, MAD, FAR, FRR, HTER, MCP, PIP, DIP, CMC, ONNX, CLI, UI, PIN) | none |

Need from you: chairperson title (Dr. or Prof.); "narayan" capitalisation; batch wording (e.g. 2023-2027).

### Chapter 1: Introduction (6 pages)
| Section | Pages | Words | Sources | Figures / tables / equations |
|---|---|---|---|---|
| 1.1 Introduction (Background) | 2.5 | ~800 | papers_index.md (observation attacks, gesture authentication, hand tracking); project_summary.md §1-2 | **Fig** `fig_wavelock_concept.png`: face, gesture and hand/movement checks feeding one decision (graphviz) |
| 1.2 Problem Statement | 1 | ~375 | project_summary.md §2-3; papers_index.md | none |
| 1.3 Objectives | 1 | ~375 | codebase_map.md; facts.md | numbered objectives, each tied to a component |
| 1.4 Contributions | 1.5 | ~400 | codebase_map.md; facts.md (wrist-path gate, MAD calibration, soft consensus, aging guards, atomic storage, synthetic benchmark harness, self-tests) | **Table** contribution → file:function (0.4) |

Facts from project_details.md: title, subtitle. Need from you (optional): personal motivation in 2-3 sentences.

### Chapter 2: Literature Survey (11.5 pages)
| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 2.1 Comprehensive Survey | 7 | ~2,450 | notes/papers_index.md, grouped by theme once the papers are read. Expected groups from file titles only (to be confirmed when indexed): observation attacks (shoulder-surfing, smudge); in-air / Leap Motion / gesture authentication (AirAuth, Leap Password, two in-air signature papers, DTW-KNN gesture authentication, 3-D finger motions + cerebral responses); skeleton-based gesture recognition (DHGD, two "Deep Learning … Skeletal Data" files, likely duplicates; static/dynamic DTW); hand geometry; arm-movement coordination; classifier combination; MediaPipe | **Fig** `fig_survey_taxonomy.png`: taxonomy of surveyed approaches (graphviz, 0.4) |
| 2.2 Summary and Findings of 2.1 in Tabular Format | 2.5 | ~150 | papers_index.md | **Table** survey summary: ref, year, sensor, method, data/users, reported metric, limitation (~2.1 pages for ~15 rows) |
| 2.3 Challenges | 1 | ~375 | papers_index.md; project_summary.md §3 | none |
| 2.4 Motivation of the Project Work | 1 | ~375 | 2.3; project_summary.md §2 | none |

Facts from project_details.md: none. **Blocked until notes/papers_index.md exists.** Table metrics are copied only from the papers; unverifiable items are marked [UNVERIFIED] and kept out of the reference list.

**Flag (2.1):** 7 pages needs ~160 words per unique paper (~15 papers). Likely reachable if each index entry records method, data, results and limitations; risk up to −1.5 pages if some papers are short or off-topic. Remedy: 3-5 further real sources you download (candidates, to be checked against the existing PDFs first: OpenCV YuNet and SFace papers, a DTW reference, the Savitzky-Golay paper, an ISO/IEC 30107 presentation-attack-detection reference). I will not cite anything I have not read.

### Chapter 3: Materials and Methods (9 pages)
| Section | Pages | Words | Sources | Figures / tables / equations |
|---|---|---|---|---|
| 3.1 Datasets Description | 3.5 | ~500 | codebase_map.md §5; facts.md A10-A11; templates/res (structure + config.json statistics only); `cohort_library.py`; `evaluate_biometric_security.py` and `evaluate_multimodal_security.py` generators; `test_wavelock.py:synth_raw` | **Fig** `fig_landmark_map.png`: 21 hand landmarks with indices, drawn from `cohort_library._build_hand_frame` and captioned as schematic (0.4). **Fig** `fig_cohort_gestures.png`: the six synthetic cohort gestures (0.5). **Table** files in templates/&lt;user&gt;/: shape, dtype, purpose (0.4). **Table** synthetic evaluation cohorts: generator, perturbation, seed, count (0.6). **Table** enrolled data summary: users, samples, raw frame counts (0.3) |
| 3.2 Methods of Data Processing and Pre-processing | 3.5 | ~800 | `utils/normalize.py`; `utils/kinematics.py:prepare_kinematic_sequence`; `gesture_capture.py:record_one_sample`, `validate_sample_quality`; facts.md B1, B13 | **Eq** spatial normalisation; **Eq** linear temporal resampling; **Eq** wrist-trajectory scaling; **Eq** quality-gate rule. **Fig** `fig_normalisation_steps.png`: one res sample raw → wrist-centred → 60 frames (0.4). **Fig** `fig_wrist_trajectories.png`: wrist paths of the 5 res samples in palm lengths (0.4). **Fig** `fig_kinematic_smoothing.png`: fingertip speed envelope before and after Savitzky-Golay + cubic resampling (0.4) |
| 3.3 Programming Tools Details | 2 | ~380 | notes/library_versions.md; facts.md A4; codebase_map.md §2 | **Table** libraries and versions (0.4); **Table** pre-trained models: file, size, role (0.3); **Table** hardware and OS (0.3) [TODO: you] |

Facts from project_details.md: none.

**Flag (3.1):** the only real data is one enrolled profile (`templates/res`: 5 pose templates, 5 raw recordings, face embedding). There is no multi-user dataset and no real impostor data, and the text will say so. Length is reachable; honesty depends on you. Need from you: (a) confirm `res` is a real person's registration (and whether the person may be named); (b) any other real registrations or attempt logs; (c) how many people tried the system.

### Chapter 4: Methodology (18.5 pages)
| Section | Pages | Words | Sources | Figures / tables / equations / listings |
|---|---|---|---|---|
| 4.1 Design / Methodology 1 of Existing Work | 1.5 | ~410 | papers_index.md: one DTW-based in-air gesture authentication paper (chosen after indexing) | **Fig** `fig_existing_method_1.png`: that paper's pipeline as the paper describes it (graphviz, 0.4) |
| 4.2 Design / Methodology 2 of Existing Work | 1.5 | ~410 | papers_index.md: one hand-geometry or multimodal authentication paper (chosen after indexing) | **Fig** `fig_existing_method_2.png` (graphviz, 0.4) |
| 4.3 Proposed Architecture | 2.5 | ~560 | codebase_map.md §1-2; project_summary.md §1 | **Fig** `fig_architecture.png`: modules and data flow: capture, normalisation, face, macro gates, anthropometrics, kinematics, decision, storage, aging (drawn with matplotlib, 0.6). **Created.** **Table** module → file → responsibility (0.4) |
| 4.4 Proposed Design / Methodology | 11 | ~1,550 | facts.md A1-A4, B2-B12; discrepancies.md (so that no docs claim slips in) | sub-plan below (non-text ≈ 6.9 pages) |
| 4.5 Proposed Complete Flowchart | 2 | ~400 | codebase_map.md §1 | **Fig** `fig_end_to_end_flowchart.png`: registration and authentication lanes on one page (1.0), with a step-by-step walkthrough in the text. **Created.** (Replaces the two separate flowcharts planned earlier.) |

**Chapter 4 file layout (decided 2026-10-02, build order):** `04a_*.md` = 4.1-4.3; `04b_gesture_gates.md` = 4.4 opening + gesture-gate subsections (**written**); `04c_*.md` = remaining 4.4 subsections: face anchor, hand anthropometrics, kinematics, decision rule/soft consensus/legacy path, template aging, storage, user interface (to write); `04d_complete_flowchart.md` = 4.5 (**written**). 4.4 subsection order changed: gesture gates first (G1 DTW + calibration, G2/G4, G3, wrist path, G2-G4 calibration, fusion), then face, hand biometrics, decision, aging, storage, UI.

**Budget effect:** 04b came to ≈ 7 pages (≈ 1,400 words, 10 equations, 2 listings, 3 figures, 1 table) and 04d to ≈ 1.8 pages, against the 8 pages targeted for this session. The remaining 4.4 subsections (04c) still need ≈ 6 pages (4 figures, decision table and listing), so 4.4 ≈ 13 pages instead of 11 and Chapter 4 ≈ 20.5. Body Chapters 1-6 ≈ 62 pages (still within 50-100). Real page counts will replace these estimates at the first build.

4.4 sub-plan (subsections 4.4.x; original order, see layout note above):
| Subsection | Content | Equations | Figures / tables / listings |
|---|---|---|---|
| 4.4.1 Face anchor | YuNet detection; SFace cosine; three score tiers; median + majority over up to 6 frames | cosine similarity; piecewise tier mapping | **Fig** `fig_face_score_zones.png`: mapped confidence vs cosine from `classify_face_score`, zones at 0.400 and 0.530. **Created.** |
| 4.4.2 Gate 1: DTW and threshold calibration | 63-D frames, dtaidistance with defaults, MAD calibration, floors 2.0 / 3.0 | DTW recurrence; θ formula | **Fig** `fig_dtw_alignment.png`: warping path between two res enrolment samples. **Created.** **Fig** `fig_dtw_calibration.png` (pending): res pairwise DTW with robust, percentile, cap and floor lines (config.json values). **Listing** `gesture_compare.py:compute_threshold_details` candidate and floor lines |
| 4.4.3 Gates 2 and 4: finger states | angle + tip-distance rule; frame-aligned mismatch; 6-segment maximum; thumb included | extension rule; M_avg; M_seg; margin-floor-cap rule | **Fig** `fig_finger_angle_geometry.png` (schematic). **Fig** `fig_finger_state_timeline.png`: finger states of all 5 res templates with segment boundaries and transition counts. **Created.** |
| 4.4.4 Gate 3: transition order | majority smoothing; transitions of fingers 1-4 only (thumb excluded); normalised Levenshtein; empty-sequence case | dissimilarity | **Listing** `gesture_compare.py:extract_finger_transitions` (thumb exclusion and de-duplication) |
| 4.4.5 Wrist-path gate | trajectory DTW; floor 3.0; active only with raw recordings | (refers to wrist scaling and θ formula) | none |
| 4.4.6 Gesture score fusion and macro rule | S_macro; per-template conjunction | S_macro; macro rule | **Table** per-gate default / floor / margin / cap (0.4). **Fig** `fig_score_fusion_weights.png`: all fusion weights, marking which scores decide and which are only reported (also cited in 4.4.9). **Created.** |
| 4.4.7 Hand anthropometrics | 5 ratios; median signature; tolerance; 4-of-5 rule; confidence | r1-r5; tolerance; match and confidence | **Fig** `fig_hand_ratios.png`: the five segments on the schematic hand |
| 4.4.8 Kinematics | speed envelope; jerk ratio; rhythm bins; peak phase; dwell; confidence | velocity; jerk; match rule; confidence | **Fig** `fig_velocity_profile.png`: genuine (res sample 1, MEASURED) vs hesitant (benchmark jerky impostor, SIMULATED) speed envelopes with bins and dwell window. **Created.** |
| 4.4.9 Decision rule, soft consensus, legacy path | conjunctive grant; soft-consensus override; face_match=None path; multimodal score computed but not decisive | grant rule; soft-consensus condition; S_multi (both forms) | **Table** failure-reason strings and triggers (0.4). **Listing** `gesture_compare.py:authenticate_with_details` identity-decision block |
| 4.4.10 Template aging | six conditions; worst-template replacement; atomic rewrite | aging condition | **Fig** `fig_aging_flowchart.png` (graphviz) |
| 4.4.11 Storage and registration safeguards | staging-folder swap; atomic writes; username rules; quality gate; cohort warning | none | refers to the Chapter 3 file table (no new figure) |
| 4.4.12 User interface | registration and login windows; dashboard panels | none | **Fig** `fig_dashboard_render.png`: `gesture_auth.build_dashboard` drawn on a blank frame, captioned "rendered without a camera" (replaced by a real screenshot if you supply one) |

4.4 non-text check: 8 figures × 0.4 = 3.2; 2 tables = 0.8; 3 listings = 0.6; ~22 equations × 0.07 = 1.5; total 6.1 + 1,650 words (4.4 pages) = 10.5.

Facts from project_details.md: none. **4.1 and 4.2 are blocked until papers_index.md exists**; 4.3-4.5 are written first, 4.1-4.2 left as `[TODO: after papers index]`.

### Chapter 5: Results and Discussion (11.5 pages): preliminary evaluation
Opening paragraph of the chapter states that the semester-1 evaluation is preliminary and SIMULATED, describes the attacker model of the synthetic cohorts ("perfect replay of the enrolled motion with rescaled hand geometry; face cosines assumed, not measured; no liveness detection"), and points to Section 6.2 for the semester-2 real-user protocol. No pooled FAR, FRR or EER appears anywhere in the report.

| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 5.1 Experimental Setup | 1.5 | ~260 | notes/library_versions.md; evaluation scripts; `test_wavelock.py`; notes/results/ | **Table** test environment: OS, Python, libraries, CPU, camera (0.4) [hardware TODO]; **Table** experiments: name, script, data, MEASURED/SIMULATED, trials (0.4) |
| 5.2 Qualitative Results | 3 | ~300 | screenshots from you; `test_wavelock.py` run output | **Fig** registration, granted, denied and face-alert screenshots (0.5 each) [TODO: you]; marked placeholders `fig_screen_*_PLACEHOLDER.png` exist until real screenshots are put in report/figures/screenshots/; **Table** self-test scenarios and outcomes from a real run of test_wavelock.py (SIMULATED inputs) (0.5) |
| 5.3 Quantitative Results | 4 | ~250 | notes/results/benchmarks_2026-10-02.md (+ raw .txt); notes/results/far_audit_2026-10-02.md and far_audit/replay.json; test_wavelock run (still to do in S2); config.json | **Table** registration statistics of res (0.4) [MEASURED once res is confirmed]; **Table** gesture-only benchmark, acceptance per cohort × configuration (0.5) [SIMULATED]; **Table** multimodal benchmark, acceptance per cohort × configuration (0.5) [SIMULATED]; **Table** per-attack acceptance with 95% Clopper-Pearson intervals, one row per attack type, no pooled rate (0.4) [SIMULATED]; **Table** sensitivity of the photo-plus-copied-gesture accepts to the DTW floor and to the anatomy rule (audit checks C3, C4) (0.4) [SIMULATED]; **Fig** `fig_cohort_acceptance.png`: per-cohort acceptance by configuration, both benchmarks, 95% intervals (0.8, full page width × 16 cm) [SIMULATED]. **Created.**; **Table** real-user observations (0.3): teammates' attempts and the earlier ~10-person imitation test, as informal observations with 95% intervals [TODO: you; dropped if no details] |
| 5.4 Discussion | 3 | ~940 | facts.md; discrepancies.md; far_audit_2026-10-02.md; results | Mandatory limitations: synthetic benchmarks; thumb excluded from Gate 3; soft-consensus override in `authenticate_with_details`; no liveness detection; masks untested; few (one) real users. Plus: **2-D photo accepted by the face stage (informal team observation) and gesture replay video untested**; benchmark attacker built from the enrolment templates (contamination, optimistic FRR); DTW threshold set by the 2.0 floor instead of the calibrated 1.30; anatomy rule accepts one ratio off by 25-33% while genuine variation is ≤ 4.9%; simulated pause erased by noise in the similar-hand generator; benchmarks bypass the real face models, wrist-path gate and smoothed kinematics; why 0/10 real imitators and 9/30 synthetic replays are both plausible; multimodal score not decisive; numpy outside the requirements pin. Each limitation is tied to its semester-2 remedy in 6.2. **Table** comparison with surveyed systems (sensor, users, metric) marked "not directly comparable: different data" (0.5) |

Facts from project_details.md: none.

**Flag (5.2):** without screenshots only the self-test table and ~300 words exist (~1.3 pages, −1.7). Need from you: 4 screenshots (registration with landmarks; ACCESS GRANTED; ACCESS DENIED with its reason; face look-alike or impostor alert) and one line each on what was being attempted.

**Flag (5.3):** all benchmark numbers are SIMULATED; MEASURED data is one registration. Need from you, if available: (a) details of the earlier ~10-person imitation test (date, code version, attempts per person); (b) optional, a few documented attempts by teammates on each other's gestures, with screenshots; (c) the 2-D photo observation (what was shown, what the face stage displayed). Without them −0.3 pages. In either case no real-world FAR/FRR is claimed in semester 1.

**Flag (5.1):** hardware (laptop/CPU, RAM, webcam model, OS build, lighting, camera distance) is not in the repo. Without it −0.2 pages and a `[TODO]` row.

### Chapter 6: Conclusion and Future Directions (3.5 pages)
| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 6.1 Conclusion | 1.5 | ~450 | Ch 4-5; states what semester 1 delivered and that the security evaluation is preliminary | **Table** objectives (from 1.3) vs outcome (0.3) |
| 6.2 Future Directions | 2 | ~600 | 5.4; discrepancies.md; far_audit_2026-10-02.md §5-6 | Written as the **semester-2 plan**: (1) liveness / presentation-attack detection for the face (photo, screen replay) and for the gesture (replay video), approaches named only once the papers index has sources for them; (2) real-user evaluation protocol: offline replay of recorded attempts through `gesture_auth.evaluate_attempt`, multiple enrolled users, attack types reported separately, genuine attempts on a different day, 95% intervals; (3) threshold and anatomy-rule review using real genuine data (DTW floor, per-ratio limits); (4) benchmark fixes (per-attack reporting, pause-generator bug, held-out genuine probes); (5) smaller items: thumb transitions, depth, decisive or removed multimodal score, encrypted templates, attempt limiting. **Table** semester-2 work plan: work item, method, success measure, months (0.4) [timeline TODO: you] |

### Chapter 7: References (2.5 pages)
IEEE numeric, in order of first citation. Only papers in notes/papers_index.md and verified tool/model sources (MediaPipe, OpenCV YuNet/SFace, dtaidistance, NumPy, SciPy). Anything unverifiable is marked [UNVERIFIED] in notes and left out.

### End matter (no budget)
- List of Publications: status of docs/WaveLock- Multilayer Gesture Authentication.pdf [TODO: you].
- Plagiarism report, first page [TODO: you, after the check].

---

## 3. Writing order (one chapter per session)

Done: S0 setup, S1 code study.

| Session | Work | Depends on |
|---|---|---|
| S2 | Data and figures session (no chapter text). **Done:** both benchmarks run with hash check (benchmarks_2026-10-02.md); FAR audit (far_audit_2026-10-02.md). **Remaining:** run test_wavelock.py and save output; write report/scripts/ for the code-derived figures of Ch 3-5 (including `fig_cohort_acceptance.png` from far_audit/replay.json) | imports checked 2026-10-02 |
| S3 | Chapter 3 Materials and Methods | S2 |
| S4 | Chapter 4 Methodology, 4.3-4.5 (4.1-4.2 left as TODO) | S2 |
| S5 | Chapter 5 Results and Discussion | S2; your screenshots and hardware if supplied |
| S6 | Phase 1b: notes/papers_index.md from the 16 PDFs in the batches listed in progress.md (may take 2 sessions) | – |
| S7 | Chapter 2 Literature Survey, then 4.1-4.2 | S6 |
| S8 | Chapter 1 Introduction | S6, Ch 4 |
| S9 | Chapter 6 and Chapter 7 References | all chapters |
| S10 | Front matter, abstract, abbreviations; build (pandoc + pandoc-crossref, template as reference doc); LibreOffice PDF; report the real page count; rebalance short chapters | all |

---

## 4. Material you must supply (summary)

| Needed for | Item |
|---|---|
| 3.1, 5.3 labels | Is `templates/res` a real person's registration? Name allowed? Any other users/attempt logs? |
| 3.3, 5.1 | Hardware: laptop/CPU, RAM, webcam model, OS build; lighting; camera distance |
| 5.2 | Four screenshots with one-line descriptions |
| 5.3 | Details of the ~10-person imitation test; optional teammate attempts with screenshots; the 2-D photo observation |
| 6.2 | Rough semester-2 timeline (months) and anything already agreed with the guide |
| 2.1 (if short) | 3-5 extra papers from the candidate list |
| 1.1 (optional) | Personal motivation |
| Front matter | Chairperson title; "narayan" spelling; batch wording |
| End matter | Publication status of own paper; plagiarism report |

## 5. Shortfall summary

| Section | Budget | Reachable now | Shortfall | Cause |
|---|---|---|---|---|
| 2.1 | 7 | 5.5-7 | up to −1.5 | depends on paper index |
| 3.3 | 2 | 1.7 | −0.3 | hardware table |
| 5.1 | 1.5 | 1.3 | −0.2 | hardware |
| 5.2 | 3 | 1.3 | −1.7 | screenshots |
| 5.3 | 4 | 3.7 | −0.3 | no real-user table |
| **Worst case** | | | **−4.0** | Chapters 1-6 ≈ 56 pages, still above 50 |

## 6. Review log (this plan re-read and corrected 2026-10-02)

1. Page budgets did not fit their word counts once figures were counted: 4.4 was 8 pages with ~2,000 words plus ~6 pages of figures, tables, listings and equations. Re-budgeted every section with the non-text allowances in §0; 4.4 → 10.5, 4.5 → 2.5 (two full-page flowcharts), 3.1 → 3.5, 2.2 → 2.5, 5.2 → 3, 5.3 → 4, 5.4 → 3; word targets for 1.4, 3.3, 5.1, 6.1 lowered to match. Body Chapters 1-6: 53 → 59.
2. The first worst case (50.4 pages) left out the literature-survey risk; with it the body could fall below 50. The re-budget and §5 now give a worst case of about 55.
3. Figure file names contained numbers (e.g. fig_4_13_…), against CLAUDE.md's rule never to hand-type figure numbers; renamed to descriptive names, numbering left to the build.
4. Pandoc cannot number equations or chapter-prefix captions by itself; pandoc-crossref (or a post-processing step) added and listed for installation.
5. The plan stated the content of unread papers (an EEG reading of "cerebral responses"; that the arm-movement paper is the minimum-jerk model, while also suggesting that paper as an "extra" source). Group descriptions now say they come from file titles only; the duplicate candidate was removed.
6. A separate storage-layout figure duplicated the Chapter 3 file table; removed and replaced by a cross-reference.
7. Figures drawn from templates/res are now captioned as such and labelled MEASURED only after you confirm the profile is real.
8. Running the benchmarks against templates/res could in principle rewrite config.json (`load_user_anthropometric_profile` does so for outdated profiles); S2 now checks file hashes before and after.
9. Session numbering continued from completed S0-S1.
10. Checked that each code-derived figure has a real source: config.json (DTW calibration), res raw/pose .npy (normalisation, trajectories, smoothing, finger-state heatmap, velocity profile), `classify_face_score` (face tiers), `build_dashboard` (dashboard render), `cohort_library` (landmark map, cohort gestures). `import mediapipe` (0.10.21 with numpy 2.3.5) and `import gesture_compare` succeed here.
11. (Two-semester update) Chapter 5 reframed as a preliminary SIMULATED evaluation using per-attack tables with intervals; the pooled FAR/FRR/HTER table and `fig_far_frr.png` were removed and replaced by a sensitivity table (same page count). Section 5.4 gains the audit findings and the 2-D photo observation. Section 6.2 grows from 1 to 2 pages as the semester-2 plan. Chapter 6: 2.5 → 3.5; body 59 → 60.
