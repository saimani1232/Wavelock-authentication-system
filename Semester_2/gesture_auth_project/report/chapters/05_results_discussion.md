# Results and Discussion {#sec:ch-results}

This chapter reports the results of the first semester. As agreed for this stage of the project, the security evaluation is **preliminary**. Results from real people are labelled MEASURED; results from synthetic data are labelled SIMULATED. The only measured data are:
- the enrolment of one development profile;
- single real attempts captured on screen;
- the team's informal observations, including a small three-user test.

The benchmark attackers are synthetic. They replay the enrolled motion with a rescaled hand and use face similarities that are assumed, not measured, and no liveness detection exists. No real-world false acceptance or false rejection rate is claimed. The real-user protocol of the second semester is described in @sec:future-directions.

## Experimental Setup {#sec:experimental-setup}

All experiments ran on the machine described in @tbl:hardware, with the software versions of @tbl:libraries. @tbl:experiments lists every experiment reported in this chapter, its data and its label. The two benchmarks and the self-tests were run on 2026-10-02 from the project directory. SHA-256 hashes of every file in `templates/res` were identical before and after each run, so no experiment modified the enrolled profile (`notes/results/benchmarks_2026-10-02.md`).

| Experiment | Script / source | Data | Label | Size |
|---|---|---|---|---|
| E1 Enrolment calibration of profile `res` | `gesture_compare.py:build_profile_config` (stored `config.json`) | 5 real recordings | MEASURED | 10 sample pairs |
| E2 Live attempts on the dashboard | `gesture_auth.py` (screenshots) | real attempts | MEASURED | 3 attempts shown + 1 registration |
| E3 Self-test suite | `test_wavelock.py` | synthetic landmark sequences | SIMULATED | 18 tests |
| E4 Hand-only benchmark (no face) | `evaluate_biometric_security.py` | perturbations of the `res` templates | SIMULATED | 5 cohorts × 30 trials |
| E5 Multimodal benchmark | `evaluate_multimodal_security.py` | template perturbations + synthetic face vectors | SIMULATED | 6 cohorts × 30 trials |
| E6 Sensitivity replay of E5 | `notes/results/far_audit/` scripts | same trials as E5 | SIMULATED | 180 trials, 3 variants |
| E7 Informal imitation test (earlier gesture-only version) | team observation | about 10 people | user-reported, not logged | date, version and attempts not recorded |
| E8 Informal three-user test | team observation | 3 enrolled users | user-reported, not logged | 6 genuine, 15 impostor attempts |

: Experiments reported in this chapter. {#tbl:experiments}

The benchmark generators and cohorts are described in @tbl:benchmark-cohorts. Both benchmarks call the production decision function `authenticate_with_details` directly, but they differ from a live attempt in four respects (`notes/results/far_audit_2026-10-02.md`):
- face similarities are synthetic cosine values instead of YuNet/SFace outputs;
- the wrist-path gate is inactive;
- the kinematic profile is recalibrated from the 60-frame pose templates (the legacy method) instead of the smoothed raw recordings;
- the probes are derived from the enrolment templates themselves.

## Qualitative Results {#sec:qualitative-results}

**Registration** (@fig:screen-registration). The registration program first captures the face. It confirms the capture once five embeddings have been averaged, and then guides the user through five gesture samples with the MediaPipe hand skeleton overlaid on the mirrored camera image. The status bar shows "???" where the source text contains a dash, because OpenCV's text renderer cannot draw non-ASCII characters (notes/discrepancies.md).

![Registration (`gesture_capture.py`) for a test user: confirmation of the face enrolment (left) and the first of five gesture samples with the MediaPipe hand landmarks (right). The registration was made under the user name "mani".](../figures/screenshots/screen_registration.png){#fig:screen-registration width=15.8cm}

**A genuine attempt** (@fig:screen-granted). On the development profile `res`, the face was verified with a cosine similarity of 0.74, above the 0.530 threshold. The gesture matched with a DTW distance of 1.43 against the threshold of 2.0, a transition-order dissimilarity of 0%, a worst-segment mismatch of 10% and all four gesture gates passed. Hand anatomy (83% confidence) and kinematics (jerk ratio 0.8) also passed, and access was granted. The value shown as "Fused Multi-Score" (64.4%) is the gesture score $S_{\mathrm{macro}}$ (@sec:user-interface).

![Authentication dashboard after a genuine attempt on profile res (MEASURED, single attempt): face verified (cosine 0.74), DTW 1.43 below the threshold 2.00, 4/4 gesture gates, anatomy and kinematics passed, ACCESS GRANTED.](../figures/screenshots/screen_granted.png){#fig:screen-granted width=14.4cm}

**A rejected attempt** (@fig:screen-denied). The face was again verified (cosine 0.76), but the performed gesture differed from the enrolled one. Its DTW distance was 8.86, its transition-order dissimilarity 50% and its worst-segment mismatch 86%, so none of the four gesture gates passed, and the hand-anatomy check also failed. Access was denied, and the dashboard lists the failed conditions in the failure reason (truncated on screen to its first 26 characters). The kinematic check passed with a jerk ratio of 1.3. This attempt illustrates that a verified face alone does not grant access.

![Authentication dashboard after a rejected attempt on profile res (MEASURED, single attempt): face verified (cosine 0.76) but DTW 8.86, 0/4 gesture gates and failed anatomy check, ACCESS DENIED. The attempt used a different gesture from the enrolled one.](../figures/screenshots/screen_denied.png){#fig:screen-denied width=15.8cm}

**Face look-alike tier** (@fig:screen-face-alert). In idle mode, a second person in front of the camera scored a cosine similarity of 0.42 against the enrolled face of `res`. This falls in the look-alike band [0.400, 0.530): the dashboard shows an amber "sibling / look-alike" alert, and such a face would be rejected with `lookalike_sibling_detected`. This single observation shows the tier logic working on real images. It does not measure how reliably relatives are separated. The second person is a friend of the user with similar facial features, who consented to the publication of this image.

![Idle-mode face preview with a second person (MEASURED, single observation): cosine 0.42 against profile res, inside the 0.400-0.530 look-alike band, shown as an amber alert.](../figures/screenshots/screen_face_alert.png){#fig:screen-face-alert width=15.8cm}

**Self-tests** (@tbl:self-tests). All 18 tests of the camera-free suite passed in the run for this report. They show that the implementation behaves as designed on synthetic sequences; they do not measure recognition performance.

| Test | What it checks | Result |
|---|---|---|
| `test_usernames` | unsafe usernames (path separators, `..`, too long) are rejected | PASS |
| `test_registration_roundtrip_and_listing` | a saved profile reloads with raw recordings, path threshold and smoothed kinematics | PASS |
| `test_genuine_accepted` | at least 9 of 10 synthetic genuine attempts are accepted | PASS |
| `test_wrong_finger_order_rejected` | a reordered finger sequence fails gate G3 | PASS |
| `test_trajectory_gate` | the same hand shape on a different or static wrist path is rejected | PASS |
| `test_dtw_gate_is_enforced` | perfect finger scores cannot override a failed DTW gate | PASS |
| `test_face_reasons_and_soft_consensus` | face failure reasons; soft consensus needs a raw cosine of at least 0.70 | PASS |
| `test_face_classification_tiers` | match / look-alike / stranger tiers | PASS |
| `test_kinematic_frame_rate_stability` | jerk varies by less than 1.75× across 45-90 recorded frames | PASS |
| `test_legacy_profile_still_works` | profiles without raw recordings still authenticate | PASS |
| `test_smoothed_profile_requires_live_sequence` | smoothed profiles refuse a legacy live signature | PASS |
| `test_face_preserved_and_replaced` | re-registration keeps or replaces the face embedding correctly | PASS |
| `test_failed_save_keeps_old_profile` | an interrupted save leaves the old profile intact | PASS |
| `test_corrupted_config_is_reported_not_overwritten` | a corrupted config.json raises an error and is not overwritten | PASS |
| `test_template_aging_keeps_everything_aligned` | aging keeps templates, raw recordings and config consistent; low confidence never ages | PASS |
| `test_evaluation_scripts_run` | both benchmark scripts run end to end | PASS |
| `test_ui_evaluate_attempt_and_dashboard` | attempt evaluation and dashboard rendering without a camera | PASS |
| `test_models_and_mediapipe_load` | YuNet, SFace and MediaPipe load; blank frames give no face and no hand | PASS |

: Self-test results, 2026-10-02 (`notes/results/test_wavelock_2026-10-02.txt`; synthetic inputs). {#tbl:self-tests}

## Quantitative Results {#sec:quantitative-results}

### Enrolment calibration of the development profile (MEASURED) {#sec:results-enrolment}

@tbl:enrolment-stats summarises the calibration of profile `res` from its five real recordings (values from `templates/res/config.json`). The ten pairwise DTW distances span 0.7136-1.1847, with median 0.8519 and consistency score 81.43. The calibrated DTW threshold would be 1.2983, but the floor sets it to 2.0. Three of the five gesture-gate thresholds lie at their floors.

The wrist moves less than 0.1 palm lengths in every recording (@fig:wrist-trajectories), so the path distances (0.1259-0.2353) lie far below the path floor of 3.0. In a leave-one-out check, no anthropometric ratio of a held-out recording deviated by more than 4.9% from the mean of the other four (`notes/results/far_audit_2026-10-02.md`).

| Quantity | Value | Threshold stored | Set by |
|---|---|---|---|
| Pairwise DTW distance | 0.7136-1.1847 (median 0.8519) | 2.0 (calibrated 1.2983) | floor |
| Finger-state mismatch (G2) | max 0.1167 | 0.1967 | max + margin |
| Transition dissimilarity (G3) | all 0.0 | 0.10 | floor |
| Segment maximum mismatch (G4) | max 0.38 | 0.48 | max + margin |
| Wrist-path distance | 0.1259-0.2353 | 3.0 | floor |
| Anthropometric deviation (leave-one-out) | ≤ 4.9% per ratio | tolerance 0.12 | floor |
| Kinematic rhythm | – | tolerance 0.35; allowed dwell 24 frames | floor / max + 3 |

: Enrolment calibration of profile res (MEASURED; one user, five recordings). {#tbl:enrolment-stats}

### Synthetic benchmarks (SIMULATED) {#sec:results-benchmarks}

@tbl:bench-hand and @tbl:bench-multi report the acceptance rate of every cohort under every configuration of the two benchmarks, each with a 95% Clopper-Pearson interval [@clopper1934]. For the genuine cohort the acceptance rate is 100% − FRR. For each impostor cohort it is the false-acceptance rate *for that attack*; such per-attack rates correspond to the impostor attack presentation match rate of ISO/IEC 30107-3 [@iso30107-3]. @fig:cohort-acceptance shows the same data. Pooling attacks into one FAR is avoided, because the pooled value depends only on which attacks are included (@sec:discussion).

| Cohort (30 trials each) | Gesture gates only | + hand anatomy | + anatomy + kinematics |
|---|---|---|---|
| Genuine variations | 90.0% [73.5, 97.9] | 90.0% [73.5, 97.9] | 90.0% [73.5, 97.9] |
| Zero-effort (cohort gestures) | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] |
| Copied gesture, distinct hand | 20.0% [7.7, 38.6] | 20.0% [7.7, 38.6] | 20.0% [7.7, 38.6] |
| Copied gesture, similar hand | 100.0% [88.4, 100.0] | 100.0% [88.4, 100.0] | 100.0% [88.4, 100.0] |
| Copied gesture, jerky | 96.7% [82.8, 99.9] | 96.7% [82.8, 99.9] | 0.0% [0.0, 11.6] |

: Hand-only benchmark (`evaluate_biometric_security.py`, no face): acceptance with 95% Clopper-Pearson intervals (SIMULATED). {#tbl:bench-hand}

| Cohort (30 trials each) | Face cosine | Gesture only | Gesture + hand | Face only | Full system |
|---|---|---|---|---|---|
| Genuine | 0.64-0.84 | 93.3% [77.9, 99.2] | 93.3% [77.9, 99.2] | 100.0% [88.4, 100.0] | 93.3% [77.9, 99.2] |
| Zero-effort | -0.22-0.24 | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] |
| Copied gesture, distinct hand, stranger face | -0.15-0.17 | 33.3% [17.3, 52.8] | 33.3% [17.3, 52.8] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] |
| Copied gesture, similar hand, stranger face | -0.16-0.20 | 96.7% [82.8, 99.9] | 96.7% [82.8, 99.9] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] |
| Photo + copied gesture, distinct hand | 0.58-0.78 | 30.0% [14.7, 49.4] | 30.0% [14.7, 49.4] | 100.0% [88.4, 100.0] | 30.0% [14.7, 49.4] |
| Look-alike face + similar hand | 0.41-0.52 | 90.0% [73.5, 97.9] | 90.0% [73.5, 97.9] | 0.0% [0.0, 11.6] | 0.0% [0.0, 11.6] |

: Multimodal benchmark (`evaluate_multimodal_security.py`): acceptance with 95% Clopper-Pearson intervals (SIMULATED; face cosines are synthetic). {#tbl:bench-multi}

![Acceptance per cohort and configuration in the two synthetic benchmarks (SIMULATED, 30 trials per cohort, profile res, run 2026-10-02). For the genuine cohort the bar equals 100 − FRR; for each impostor cohort it is the attack-specific false-acceptance rate. Whiskers are 95% Clopper-Pearson intervals. Impostor gestures are derived from the enrolled templates, so the rates describe a perfect-replay attacker, not real-world performance.](../figures/fig_cohort_acceptance.png){#fig:cohort-acceptance width=15.8cm}

The main observations are:
1. **Zero-effort attempts.** The six cohort gestures were rejected in every configuration.
2. **Copied gestures with a similar hand.** These passed the gesture gates and both hand checks almost always (96.7-100%). Copied gestures with a hand rescaled by 20-35% passed in 20-33% of trials, and adding the anatomy check did not change either rate.
3. **Jerky imitations.** The kinematic check was the only hand check that changed any result: it rejected all 30, which had passed the gesture gates in 29 cases.
4. **The face check.** In the multimodal benchmark, the face stopped every attack whose face was a stranger or a look-alike, including the 27 look-alike attempts that passed every hand check.
5. **Photo attacks.** All nine false acceptances of the full system came from the photo-plus-copied-gesture cohort, whose synthetic face similarities (0.58-0.78) are above the face threshold by construction. Pooled over the 150 impostor trials, this would be 9/150 = 6.0% [2.8, 11.1]. That figure is not a meaningful security measure (@sec:discussion).
6. **Genuine acceptance.** The synthetic genuine variations were accepted in 90.0% and 93.3% of trials. Because they too are derived from the enrolment templates, this is an optimistic estimate.

### Sensitivity of the photo-attack acceptances (SIMULATED) {#sec:results-sensitivity}

To find out *why* the nine photo attacks were accepted, the 180 multimodal trials were replayed with every gate value recorded (`notes/results/far_audit_2026-10-02.md`). In all nine:
- the DTW distance was between 1.47 and 1.84, inside the floored threshold of 2.0 but above the calibrated value of 1.2983;
- the palm-width ratio deviated by 23-33%, yet the anatomy check passed under its mean-of-five and four-of-five rule.

The soft-consensus override was never used. @tbl:sensitivity shows how the acceptances change when either setting is varied on exactly the same trials.

| Variant (same 180 trials) | Genuine | Photo + copied gesture | Copied gesture, distinct hand (anatomy check only) |
|---|---|---|---|
| As implemented (θ = 2.0, current anatomy rule) | 28/30 | 9/30 | 14/30 pass anatomy |
| DTW threshold at its calibrated value 1.2983 | 28/30 | 0/30 | – |
| Anatomy: every ratio within 2.2 τ | 30/30 pass anatomy | 9/30 pass anatomy | 5/30 pass anatomy |
| Anatomy: every ratio within τ | 30/30 pass anatomy | 0/30 pass anatomy | 0/30 pass anatomy |

: Sensitivity of the synthetic results to the DTW floor and the anatomy rule (SIMULATED; `notes/results/far_audit/`). The anatomy rows are offline re-scoring of the recorded deviations. {#tbl:sensitivity}

Two changes each remove all nine acceptances without rejecting any synthetic genuine trial: using the calibrated DTW threshold, or requiring every anatomy ratio to lie within τ. Requiring every ratio within 2.2 τ removes four of the nine. However, the synthetic genuine trials vary much less than real repeated attempts. The same changes might therefore reject real genuine attempts, which is why no threshold was changed in the first semester.

### Real-world observations (user-reported) {#sec:results-observations}

Three informal observations by the team are recorded here for completeness, but they are not measurements:
- **Gesture-only imitation test.** Before the face stage was added, about ten people were taught the gesture by watching the user perform it and were asked to reproduce it, and none were accepted. Zero accepted out of about ten corresponds to a 95% interval of 0-30.8% [@clopper1934]. The attempts were not logged, so the date, code version and number of attempts per person are not available; the result is an informal observation only.
- **Three-user test.** After the biometric checks had been added, three users were enrolled. Each performed two genuine attempts, and five impostor attempts were made against each user's profile by people who had watched that user perform the gesture: 6 genuine and 15 impostor attempts in total. All 15 impostor attempts were rejected (0/15 accepted; 95% interval 0-21.8% [@clopper1934]). Four of the six genuine attempts were accepted and two were rejected (2/6 false rejections; 95% interval 4.3-77.7%); the reasons for the two rejections were not recorded. The registrations and attempts were not logged and the three profiles are not stored in the repository, so the test cannot be reproduced.
- **Photograph on a phone screen.** A photograph of the registered user shown on a phone screen was accepted by the face stage, which drew the green box of a verified face. This is consistent with the absence of liveness detection. The similarity score and the date were not recorded.

## Discussion {#sec:discussion}

**What the results show.** The implementation works as designed:
- the self-tests pass;
- the dashboard explains each decision with the failed condition;
- a real genuine attempt was accepted and a real wrong gesture rejected (@fig:screen-granted, @fig:screen-denied);
- the face tiers behaved as specified on a real second person (@fig:screen-face-alert).

Against synthetic attackers, the layers contribute unevenly:
- **Gesture gates:** reject zero-effort attempts completely.
- **Face anchor:** stops attackers with a stranger's or a look-alike's face.
- **Kinematics:** stops attackers who copy the gesture with hesitations.
- **Hand anatomy:** made no difference in either benchmark.

**Why the benchmark accepts some attacks.** The synthetic copied-gesture attacker is the genuine user's own recording with the hand geometry rescaled: a perfect replay of trajectory, timing and finger order. Three consequences follow:
- Such an attacker passes the gesture gates whenever the rescaling keeps the DTW distance inside the floored threshold.
- It always passes the kinematic check, because its movement is the user's.
- It passes the anatomy check whenever the rule's averaging hides one strongly deviating ratio.

The similar-hand generator also contains a defect: it inserts a pause and then adds noise that erases it, so its "hesitation" never reaches the kinematic check. All three effects are properties of the benchmark design or of permissive operating points, not of a coding error in the decision logic. The audit verified the counting, the gate logic and the face rejection individually (`notes/results/far_audit_2026-10-02.md`).

**Why a pooled FAR is not reported.** The pooled 6.0% arises entirely from one cohort. With more photo-style cohorts the same code would report about 30%; without that cohort, 0%. The figure measures the mix of synthetic attacks, not the system. Per-attack rates with intervals, as in @tbl:bench-multi, are the meaningful form; this follows the practice of reporting zero-effort and active impostors separately [@guerrasegura2021inair] and the attack-specific rates of ISO/IEC 30107-3 [@iso30107-3].

**Benchmark versus the informal real test.** About ten people imitating a gesture after watching the user perform it were all rejected, whereas the synthetic perfect-replay attacker succeeds in some cohorts. The two are not in conflict:
- **Different attacker.** Human imitators produce their own trajectory and timing, which the DTW, order and kinematic checks separate easily, while the synthetic attacker reproduces the user's exact motion.
- **No face or photo.** The informal test had neither.
- **Too few trials.** Zero accepted out of about ten is compatible with any true rate up to 30.8%.

Neither result establishes a real-world error rate.

**The informal three-user test.** Observers who had watched the gesture were rejected in all 15 attempts, which agrees with the ten-person test, but two of the six genuine attempts were rejected as well. With six attempts the false-rejection interval (4.3-77.7%) is far too wide to judge usability, and because the failure reasons were not recorded it cannot be said which check rejected the genuine users. It is nevertheless the first real indication that genuine users can be rejected, so logging attempts and measuring the false-rejection rate is a priority of the second semester.

**Comparison with existing systems.** Published systems report, among others:
- 81.17% GAR at 1% FAR with 8% of informed spoof attempts accepted (Leap Password [@chahar2015leap]);
- FAR 1.25% and FRR 3.62% (DTW-KNN [@shin2022dtwknn]);
- EERs of 0.25% and 1.20% against zero-effort and skilled impostors (in-air signatures [@guerrasegura2021inair]).

These were measured on tens to 150 real users with dedicated sensors. WaveLock has no comparable real-user measurement yet, so no numerical comparison is made. Qualitatively, WaveLock is the only one of these systems that runs on an ordinary webcam, verifies finger order and per-segment finger states in addition to the trajectory, and adds a face anchor, while sharing with Leap Password the idea of binding a gesture secret to hand geometry and timing.

**Limitations.** The first-semester results have these limitations, which set the second-semester work (@sec:future-directions):
- **Synthetic attacks.** All attack results are SIMULATED, from perturbations of one enrolled profile with assumed face similarities; real-world FAR and FRR are unknown.
- **Few real users.** Only one enrolment (profile `res`) is stored, the three-user test (2 of 6 genuine attempts rejected) was not logged, and genuine performance across days is unmeasured.
- **No liveness.** There is no liveness detection: a photograph or screen showing the user's face passes the face stage (observed with a phone screen), and a replayed video of the gesture is untested.
- **Thresholds at floors.** For the development profile, three of five gesture thresholds and the anatomy and kinematic tolerances sit at their floors, so the per-user calibration is largely inactive for a consistent user.
- **Lenient anatomy rule.** The rule tolerates one ratio deviating by 25-33%, and the soft-consensus override in `authenticate_with_details` relaxes it further when the face matches strongly, which is also what a photo attack produces.
- **Thumb excluded from G3; depth ignored.** The thumb is excluded from the transition-order gate, gestures without finger transitions receive no protection from it, and the wrist path ignores depth.
- **Benchmarks differ from the live pipeline.** They do not exercise the path gate or the smoothed kinematic profile, and the similar-hand generator loses its simulated pause.
- **Masks untested.** The face stage was not tested with masks or occlusion.

