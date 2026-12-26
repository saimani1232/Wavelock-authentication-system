# Report plan: WaveLock semester-2 report

**Status 2026-10-22 (session 26):** all chapters drafted at the user's request in one session; Word build report/WaveLock_Report_S2.docx by report/scripts/build_report_s2.py (copy of the submitted semester-1 .docx for the format). Code now cited as commit e8bf108 (main = mobile-pwa). Sections differ from this plan where noted in notes/progress.md (session 26).

Written 2026-10-21 (session 25). Built from notes/report_structure.md (college template), notes/report_plan.md (semester-1 plan, page arithmetic reused), notes/facts.md, notes/discrepancies.md, notes/papers_index.md, `../CHANGES_SINCE_SEMESTER_1.md` §6-8, notes/results/semester2/README.md, notes/results/journal/, notes/results/real_user_eval/ and diagrams/README.md. Code state described: branch `mobile-pwa` (HEAD e8bf108), checked out in `Semester_2/gesture_auth_project`. Branches `semester2-features` and `mobile-pwa` are not merged into `main`; the report describes the code as it is on `mobile-pwa` and must say so in 3.3 and 5.1 [TODO: re-check the branch and commit just before the final build; if the branches are merged, cite the merge commit instead].

**Framing.** This is the **semester-2 report** of the two-semester project. Semester 1 (submitted report `report/WaveLock_Report_MASTER.docx`) delivered the multimodal system and a preliminary SIMULATED evaluation, and its Section 6.2 / Table 6.2 set the semester-2 plan. The team has stated that a real-user study (several sessions, real attack material) is **not possible**. Semester 2 therefore delivered (a) the countermeasures and fixes of the plan, (b) two new front ends (local web app, on-device mobile web app), and (c) an evaluation that uses only the **stored enrolment recordings** (MEASURED, single session, zero-effort impostors only) and **synthetic benchmarks** (SIMULATED). Every chapter states this scope.

---

## 0. Ground rules (unchanged from semester 1 unless stated)

- **Chapters and numbering.** Same seven chapters as semester 1 (CLAUDE.md): 1 Introduction, 2 Literature Survey, 3 Materials and Methods, 4 Methodology, 5 Results and Discussion, 6 Conclusion and Future Directions, 7 References. Section titles of the template are kept word for word (the template's mis-numbered contents are renumbered sequentially, as in semester 1; "Ttabular" → "Tabular"). Sub-sections may be renamed (team answer in todo_for_me.md: "you can do but dont change the main sections").
- **Files.** Chapters in `report/chapters_s2/NN_name.md` (separate from the semester-1 Markdown, which is out of sync with the Word master and must not be touched). Figures in `report/figures_s2/` (copies, never edits, of `diagrams/png/*.png` plus new matplotlib figures). Reference list `report/references_s2.json`.
- **Page arithmetic** (semester-1 plan §0): 375 words per full text page; ordinary figure 0.4 page; full-page diagram 1.0; tall diagram (03, 04) 1.0-1.2; table 0.3-0.6; display equation 0.07.
- **Evidence labels.** MEASURED = the stored enrolment recordings of real people (5 confirmed-distinct profiles lib, res, saimani, test, umesh; 8 profiles in total with lm, ui, new, whose ownership is not confirmed) or live developer-mode readings from the team's own sign-ins. SIMULATED = synthetic impostors, synthetic face embeddings, time-shifted or mirrored copies of real recordings, synthetic hand input in browser tests. NOT TESTED = real users over several sessions, real photo / video / imitator attacks, masks, phones with real users. Never pooled into one FAR.
- **Mandatory limitations** in 1.2, 5.4 and 6.1: synthetic benchmarks; single-session recordings; small number of real users (5 confirmed); thumb excluded from Gate 3 (`gesture_compare.py:extract_finger_transitions`); soft-consensus override in `gesture_compare.py:authenticate_with_details`; masks untested; liveness thresholds geometric estimates not measured on many people (`utils/liveness.py` docstring); mobile app not measured with real users; mobile profiles unencrypted.
- **Figures (decided 2026-10-21, team).** The hand-drawn Excalidraw diagrams in `diagrams/` are NOT used in the report. They were redrawn with neat text in matplotlib by `report/scripts/make_figures_s2.py` (graphviz is not installed) into `report/figures_s2/` (300 dpi, at most 15.8 cm wide), each rule re-checked against the code: `fig_s2_system_overview` (diagram 01), `fig_s2_registration_flow` (02), `fig_s2_sign_in_flow` (03), `fig_s2_decision_logic` (04), `fig_s2_after_decision` (05), `fig_s2_profile_storage` (06), `fig_s2_mobile_app` (07), `fig_s2_evidence_map` (08). The redrawn figures say "on by default" for encryption (discrepancy 20) and give no mobile end-to-end check count (discrepancy 22). Wherever this plan names `NN_*.png` from `diagrams/png/`, the matching `fig_s2_*.png` is meant.
- **Self-plagiarism.** Chapters 2-4 overlap in subject with the semester-1 report. Recap paragraphs are rewritten and kept short; full descriptions of semester-1 components are referenced to the semester-1 report instead of repeated [TODO: ask the guide whether the semester-1 report may be cited as a source and whether overlap with it counts in the < 20 % plagiarism check].

---

## 1. Page budget summary

| Part | Pages |
|---|---|
| Ch 1 Introduction | 5.5 |
| Ch 2 Literature Survey | 8 |
| Ch 3 Materials and Methods | 8.5 |
| Ch 4 Methodology | 17 |
| Ch 5 Results and Discussion | 14 |
| Ch 6 Conclusion and Future Directions | 3.5 |
| **Body, Chapters 1-6** | **56.5** |
| Ch 7 References (~35 IEEE entries) | 3 |
| **Body including references** | **59.5** |
| Front matter and end matter | ~13, not counted |

Worst case (§5): about 52 pages for Chapters 1-6, still above the 50-page minimum. The semester-1 build came out ~25 % longer than its plan (76 vs 60 pages), so the real risk is the 100-page upper limit, not the lower one; trim in Chapters 4 and 5 first.

---

## 2. Chapter-by-chapter plan

"Need from you" items appear as `[TODO: …]` in the text and in notes/todo_for_me.md (section "Semester-2 report").

### Front matter (no budget)
Same order as the submitted semester-1 report (team decision 2026-10-02 / 2026-10-09): Title page, Certificate, Contents, Declaration, Acknowledgement, Abstract, List of Tables, List of Figures, List of Abbreviations, List of Symbols, Chapters 1-7, List of Publications, Plagiarism report. Need from you: report title and subtitle for semester 2, submission month/year, review date, whether guide and panel are unchanged (all [TODO]). Abstract (≤ 250 words) written last; states the MEASURED single-session scope and that no real-world FAR is claimed.

New abbreviations expected: PAD (presentation attack detection), PWA (progressive web app), DPAPI, ONNX, LOO (leave-one-out), CI, KNN, CSP, HTTP, API, WCAG.

### Chapter 1: Introduction (5.5 pages) — **drafted 2026-10-21**
Draft measured: 1,935 words of prose (≈ 5.2 pages) + Figure 1.1 (1.0) + Table 1.1 (0.5) ≈ 6.7 pages, about 1.2 over budget. Accepted for now (the total is well inside 50-100); if the build runs long, shorten the contribution bullets, which repeat Chapter 4 detail.

| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 1.1 Introduction (Background) | 2.2 | ~650 | papers_index.md (tari2006shoulder, aviv2010smudge, chahar2015leap, zhang2020mediapipe); semester-1 report Ch 5-6 (informal three-user test 4/6 and 0/15, notes/progress.md session 9; Table 6.2 plan); CHANGES §6 | **Fig** `01_system_overview.png` (1.0): three front ends, one shared core |
| 1.2 Problem Statement | 1 | ~380 | semester-1 Table 6.2; code_review_2026-10-13.md; semester2_status_2026-10-19.md | none |
| 1.3 Objectives | 1 | ~330 | CHANGES §1, §2, §7, §8; code citations | numbered list |
| 1.4 Contributions | 1.3 | ~330 | CHANGES §7-8; notes/results/semester2/README.md | **Table** contribution → file:function (0.5) |

Numbers used in Ch 1 and their sources: §4 of this plan.

### Chapter 2: Literature Survey (8 pages)
Semester 1 surveyed gesture authentication, skeleton recognition, hand geometry, motor control and fusion (16 papers, notes/papers_index.md). Semester 2 adds the topics of its new work. Only the recap of semester 1 is short (≤ 1 page).
| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 2.1 Comprehensive Survey | 5 | ~1,700 | 2.1.1 recap of the semester-1 survey (papers_index.md themes 1-7, 1 page). New sub-sections, all from **docs/journal/references.bib** entries verified online 2026-10-16/19: 2.1.2 face presentation attacks and liveness (ramachandra2017, kollreider2007, pan2007, chingovska2012, iso30107-3); 2.1.3 performance testing and reporting (iso19795, mansfield2002, clopper1934); 2.1.4 adaptive template update (uludag2004, rattani2009); 2.1.5 biometric template protection (jain2008, iso24745, dpapi); 2.1.6 end-point / activity detection in recordings (rabiner1975, used for the temporal trim); 2.1.7 gesture baselines re-implemented (aumi2014airauth DTW-only, shin2022dtwknn DTW-KNN) | **Fig** `fig_s2_survey_topics.png` (new, matplotlib, 0.4): semester-1 and semester-2 survey topics |
| 2.2 Summary and Findings of 2.1 in Tabular Format | 1.5 | ~100 | as 2.1 | **Table** new sources: ref, topic, method, data, finding relevant to WaveLock (~1.3 pages, ~10 rows) |
| 2.3 Challenges | 0.8 | ~300 | 2.1; semester-1 Discussion | none |
| 2.4 Motivation of the Project Work | 0.7 | ~260 | 2.3; Ch 1.2 | none |

**Blocker:** the new papers are not in "Reasearch papers/" and not in notes/papers_index.md; the journal session verified their bibliographic data, not their content. Before writing Ch 2, each new source must be read (PDF supplied by the team, or an open-access copy) and indexed in notes/papers_index.md under a "semester 2" heading; anything that cannot be read is cited only for what its title and abstract state, or marked [UNVERIFIED] and left out [TODO: team to supply PDFs of the ~13 new sources].

### Chapter 3: Materials and Methods (8.5 pages)
| Section | Pages | Words | Sources | Figures / tables / equations |
|---|---|---|---|---|
| 3.1 Datasets Description | 3 | ~650 | `evaluate_real_recordings.py:CONFIRMED_DISTINCT`, `load_recordings`; notes/results/semester2/README.md; `templates/<user>/config.json` (statistics only, never arrays); synthetic generators in `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` (SIMULATED); `notes/results/journal/thumb_reach.txt` (2710 real enrolment frames) | **Table** stored profiles: profile, confirmed owner (yes/no), samples, raw frames, face enrolled, pose method, temporal trim, check level (0.5) [MEASURED; counts read by a script]; **Table** trial sets: LOO genuine 25 / 35 / 40, cross-user zero-effort 100 / 210 / 280, SIMULATED cohorts 30 each (0.4); **Fig** `06_profile_storage.png` (0.9) |
| 3.2 Methods of Data Processing and Pre-processing | 3.5 | ~800 | `gesture_compare.py:trim_still_frames` (3-97 % of cumulative motion, ≥ 60 % of frames), `matching_recording`; `utils/normalize.py` aspect-corrected pose method `aspect_x_wrist_unit_v2` (opt-in); `utils/face_auth.py` face enrolment (`FACE_SAMPLE_GAP_SEC` 0.35, same-person check); `utils/liveness.py:thumb_extended`, `count_shown_fingers`, `yaw_proxy`; leave-one-out profile building (`evaluate_real_recordings.py:build_profile`) | **Eq** trim span; **Eq** thumb reach in palm widths; **Eq** yaw proxy; **Fig** `fig_s2_trim_example.png` (new, matplotlib from one real raw recording, cumulative motion with the kept span, 0.4) [MEASURED]; **Fig** `docs/journal/figures/fig_thumb_reach.png` (copy, 0.4) [MEASURED] |
| 3.3 Programming Tools Details | 2 | ~380 | notes/library_versions.md; `requirements.txt`; `web_app.py`, `web_backend/` (stdlib HTTP); `mobile/README.md` (Pyodide 0.29.5, Python 3.13, numpy 2.2.5, scipy 1.14.1, MediaPipe Tasks Vision 0.10.35, ONNX Runtime Web 1.29.0); hardware from todo_for_me.md (i7-12650H, 16 GB, integrated USB2.0 HD UVC WebCam) | **Table** desktop / web libraries (0.4); **Table** mobile runtime (0.4); **Table** hardware (0.3) [TODO: phone models used for the mobile app, if any] |

### Chapter 4: Methodology (17 pages)
Template items: two existing designs, then the proposed architecture, design and flowchart.
| Section | Pages | Words | Sources | Figures / tables / equations |
|---|---|---|---|---|
| 4.1 Design / Methodology 1 of Existing Work | 1.5 | ~420 | the **semester-1 WaveLock design** as submitted (semester-1 report Ch 4; facts.md B1-B13), with the weaknesses found in the code review (code_review_2026-10-13.md §2: N1-N4, no attempt limit, scores shown) | **Fig** semester-1 `fig_architecture.png` (copy, 0.5) |
| 4.2 Design / Methodology 2 of Existing Work | 1.5 | ~420 | DTW-KNN gesture authentication (shin2022dtwknn, papers_index.md) and the DTW-only design of AirAuth (aumi2014airauth), as re-implemented for comparison (`evaluate_real_recordings.py:dtw_knn`, k = 3, closed set) | **Fig** semester-1 `fig_existing_method_1.png` (copy, 0.4) or a new DTW-KNN schematic |
| 4.3 Proposed Architecture | 2 | ~450 | CHANGES §2, §8; diagrams/README.md | **Fig** `01_system_overview.png` (cited again, not repeated: Ch 1 shows it) → use **Fig** `07_mobile_app.png` (1.0) here; **Table** module → file → responsibility, semester-2 modules only (`utils/liveness.py`, `utils/attempt_limit.py`, `utils/secure_store.py`, `web_backend/*`, `mobile/py/mobile_core.py`, `migrate_profiles.py`) (0.5) |
| 4.4 Proposed Design / Methodology | 9.5 | ~2,100 | sub-plan below | non-text ≈ 4 pages |
| 4.5 Proposed Complete Flowchart | 2.5 | ~350 | diagrams 03 and 04 | **Fig** `03_sign_in_flow.png` (1.2), **Fig** `04_decision_logic.png` (1.0) |

4.4 sub-plan:
| Subsection | Content (code is the source) | Figures / tables / equations |
|---|---|---|
| 4.4.1 Fail-closed face and multi-frame face rule | N1 `gesture_compare.py:load_user_profile`; N3 `utils/face_auth.py:verify_face_over_frames` / `decide_face_over_samples` (face in most sampled frames, reason `insufficient_face_frames`) | none |
| 4.4.2 Registration safeguards | N4 `gesture_capture.py:collect_gesture_samples` (no forced acceptance, ≤ 2 restarts); face enrolment from 5 spaced frames with same-person check; owner check `utils/attempt_limit.py:verified_recently` (`OWNER_VERIFICATION_SEC` 600) | **Fig** `02_registration_flow.png` (1.0) |
| 4.4.3 Liveness challenge | `utils/liveness.py`: `new_challenge` (N ∈ 1..4 fingers; head turn left/right with face, second different count without), `CHALLENGE_TIMEOUT_SEC` 12, `HOLD_SEC` 0.6, `THUMB_OUT_MIN` 0.40, `HEAD_TURN_MIN` 0.10, identity frame = most frontal; start-when-ready `RECORD_READY_WINDOW_SEC` 20, `HAND_WAIT_AFTER_CHALLENGE_SEC` 3.0; chance argument 1/8 and 1/12 (module docstring, re-derive in text) | **Eq** yaw proxy; **Table** challenge steps and limits (0.4); **Fig** `docs/journal/figures/fig_ui_liveness.png` (copy, 0.4) [TODO: confirm it shows a team member who consented] |
| 4.4.4 Temporal trim | `TEMPORAL_TRIM_METHOD` "motion_span_v1", `trim_still_frames`, applied to profile and attempt alike | (Eq in 3.2) |
| 4.4.5 Check level | `CHECK_LEVEL_STANDARD` / `RELAXED`; relaxed leaves kinematics out of the decision (`gesture_auth.py:evaluate_attempt`, `use_kinematics`), aging still needs good kinematics; weaker against hesitant imitation | none |
| 4.4.6 Attempt limit and lockout | `utils/attempt_limit.py:record_attempt`: 5 failures → 30 s, doubling per lockout, max 900 s; persisted; log in `templates/.attempts/`; liveness failure counts, ready-window timeout does not | **Fig** `05_after_the_decision.png` (1.0) |
| 4.4.7 Template aging with drift anchor | `gesture_compare.py:_aging_anchor` (anchor written at first update), `AGING_ANCHOR_RATIO` 1.0, `_append_aging_log` (`AGING_LOG_MAX` 20); sign-in no longer writes `config.json` | **Eq** anchor condition |
| 4.4.8 Encryption at rest | `utils/secure_store.py` (DPAPI, `MAGIC`, entropy; new files encrypted when DPAPI is available; plain files still read; `migrate_profiles.py --encrypt/--decrypt`); existing real profiles left plain; limits from the docstring | none |
| 4.4.9 Scores hidden; developer mode | `gesture_auth.py` / `web_backend/service.py` `--debug` | none |
| 4.4.10 Web application | `web_app.py`; `web_backend/camera.py` (one camera thread, `FACE_LOCK`, face models on their own thread), `server.py` (127.0.0.1 only, Host / cross-site / custom-header checks, CSP), `service.py` (calls the existing functions, no decision logic re-implemented) | **Table** pages and what they do (0.4) |
| 4.4.11 On-device mobile application | `mobile/README.md`, `mobile/py/mobile_core.py`, shims (NumPy DTW stand-in), `src/js/local/face_core.js`; IndexedDB storage; `utils/face_auth.py:decide_face_over_samples` split | (Fig 07 in 4.3) |

Design reasons not recorded in the code (e.g. why 5 failures, 30 s, 600 s, 0.40, 0.10, 12 s) are stated as "set during development" only where that is true [TODO: team to give any reasons they know].

### Chapter 5: Results and Discussion (14 pages)
Opening paragraph: the evaluation scope (stored single-session recordings, zero-effort impostors, SIMULATED attacks; real-user study not possible), and the three labels.
| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 5.1 Experimental Setup | 1.5 | ~350 | evaluation scripts; notes/results/semester2/README.md; real_user_eval/README.md; hardware; branch/commit | **Table** experiments: id, question, script, data, label, trials (0.6); **Fig** `08_evidence_and_tests.png` (1.0) [after the mobile e2e count is re-checked, §6] |
| 5.2 Qualitative Results | 2.5 | ~350 | web-app and mobile screenshots [TODO: team, real webcam, consenting people]; `Semester_2/ui_review/` sheets (SIMULATED camera, layout only); live developer-mode check of user `new` (3 of 5 granted after the trim; notes/results/semester2/README.md "Live check after the trim") [MEASURED, one user] | **Fig** web sign-in with liveness, granted/denied, register wizard, mobile app (0.5 each) [TODO] |
| 5.3 Quantitative Results | 6.5 | ~900 | see table below | ~8 tables, 2 figures |
| 5.4 Discussion | 3.5 | ~1,150 | all of the above; facts.md; discrepancies.md | **Table** semester-1 plan item (Table 6.2) → semester-2 outcome → evidence label (0.6) |

5.3 results and their files (all numbers to be copied from these files, never retyped from memory):
| Result | Label | File |
|---|---|---|
| Leave-one-out, 5 confirmed users: genuine 22/25 (88.0 %, CI 68.8-97.5), zero-effort impostors 0/100 (CI 0-3.6); ablation DTW only 25/25, gesture gates 23/25, + anatomy 23/25, + kinematics 22/25; DTW-KNN 25/25, 0/100; rejection reasons | MEASURED | semester2/real_eval_baseline_5users.json; journal/real_current.txt |
| All profiles: 7 profiles 30/35 (CI 69.7-95.2), 0/210 (CI 0-1.7); 8 profiles current 36/40, trim 37/40, 0/280 both | MEASURED | semester2/real_eval_baseline_7users.json; 8-profile figures in semester2/README.md (trim section) only |
| Trim variant, 5 confirmed users: 22/25 genuine, 0/100; rejection reasons changed | MEASURED | journal/real_trim.txt |
| Check level standard vs relaxed: 8 profiles 37/40 both, 0/280 (README text only, no saved output); 5 confirmed users 22/25 both | MEASURED | semester2/README.md; journal/real_trim_relaxed.txt (5 users) [TODO: re-run the 8-profile trim / relaxed evaluation and save the output, since only the README records it] |
| 11 matcher variants against the base matcher (thumb 27/35, trajfloor0.5 29/35, others 30/35), none adopted | MEASURED | semester2/matcher_exp_*.json (12 files incl. base) |
| Timing shift: accepted / 5 per start offset, current vs trim (new, lm) | SIMULATED shift of MEASURED recordings | semester2/timing_shift.json; journal/fig_timing_shift.png |
| Live sign-in readings of `new` before/after trim | MEASURED (one user, developer mode) | semester2/README.md |
| Mirror attack 0/35; chirality sign identical across users | SIMULATED attack on MEASURED recordings | semester2/mirror_attack.json, handedness_analysis.json |
| Thumb reach distribution (2710 frames; percentiles; threshold 0.40) | MEASURED | journal/thumb_reach.txt |
| DTW floor 2.0 vs 1.5 on res, lm, ui | SIMULATED | semester2/floor_benchmark.txt |
| Per-attack benchmarks on the 5 profiles (hand-only and multimodal), CIs, held-out genuine probes | SIMULATED | journal/bench_hand_*.txt, bench_multi_*.txt, bench_summary.json |
| Decision latency (median 274.7 ms, face off) and variants | MEASURED (timing, this laptop) | real_user_eval/latency_2026-10-16.txt; journal/latency_variants.txt |
| Self-tests: core 35, web backend 15, mobile core, mobile e2e | test runs | [TODO: re-run all suites on the final commit and save outputs to notes/results/semester2/tests_<date>.txt before quoting counts] |
| Mobile parity: Python side within 1e-9, DTW stand-in 0.0 difference, SFace cosine ≥ 0.99994 | test runs | mobile/README.md "Verified (2026-10-20)" [TODO: save the raw outputs in notes/results/] |

Figures in 5.3: **Fig** `fig_s2_loo_ablation.png` (new, matplotlib from the JSON: genuine acceptance per layer with CIs, 0.5) [MEASURED]; **Fig** `fig_timing_shift.png` (copy from docs/journal/figures, 0.4) [SIMULATED shift].

5.4 must contain: why zero-effort 0/100 says little about attacks (impostors perform different gestures); single-session recordings favour genuine acceptance; floors (DTW 2.0, wrist path 3.0) set most thresholds; perfect-replay similar-hand cohort still accepted in simulation (e.g. res 30/30, journal/bench_hand_res.txt) and why; liveness thresholds not measured on many people; liveness defeated by a live attacker or real-time deep fake (module docstring); DPAPI protects against other accounts/PCs, not same-user malware; mobile profiles unencrypted and developer mode switchable on an unlocked phone; plus every mandatory limitation of §0.

### Chapter 6: Conclusion and Future Directions (3.5 pages)
| Section | Pages | Words | Sources | Figures / tables |
|---|---|---|---|---|
| 6.1 Conclusion | 1.5 | ~450 | Ch 4-5 | **Table** semester-2 objectives (1.3) → outcome → label (0.4) |
| 6.2 Future Directions | 2 | ~650 | CHANGES §6 (open decisions: DTW floor, pose method N2); semester2_status §"Not started"/"Open issues" that remain; README "Open finding" (peak-phase jump); mobile limits | multi-session real-user study protocol (from semester-1 6.2, still open); real presentation-attack tests per ISO/IEC 30107-3; DTW floor decision; anatomy rule; thumb in G3; depth; multimodal score; phone evaluation; merge of branches |

### Chapter 7: References (3 pages)
IEEE numeric, order of first citation, in `report/references_s2.json`. Semester-1 entries (report/references.json, 24) reused where cited; new entries copied from docs/journal/references.bib only after their content is indexed (Ch 2 blocker).

---

## 3. Writing order (one chapter per session)

| Session | Work | Depends on |
|---|---|---|
| 25 (this) | plan + Chapter 1 | – |
| 26 | Figures and data session: copy diagrams to report/figures_s2/ (after §6 fixes); profile table script (counts only); `fig_s2_loo_ablation.png`, `fig_s2_trim_example.png`; re-run all test suites and save outputs | team answers on diagrams |
| 27 | Chapter 3 | 26 |
| 28 | Chapter 4 | 26 |
| 29 | Chapter 5 | 26; screenshots |
| 30 | papers index for the new sources | PDFs from the team |
| 31 | Chapter 2 | 30 |
| 32 | Chapter 6, References, abstract, front matter | all |
| 33 | Build (copy of the template, as in semester 1), real page count, trimming | all |

---

## 4. Numbers used in Chapter 1 and where they come from

| Number in Ch 1 | Source |
|---|---|
| 3.65 of 5 characters; 20 participants | papers_index.md, tari2006shoulder |
| 92 % / 68 % pattern recovery | papers_index.md, aviv2010smudge |
| 8 % of spoofing attempts accepted (Leap Password) | papers_index.md, chahar2015leap |
| 21 landmarks | papers_index.md, zhang2020mediapipe |
| five samples at registration, 3 s recording | facts.md A1 `NUM_REGISTRATION_SAMPLES`, A5 `RECORDING_DURATION_SEC` (unchanged on mobile-pwa: `gesture_compare.py`, `gesture_capture.py`) |
| semester 1: 18 self-tests; informal three-user test 4/6 genuine accepted, 0/15 impostor accepted | semester-1 report Ch 6.1; notes/progress.md sessions 4 and 9 |
| semester-1 plan items (Table 6.2) | semester-1 report `report/chapters/06_conclusion.md` |
| 5 confirmed users; 22/25 genuine (88.0 %, CI 68.8-97.5); 0/100 zero-effort (CI 0-3.6) | semester2/real_eval_baseline_5users.json |
| 11 matcher variants, none adopted | semester2/README.md step 7 table (11 variant rows besides base; 12 result files `matcher_exp_*.json` incl. base). notes/progress.md session 23 says "13"; the saved results support 11 |
| 8 profiles: genuine 36/40 → 37/40 with the trim, impostors 0/280 | semester2/README.md, trim section |
| lockout: 5 failures, 30 s, doubling, max 900 s | `utils/attempt_limit.py` constants |
| owner window 600 s (10 min) | `utils/attempt_limit.py:OWNER_VERIFICATION_SEC` |
| challenge: 1-4 fingers, head left/right, 12 s | `utils/liveness.py:new_challenge`, `CHALLENGE_TIMEOUT_SEC` |
| face enrolment frames 0.35 s apart | `utils/face_auth.py:FACE_SAMPLE_GAP_SEC` |
| tests: core 35, web backend 15 | `test_wavelock.py`, `test_web_backend.py` (test functions counted 2026-10-21) |
| mobile: Pyodide 0.29.5; parity within 1e-9; SFace cosine ≥ 0.99994 | mobile/README.md (verified 2026-10-20) |

---

## 5. Shortfall / risk summary

| Section | Budget | Reachable now | Shortfall | Cause |
|---|---|---|---|---|
| 2.1 | 5 | 3-5 | up to −2 | new sources not yet read |
| 5.2 | 2.5 | 1 | −1.5 | no web/mobile screenshots with a real camera yet |
| 3.3 | 2 | 1.8 | −0.2 | phone models unknown |
| **Worst case** | | | **−3.7** | Chapters 1-6 ≈ 52.8 pages |

Upper-limit risk: diagrams 03 and 04 are tall (about 1.2 pages each at 16 cm); semester 1 overran its plan by ~16 pages. If the first build exceeds ~95 pages in total, shorten 4.4.10-4.4.11 and the 5.3 variant tables first.

## 6. Points found while planning (to fix before the build)

1. Diagrams 01 and 06 say encryption at rest is "opt-in" / "can be sealed"; `utils/secure_store.py:encode_array` encrypts every new `.npy` file whenever DPAPI is available (default `encrypt=None` → `available()`), so on Windows it is on by default; only the conversion of existing profiles (`migrate_profiles.py --encrypt`) is opt-in. Logged as discrepancy 20.
2. CHANGES_SINCE_SEMESTER_1.md §7 item 9 describes a 1.5 s get-ready lead-in; the code on mobile-pwa has no 1.5 s constant and uses start-when-ready instead (`RECORD_READY_WINDOW_SEC` 20, `HAND_WAIT_AFTER_CHALLENGE_SEC` 3.0, item 14 superseded item 9). Logged as discrepancy 21. The report describes the code.
3. Mobile end-to-end test: CHANGES §8 says "23/23", diagram 08 says "31 checks". Neither is quoted until the suite is re-run (§2, Ch 5 table). Logged as discrepancy 22.
4. The benchmark printout still says "realistic C270 jitter" (discrepancy 15, unchanged).
