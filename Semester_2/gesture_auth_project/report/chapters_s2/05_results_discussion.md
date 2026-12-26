# Results and Discussion {#sec:ch-results}

This chapter reports what the second semester could establish without a new user study. Every result carries one of three labels:

- **MEASURED.** Obtained from real people: the stored single-session enrolment recordings, re-used in leave-one-out and cross-user trials, and a few live sign-ins read in developer mode. Timings measured on the development computer also carry this label.
- **SIMULATED.** Obtained from synthetic data or from real recordings that were deliberately transformed: shifted in time, mirrored, or turned into synthetic attackers.
- **NOT TESTED.** Real attempts on different days, imitation by people who watched the gesture, photographs, videos, masks, and any real use of the mobile application.

MEASURED and SIMULATED results are never pooled into one error rate. No real-world FAR or FRR is claimed.

## Experimental Setup {#sec:experimental-setup}

@tbl:s2-experiments lists the experiments of the second semester. All of them were run on the development computer of @tbl:s2-hardware with the code of commit `e8bf108`, except the 2026-10-16 and 2026-10-19 runs, which used the same scripts on earlier commits of the same code (the stored results are identical where they overlap; @sec:results-loo). Thresholds were always calibrated from enrolment recordings only. The single exception, choosing among matcher variants by their results on the same trials, is stated where it occurs.

| ID | Question | Script (output) | Data | Label | Trials |
|---|---|---|---|---|---|
| E1 | genuine and zero-effort acceptance of WaveLock; contribution of each layer; two baselines | `evaluate_real_recordings.py` (`semester2/real_eval_baseline_*.json`, `real_eval_all_profiles_2026-10-22.*`) | stored recordings | MEASURED | 25 + 100 (5 users); 35 + 210 (7); 45 + 360 (9) |
| E2 | does any alternative matcher reduce genuine rejections? | `semester2/matcher_experiments.py` (`matcher_exp_*.json`) | stored recordings, 7 profiles | MEASURED | 35 + 210 per variant |
| E3 | sensitivity to the start of the gesture in the window; effect of the trim | `semester2/timing_shift.py` (`journal/timing_shift.json`) | stored recordings, shifted | SIMULATED shift | 25 per offset and method |
| E4 | does a mirrored hand pass? | `semester2/mirror_attack.py` (`mirror_attack.json`) | stored recordings, mirrored | SIMULATED attack | 35 (7 profiles) |
| E5 | per-attack acceptance against synthetic attackers | `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` (`journal/bench_*`) | synthetic cohorts from 5 profiles | SIMULATED | 30 per cohort and profile |
| E6 | effect of a lower DTW floor | `semester2/floor_benchmark.py` (`floor_benchmark.txt`) | synthetic cohorts, 3 profiles | SIMULATED | 30 per cohort |
| E7 | thumb-reach distribution for the liveness threshold | `journal/thumb_reach.py` | stored recordings | MEASURED | 2,017 frames |
| E8 | time to evaluate one attempt | `real_user_eval/latency.py`, `journal/latency_variants.py` | stored recordings | MEASURED (timing) | 125 per run |
| E9 | does the software behave as specified? | the four test suites | simulated input | test runs | @tbl:s2-tests |

: Experiments of the second semester (paths relative to `notes/results/`). {#tbl:s2-experiments}

@tbl:s2-tests lists the automated test suites and the results of the runs made for this report on 2026-10-22 (commit `e8bf108`).

| Suite | What it checks | Result |
|---|---|---|
| `test_wavelock.py` | core: registration, gates, face and soft-consensus logic, kinematics, storage, aging and drift anchor, attempt limit, owner check, liveness logic, trim, check level, encryption, evaluation scripts | 35/35 passed |
| `test_web_backend.py` | the HTTP server with a SIMULATED camera: security checks, registration, sign-in granted and denied, lockout, hidden scores, face enrolment, owner check, liveness with a simulated user | 15/15 passed |
| `test_web_ui_e2e.py` | the web pages in headless Chrome against the simulated camera, both themes and phone width | no problems found (66 screenshots) |
| `mobile/tests/test_mobile_core.py` | the mobile Python side against the desktop | 27/27 checks passed |
| `mobile/tests/e2e_mobile.py` | the built mobile application at phone size in headless Chrome with synthetic hand input and Chrome's fake camera | first run stopped after 8 passed checks with an error in the test driver (a page element replaced while being read, `StaleElementReferenceException`); second run: ended with "ALL PASSED" (the saved output keeps its last 40 lines) |

: Automated test suites and their results (outputs in `notes/results/semester2/tests_2026-10-22.txt`). {#tbl:s2-tests}

@fig:s2-evidence-map relates the parts of the system to the kind of evidence available for each.

![Evidence map: which parts of WaveLock are covered by MEASURED results on stored recordings, by SIMULATED benchmarks, by automated tests only, or by nothing yet.](../figures_s2/fig_s2_evidence_map.png){#fig:s2-evidence-map width=15.8cm}

## Qualitative Results {#sec:qualitative-results-s2}

**Interfaces.** The three front ends were exercised end to end with simulated input. @fig:ui-liveness (Chapter 4) shows the liveness challenge on the Sign in page. @fig:s2-web-pages shows the web application's dashboard and registration wizard, and @fig:s2-mobile-pages the mobile application. All screenshots were taken by the browser tests with the simulated camera, so they show a drawn face and synthetic hands, not a person. They demonstrate the interface and the flow, not recognition performance. Screenshots with the real webcam are still to be added [TODO: screenshots of the web and mobile applications with the real webcam, taken by consenting team members].

![The local web application with the SIMULATED camera of the test suite (`test_web_ui_e2e.py`; test user "alice", drawn face, synthetic hand). (a) Dashboard, light theme. (b) Last step of registration, which shows the calibrated limits once to the person who has just enrolled. (c) A granted and (d) a denied sign-in in protected mode, which shows only the decision and the attempts left.](../figures_s2/fig_s2_web_pages.png){#fig:s2-web-pages width=15.8cm}

![The mobile application at phone size in headless Chrome (`mobile/tests/e2e_mobile.py`; synthetic hand input, Chrome's built-in fake camera image, test profile registered without a face). (a) Registration complete. (b) Liveness challenge passed; the user starts the recording. (c) A granted and (d) a denied sign-in.](../figures_s2/fig_s2_mobile_pages.png){#fig:s2-mobile-pages width=15.8cm}

**Live sign-ins of one user (MEASURED, developer mode).** On 2026-10-19 Charan reported repeated rejections in the web application (notes/results/semester2/README.md). Three failed sign-ins were examined in developer mode:

- **Shape matched.** The DTW distances were 1.08, 1.39 and 1.23, all within the user's threshold of 2.0.
- **Frame-by-frame checks failed.** The finger-state mismatch was 0.40, 0.45 and 0.30 against a limit of 0.17, the worst segment 0.66, 0.70 and 0.48 against 0.34, and the rhythm 0.42, 0.39 and 0.38 against 0.35.

The overall shape of the gesture was therefore right, but its timing within the window differed from enrolment, which led to the temporal trim (@sec:trim). After the profile was recalibrated with the trim, five live sign-ins on the restarted server gave three grants; before the change, one of six had been granted:

- **Frame-by-frame checks.** Finger states and worst segment passed in all five attempts, at 0.08-0.16 against 0.24 and 0.14-0.32 against 0.50.
- **Two rejections.** One failed on finger order (0.667 against 0.40) and one on rhythm (0.352 against 0.35).
- **One liveness failure.** It was caused by the identity-frame bug described in @sec:liveness, which was fixed in the next commit.

These are observations of one user on one evening. They show the mechanism, not a rate.

**Behaviour of the safeguards.** The tests of @tbl:s2-tests confirm, with simulated input, the specified behaviour of every safeguard:

- a damaged face file blocks the sign-in;
- an inconsistent registration restarts and finally stops;
- five failures lock the account for 30 s and the next lockout for 60 s;
- scores are absent from normal-mode responses;
- a re-registration without a recent sign-in is refused;
- encrypted files round-trip and are refused when damaged;
- the aging anchor refuses a template that is too far from the enrolment.

## Quantitative Results {#sec:quantitative-results-s2}

### Leave-one-out evaluation of the nine users (MEASURED) {#sec:results-loo}

@tbl:s2-loo and @fig:s2-loo-ablation give the result of experiment E1 for all nine users with the code as described (legacy pose method, no trim, Standard check level). The 45 genuine trials are leave-one-out trials, and the 360 zero-effort trials present each user's five recordings to the other eight users' profiles.

| Layer or method | Genuine accepted | 95% interval | Zero-effort impostors accepted | 95% interval |
|---|---|---|---|---|
| DTW only (AirAuth-style) | 45/45 (100%) | 92.1-100 | 0/360 | 0-1.0 |
| DTW-KNN, $k = 3$ (Shin et al.) | 45/45 (100%) | 92.1-100 | 0/360 | 0-1.0 |
| Gesture gates | 42/45 (93.3%) | 81.7-98.6 | 0/360 | 0-1.0 |
| Gesture gates + hand anatomy | 42/45 (93.3%) | 81.7-98.6 | 0/360 | 0-1.0 |
| Gesture gates + kinematics | 41/45 (91.1%) | 78.8-97.5 | 0/360 | 0-1.0 |
| Full gesture decision (WaveLock) | 41/45 (91.1%) | 78.8-97.5 | 0/360 | 0-1.0 |

: Leave-one-out genuine trials and cross-user zero-effort trials of the nine users (MEASURED, single session, face stage off; `notes/results/semester2/real_eval_all_profiles_2026-10-22.txt`, variant "current"). Intervals are Clopper-Pearson [@clopper1934]. {#tbl:s2-loo}

![Genuine acceptance of each layer and baseline on the 45 leave-one-out trials of the nine users, with 95% Clopper-Pearson intervals (MEASURED). Every method accepted 0 of 360 zero-effort impostor trials.](../figures_s2/fig_s2_loo_ablation.png){#fig:s2-loo-ablation width=15.8cm}

**Per user.** Genuine acceptance was 3/5 for Aarav, 4/5 for Bhavya and Eshan, and 5/5 for the other six users. Each user's zero-effort acceptance was 0/40, with an interval of 0-8.8% per user.

**Rejection reasons.** The four rejected genuine trials failed five checks between them: the finger-transition order (gate G3) three times, the fused gesture score once and the kinematic check once.

**Equal error rate.** The equal error rate of the fused gesture score and of the DTW ratio was 0%. Every genuine trial scored better than every impostor trial on both. This is reported for reference only: the decision is a conjunction of gates, not a threshold on one score, and the impostor set is easy.

**Earlier subsets.** The analyses of 2026-10-16 and 2026-10-19 used the five users whose profiles were registered first (Aarav, Divya, Eshan, Harsha and Janani). On these five, WaveLock accepted 22 of 25 genuine trials (88.0%, interval 68.8-97.5%) and 0 of 100 zero-effort trials (0-3.6%). On seven users (adding Bhavya and Ishaan), it accepted 30 of 35 (85.7%, 69.7-95.2%) and 0 of 210 (0-1.7%) (`semester2/real_eval_baseline_5users.json`, `real_eval_baseline_7users.json`). Several later experiments (E3, E5, E7, E8) were run on the five-user subset and are reported on it.

The DTW-only and DTW-KNN baselines accepted more genuine trials than WaveLock and the same number of impostors. On these data, every layer beyond gate G1 cost genuine acceptances without any measurable gain against zero-effort impostors. Hand anatomy alone did not separate the nine people: 328 of the 360 cross-user attempts (91.1%, interval 87.7-93.8%) matched the claimed user's hand anatomy, and 197 matched the claimed user's kinematics. The gesture, not the hand, separated the users. What the extra layers are designed for, imitation and replay, is not represented in these trials (@sec:discussion-s2).

### Temporal trim and check level on the stored recordings (MEASURED) {#sec:results-all-profiles}

The run of 2026-10-22 evaluated the two semester-2 options, the temporal trim and the Relaxed check level, on the same trials as @tbl:s2-loo (@tbl:s2-all-profiles).

| Layer or method | As described (no trim, Standard) | With the temporal trim | Trim and Relaxed check level |
|---|---|---|---|
| DTW only (AirAuth-style) | 45/45 | 45/45 | 45/45 |
| DTW-KNN, $k = 3$ | 45/45 | 45/45 | 45/45 |
| Gesture gates | 42/45 | 41/45 | 41/45 |
| Gesture gates + hand anatomy | 42/45 | 41/45 | 41/45 |
| Gesture gates + kinematics | 41/45 | 41/45 | 41/45 |
| Full gesture decision (WaveLock) | 41/45 (91.1%, 78.8-97.5) | 41/45 (91.1%, 78.8-97.5) | 41/45 (91.1%, 78.8-97.5) |
| Zero-effort impostors, every method | 0/360 (0-1.0) | 0/360 (0-1.0) | 0/360 (0-1.0) |

: Genuine leave-one-out trials accepted for the code as described and for its two semester-2 options, nine users (MEASURED, single session, face stage off; `notes/results/semester2/real_eval_all_profiles_2026-10-22.txt`). Percentages and 95% Clopper-Pearson intervals are given for the full decision and the impostors. {#tbl:s2-all-profiles}

The trim changed four genuine decisions but not the total. It turned a rejection into an acceptance for Aarav and Bhavya, and an acceptance into a rejection for Gauri and Harsha. With the trim, the Relaxed check level changed no decision, because the kinematic check rejected none of these genuine trials.

An earlier run on eight users, before Gauri registered, recorded 36/40 genuine trials without the trim and 37/40 with it, with 0/280 impostors (notes/results/semester2/README.md). Its output was not saved. The run of 2026-10-22 reproduces these figures when Gauri (5/5 without the trim, 4/5 with it) is left out, and it replaces that record as the reference result.

### Matcher variants (MEASURED) {#sec:results-variants}

Experiment E2 replaced one part of the matcher at a time and re-ran E1 on the seven users registered at the time (@tbl:s2-variants). Each patch was first checked to change its own quantity on one trial.

| Variant | What changes | Genuine, 7 users | Genuine, first 5 users | Zero-effort |
|---|---|---|---|---|
| base | the matcher as described | 30/35 | 22/25 | 0/210 |
| thumb | thumb included in gate G3 | 27/35 | 19/25 | 0/210 |
| trim | still frames trimmed (prototype of the temporal trim) | 30/35 | 22/25 | 0/210 |
| align | gates G2 and G4 compared along the DTW warping path | 30/35 | 22/25 | 0/210 |
| window | DTW with a Sakoe-Chiba window of 25% of the length | 30/35 | 22/25 | 0/210 |
| kinedge | Savitzky-Golay filter edges in "nearest" mode | 30/35 | 22/25 | 0/210 |
| kinpalm | kinematic frames scaled by palm length | 30/35 | 22/25 | 0/210 |
| depth | logarithm of the palm size as a depth cue in the wrist path | 30/35 | 22/25 | 0/210 |
| floor1.5 / floor1.0 | DTW threshold floor 1.5 / 1.0 instead of 2.0 | 30/35 | 22/25 | 0/210 |
| trajfloor1.0 | wrist-path floor 1.0 instead of 3.0 | 30/35 | 22/25 | 0/210 |
| trajfloor0.5 | wrist-path floor 0.5 | 29/35 | 21/25 | 0/210 |

: Matcher variants on the stored recordings (MEASURED; `notes/results/semester2/matcher_exp_*.json`, README step 7). {#tbl:s2-variants}

No variant accepted more genuine trials than the base matcher, and every variant accepted no zero-effort impostors, so none was adopted. With 25 to 35 genuine trials, a difference of one trial is not meaningful. Including the thumb in gate G3 cost three genuine acceptances, which supports keeping it excluded for now. The experiment also showed that the floors, not the enrolment data, set several thresholds:

- **Wrist path.** Every profile's wrist-path threshold is the 3.0 floor, while a genuine wrist-path distance was 0.23 (Eshan).
- **DTW.** The 2.0 DTW floor sets the threshold of Bhavya, Divya and Ishaan, whose statistical thresholds would be 1.60, 1.25 and 1.10.

### Timing within the recording window (SIMULATED shift of MEASURED recordings) {#sec:results-timing}

Experiment E3 shifted each leave-one-out genuine recording of the first five users later or earlier by 4, 8 or 12 frames, keeping the length of the recording. A late start was simulated by repeating the first frame and cutting the end, and an early start by cutting the beginning and repeating the last frame. @fig:timing-shift shows the result for the matcher without and with the temporal trim.

![Genuine trials accepted (of 25, first five users) when the gesture starts earlier (negative) or later (positive) in the recording window than at enrolment, for the matcher without and with the temporal trim (SIMULATED shift of MEASURED recordings; `notes/results/journal/timing_shift.json`).](../figures_s2/fig_timing_shift.png){#fig:timing-shift width=12.5cm}

Without the trim, acceptance fell from 22 of 25 at the enrolment timing to 4 or 5 of 25 when the gesture started 8 or 12 frames late, and to 3 to 8 when it started early. With the trim, 16 to 20 of 25 were accepted for the late starts and 5 to 19 for the early starts. Summed over the six shifted conditions, the trim raised genuine acceptance from 43 to 85 of 150 trials. It did not help every user at every offset. For Divya, the trim accepted 1 of 5 at a 4-frame late start where the untrimmed matcher accepted 4. For early starts of 8 or more frames, the start of the gesture was cut away, which the trim cannot repair. In the developer-mode check of Charan's sign-ins (@sec:qualitative-results-s2), the trim turned repeated frame-by-frame failures into passes.

### Check level (MEASURED) {#sec:results-check-level}

With the trim, the first five users had 22 of 25 genuine trials accepted at both check levels, Standard and Relaxed (`journal/real_trim.txt`, `real_trim_relaxed.txt`), with 0 of 100 impostors; on all nine users both levels accepted 41 of 45 (@tbl:s2-all-profiles). On these recordings the kinematic check rejected none of the genuine trials once the trim was applied, so the Relaxed level showed no gain. Its effect can only appear in live sign-ins: Charan's live rhythm values were 0.28-0.41 against a limit of 0.35. Its cost is visible only in simulation. The SIMULATED jerky and hesitant replay cohort, which the kinematic check stops, would no longer be stopped (@tbl:s2-bench).

### Mirrored hand and handedness (SIMULATED attack on MEASURED recordings) {#sec:results-mirror}

**Mirrored recordings.** Each user's own recordings were mirrored ($x \to 1 - x$) and presented to a profile built from the same recordings, which is the most favourable case for an attacker. None of the 35 was accepted. Eighteen were rejected on DTW distance alone and 17 on DTW distance together with the fused score (`semester2/mirror_attack.json`).

**Handedness.** The sign of the hand's chirality was the same in every frame of all 35 recordings, for every user (`semester2/handedness_analysis.json`). It is stable within a user, but identical across users, so it cannot separate these users. A separate handedness gate would therefore add nothing measurable on these data and was not added.

### Synthetic per-attack benchmarks (SIMULATED) {#sec:results-benchmarks-s2}

The corrected benchmarks were run for the profiles of the first five users. @tbl:s2-bench gives the acceptances summed over the five profiles (150 trials per cohort), and @fig:s2-attack-bench shows them with intervals.

| Cohort (SIMULATED) | Gesture gates | + anatomy (hand) / + identity (multimodal) | Full system | 95% interval, full |
|---|---|---|---|---|
| *Hand-only benchmark* | | | | |
| Genuine (held-out probes) | 129 | 129 | 126 | 77.1-89.5% accepted |
| Zero-effort | 0 | 0 | 0 | 0-2.4% |
| Perfect replay, distinct hand | 56 | 51 | 51 | 26.5-42.2% |
| Perfect replay, similar hand | 128 | 128 | 95 | 55.1-71.0% |
| Perfect replay, jerky / hesitant | 132 | 132 | 12 | 4.2-13.6% |
| *Multimodal benchmark* | | | | |
| Genuine (held-out probes) | 127 | 122 | 122 | 74.2-87.2% accepted |
| Zero-effort | 0 | 0 | 0 | 0-2.4% |
| Perfect replay, distinct hand, stranger's face | 74 | 64 | 0 | 0-2.4% |
| Perfect replay, similar hand, stranger's face | 133 | 90 | 0 | 0-2.4% |
| Photo-level face + perfect replay | 60 | 56 | 56 | 29.6-45.6% |
| Look-alike face + perfect replay | 131 | 101 | 0 | 0-2.4% |

: Synthetic benchmark acceptances summed over the profiles of the first five users, 150 trials per cohort (SIMULATED; `notes/results/journal/bench_summary.json`). In the multimodal benchmark the middle column is gesture + hand and the face is added in the full system; face cosines are assumed, not measured. {#tbl:s2-bench}

![Acceptance per synthetic cohort, summed over the profiles of the first five users (SIMULATED). Light bars: gesture gates only; dark bars: full system with 95% Clopper-Pearson intervals. (a) Hand-only benchmark, face off. (b) Multimodal benchmark with assumed face cosines.](../figures_s2/fig_s2_attack_bench.png){#fig:s2-attack-bench width=15.8cm}

The benchmarks support four observations, all SIMULATED:

- **Zero-effort attempts.** The gesture gates rejected every one.
- **Hesitant imitation.** The kinematic check reduced the accepted jerky or hesitant replays from 132 to 12 of 150.
- **Stranger and look-alike faces.** With the face enrolled, no replay presented with a stranger's or a look-alike's face was accepted.
- **Photo-level face.** The only accepted attack in the multimodal benchmark combined a face at the cosine of a photograph with a perfect replay of the user's motion: 56 of 150, or 20, 9, 16, 5 and 6 of 30 for Aarav, Divya, Eshan, Harsha and Janani.

This is the attack the liveness challenge is designed to stop. The benchmark does not include the challenge, so the reduction that the challenge achieves against a real photograph has not been measured. In the hand-only benchmark, perfect replays with a hand of similar proportions were accepted in 95 of 150 trials, all 30 of them for Divya (`journal/bench_hand_*.txt`).

### DTW threshold floor (SIMULATED) {#sec:results-floor}

Experiment E6 re-ran the hand-only benchmark for the three profiles whose DTW threshold equals the 2.0 floor, with the floor lowered to 1.5 (@tbl:s2-floor).

| User | Floor | Genuine rejected (of 30) | Replay, distinct hand accepted | Replay, similar hand accepted |
|---|---|---|---|---|
| Divya | 2.0 | 6 | 6 | 30 |
| Divya | 1.5 | 6 | 0 | 30 |
| Bhavya | 2.0 | 2 | 3 | 19 |
| Bhavya | 1.5 | 8 | 0 | 19 |
| Ishaan | 2.0 | 4 | 5 | 24 |
| Ishaan | 1.5 | 4 | 0 | 24 |

: DTW threshold floor 2.0 against 1.5 for the floor-bound profiles (SIMULATED; `notes/results/semester2/floor_benchmark.txt`). {#tbl:s2-floor}

The lower floor removed every accepted distinct-hand replay of these three profiles. It raised the SIMULATED genuine rejections of Bhavya from 2 to 8 of 30 and did not change the similar-hand replays. On the stored recordings it changed no decision (@tbl:s2-variants). The floor was left at 2.0, and the decision is recorded as open (`CHANGES_SINCE_SEMESTER_1.md`, section 6) [TODO: team decision on the DTW floor `MIN_THRESHOLD`].

### Decision time (MEASURED) {#sec:results-latency}

The time taken by `gesture_auth.py:evaluate_attempt` to decide one attempt was measured by presenting each of the 25 recordings of the first five users to each of their five full profiles (125 timed evaluations after a warm-up run), with five templates and the face stage off. On 2026-10-16 the median was 274.7 ms and the 95th percentile 280.0 ms (`real_user_eval/latency_2026-10-16.txt`). On 2026-10-19 the median was 314.0 ms without the trim and 313.5 ms with it (`journal/latency_variants.txt`). The two runs differ by about 40 ms, which reflects the load on the computer during each run rather than the code, since the trim made no difference within the same run. These times exclude the camera, MediaPipe and the face models. A sign-in also includes the challenge (up to 12 s) and the 3 s recording, so the decision time is not the limiting step.

### Mobile parity (test runs) {#sec:results-mobile}

The mobile application's parity checks, run by the team on 2026-10-20 (`mobile/README.md`), found the following agreement with the desktop:

- **Python side.** Identical results within $10^{-9}$ for the quality gate, registration report, saved configuration, sign-in results with details and template aging, in CPython and in Pyodide.
- **DTW.** The NumPy stand-in differed from dtaidistance by 0.0 on random data and on all real template pairs.
- **Face.** YuNet detections were identical (0.000 px), and SFace embeddings had a cosine of at least 0.99994 to those of OpenCV on a public-domain test portrait.

The mobile Python side was re-checked for this report: all 27 parity checks of `mobile/tests/test_mobile_core.py` passed on 2026-10-22, and the end-to-end test passed all its checks on its second run (@tbl:s2-tests).

These checks show that the phone runs the same decision as the desktop on the same input. They do not show how well the phone's landmarks and face crops match a person's enrolment in practice, which has not been measured.

## Discussion {#sec:discussion-s2}

**What the real recordings show.** On the only real data available, WaveLock accepted 91.1% of the leave-one-out genuine trials of the nine users and none of the 360 zero-effort impostor trials. The interval of the genuine rate, 78.8-97.5%, is wide because there are only 45 trials. The impostor interval, 0-1.0%, is consistent with the Rule of 3 of Mansfield and Wayman, under which zero errors in 360 trials bound the rate only at about 0.8% [@mansfield2002]. The trials are not fully independent either, because each person contributes several recordings. Two properties of the data make these results optimistic for genuine users. First, the genuine trials come from the same session as the templates, so the variation between days, which is where template ageing appears [@mansfield2002], is absent. Second, the face stage is off, so face rejections of genuine users are not counted.

**Why the impostor result says little about security.** A zero-effort impostor in these trials performs their own, different gesture. Every method, down to DTW alone, rejected all of them. This was expected, since the gesture is a chosen secret: it shows that the gesture separates the nine users, not that WaveLock resists an attacker who has seen the gesture. Hand anatomy alone did not separate the nine people (328 of 360 cross-user trials matched it), and the DTW-KNN baseline benefits from a closed set in which every impostor is enrolled. The layers that are meant to resist an informed attacker could only be evaluated against synthetic attackers, and there their contribution was clear. The kinematic check stopped most hesitant replays, and the face check stopped replays presented with other faces. On the real recordings the same layers cost genuine acceptances (45 of 45 for DTW alone against 41 of 45 for the full decision). This trade-off cannot be judged without real imitation attempts.

**Synthetic attackers.** The synthetic benchmarks remain the only source of attack results. Their attacker reproduces the enrolled motion exactly, which is stronger than any human imitator, while their face cosines are assumptions, not measurements. Perfect replays with a hand of similar proportions were still accepted in simulation, for example all 30 for Divya. The reason is visible in the design: such an attacker matches the gesture by construction, and hand ratios within the anatomy tolerance cannot be told apart from the user's. Only the face and the kinematics can stop this attacker, and in the hand-only benchmark the face is off. The photograph-level face combined with a perfect replay remained the one accepted attack in the multimodal benchmark (56 of 150). The liveness challenge targets exactly this attack, but its effect is NOT TESTED, because no real photograph or video was presented to it.

**Liveness.** The challenge follows an established idea: a random prompt that a recording cannot anticipate [@kollreider2007], with a three-dimensional head-turn cue that a flat photograph lacks. Its random-video argument gives a chance of 1/8 or 1/12 per attempt (@eq:liveness-chance). This is not small. Within the five attempts allowed before the first lockout, such a video would pass the challenge at least once with probability $1 - (7/8)^5 \approx 0.49$ with a face enrolled, and $1 - (11/12)^5 \approx 0.35$ without. The lockout slows repeated attempts but does not prevent them. The challenge therefore only filters such attacks, and the gesture, hand and face checks of the same attempt must still be passed. The argument also concerns a video that cannot adapt to the instruction; it is not a measured attack result. The limits are those of challenge-response in general [@ramachandra2017]: it requires cooperation, it is aimed at photographs and replays, and a live attacker or a real-time deep fake can answer it. Its thresholds come from the geometry of the face (0.10 yaw change) and from the stored frames (0.40 thumb reach), not from measurements on many people. A user who turns the head only slightly, or holds the thumb at an unusual angle, may fail it. No measurement exists of how often this happens. Testing it requires attack presentations with real artefacts and genuine attempts by many people, as ISO/IEC 30107-3 describes [@iso30107-3].

**The temporal trim.** The trim was the one change to matching adopted in the second semester. On the stored recordings, where the gesture already starts as at enrolment, it changed individual decisions but not the total (41 of 45 genuine trials with and without it). Its benefit appeared where the timing differs: for one user in live sign-ins and for most users in the simulated timing shifts. It had no cost on the zero-effort trials (0 accepted in every run). It addresses the dependence of the frame-by-frame checks on the start of the gesture, with the same reasoning as endpoint detection in speech [@rabiner1975]. It is not a complete solution: one user did worse with the trim at a small late start, a gesture started before the recording begins cannot be recovered, and the start-when-ready recording is the other half of the remedy.

**Operating points.** The floors set most thresholds: every wrist-path threshold is the 3.0 floor, and the 2.0 DTW floor sets the threshold of three profiles. The wrist-path gate therefore rejects only very different hand paths. Lowering the DTW floor to 1.5 removed the simulated distinct-hand replays of the three affected profiles. The only cost visible was in simulated genuine probes, and the single-session recordings cannot show the cost across days. The decision was therefore left to the team. Until it is taken, the floor is a known permissive operating point, as it was at the end of the first semester.

**Operational safeguards.** Most of the second-semester work closed weaknesses that a code review could find without any data:

- a fail-open face check;
- a lenient face rule;
- forced acceptance at registration;
- unlimited attempts;
- visible scores;
- unprotected profile changes;
- plain files;
- unbounded aging.

These changes are verified by tests, not by experiments, and their limits are structural. The attempt and verification files can be reset by anyone with file access. DPAPI protects stored templates against other accounts and other computers but not against software in the user's session. Like any standard encryption, it leaves the template exposed whenever it is decrypted for matching [@jain2008]. The aging anchor bounds drift by the original threshold, but within that bound slow drift remains possible, and an impostor sample that passes every check would still be accepted as an update, the risk described by Rattani et al. [@rattani2009]. On the phone the profiles are not encrypted, and developer mode and the liveness check can be changed by whoever holds the unlocked phone.

**The front ends.** The web and mobile applications reuse the decision code instead of re-implementing it, and the mobile parity tests show agreement within $10^{-9}$. This makes the evaluation of the core valid for all three front ends in one respect only, the decision for a given input. The input itself differs on a phone: another hand model, camera and frame rate. The team tried the application on a OnePlus Nord 5, but no sign-in on a phone was measured or logged, so mobile performance is NOT TESTED.

**Comparison with the semester-1 plan.** @tbl:s2-plan-outcome compares the plan of the first semester with what the second semester delivered.

| Planned work item (semester-1 Table 6.2) | Outcome in semester 2 | Evidence |
|---|---|---|
| Liveness / presentation-attack detection | randomised finger-count and head-turn challenge, bound to the enrolled face, on all front ends | implemented and tested with simulated users; real photo and video attacks NOT TESTED |
| Real-user data collection | not possible; the stored enrolment recordings re-used instead | MEASURED, single session, 9 users |
| Per-attack evaluation with intervals | leave-one-out evaluation with Clopper-Pearson intervals, ablation and two baselines; per-attack synthetic benchmarks | MEASURED (zero-effort only) and SIMULATED |
| Operating-point review on real data | eleven matcher variants tested, including lower DTW and wrist-path floors; none adopted; floor decision open | MEASURED and SIMULATED |
| Benchmark corrections | per-attack output, held-out genuine probes, pause fix, "perfect replay" naming | done |
| Further items (thumb in G3, depth in the wrist path, encryption, attempt limit, smoothing edges) | thumb, depth and smoothing edges tested and not adopted; encryption and attempt limit implemented | MEASURED (variants); tests |

: The semester-1 plan and its outcome in the second semester. {#tbl:s2-plan-outcome}

**Limitations.** The results of this chapter are subject to the following limitations, which apply throughout the report:

- **Real data.** All attack results are synthetic, and the real recordings come from a single session per person.
- **Few people.** The recordings come from only nine people.
- **Matcher.** The thumb is excluded from gate G3, and the soft-consensus override in `gesture_compare.py:authenticate_with_details` is unchanged.
- **Untested attacks.** Masks and other face coverings are untested, as are real photographs, videos and imitators.
- **Liveness.** The liveness thresholds were not measured on many people.
- **Mobile.** The mobile application was not measured with real users, and its profiles are unencrypted.
