# Figures list

Generated 2026-10-02 by `report/scripts/make_figures.py`. Rebuild everything with `python report/scripts/make_figures.py` from `gesture_auth_project/`, or one figure with e.g. `... make_figures.py dtw`. Output goes to `report/figures/`.

**Format, all files:** PNG, 300 dpi, 15.8 cm wide (under the 16 cm limit; placeholders 12 cm), Times New Roman, smallest text 6.6 pt at print size. Each file was rendered and inspected for overlapping labels.

**Colours:** face = blue `#2a78d6`, gesture = orange `#eb6834`, hand biometrics = aqua `#1baf7a`, fourth series = yellow `#eda100`. These were validated as a categorical set on white paper with the dataviz palette validator. Two of them are below 3:1 contrast, so every bar carries a printed value and series 2-4 also carry hatching (readable in greyscale). Green, amber and red are used only for accept / warning / reject zones, always with a text label.

**Diagrams** are drawn with matplotlib because Graphviz is not installed (notes/todo_for_me.md).

**Data sources:**
- Thresholds, weights and constants: notes/facts.md.
- Benchmark counts: notes/results/benchmarks_2026-10-02.md.
- Curves: computed by the project's own functions from enrolled profile `templates/res`, loaded locally and never printed. No project file was modified, and the SHA-256 hashes of templates/res were identical before and after.

**Captions** are written without numbers; figure numbers are generated at build time. "MEASURED" for profile `res` holds only once you confirm it is a real person's registration (todo_for_me.md).

## Created

Used so far in chapter text: #2 (04d_complete_flowchart.md); #4, #5, #7 (04b_gesture_gates.md).

| # | File | Referenced in | Caption | Source / label |
|---|---|---|---|---|
| 1 | `fig_architecture.png` | 4.3 Proposed Architecture | System architecture of WaveLock. Colours mark the three modalities (face, gesture, hand biometrics); dashed arrows show reads from and writes to the user profile. Access is granted only if at least one template passes every gesture gate and the anatomy, kinematic and face checks all pass (`gesture_compare.py:authenticate_with_details`). | codebase_map.md, facts.md |
| 2 | `fig_end_to_end_flowchart.png` | 4.5 Proposed Complete Flowchart (also cited from 3.2 for the registration lane) | End-to-end flow of registration (`gesture_capture.py`) and authentication (`gesture_auth.py`), including the registration quality gate, the denial paths and the template-aging guards. | codebase_map.md §1, facts.md B10-B13 |
| 3 | `fig_normalisation_steps.png` | 3.2 Methods of Data Processing and Pre-processing | Pre-processing of enrolment recording 1 of profile res. (a) Raw MediaPipe landmarks of the middle frame in image coordinates. (b) The same frame after spatial normalisation: wrist at the origin, maximum wrist distance scaled to 1. (c) Middle-fingertip y-coordinate of the 45 recorded frames, resampled to 60 frames by linear interpolation. | `utils/normalize.py`; res raw recording 1 (MEASURED*) |
| 4 | `fig_dtw_alignment.png` | 4.4.2 Gate 1: DTW and threshold calibration | Dynamic time warping between enrolment samples 1 and 2 of profile res. (a) Frame correspondences of the warping path, computed on all 63 coordinates and drawn on the middle-fingertip y-coordinate (sample 2 shifted vertically). (b) Local Euclidean cost matrix with the warping path. The distance, 1.1847, equals the stored pairwise value in config.json. The user's threshold θ = 2.0 is the `MIN_THRESHOLD` floor. | `dtaidistance.dtw_ndim`; config.json (assert in script) (MEASURED*) |
| 5 | `fig_finger_state_timeline.png` | 4.4.3 Gates 2 and 4 (also cited in 4.4.4 Gate 3) | Finger states of the five enrolment samples of profile res after 5-frame majority smoothing, as used by the transition-order gate (G3); gates G2 and G4 compare the unsmoothed per-frame states. Dashed lines mark the six segments of gate G4. Every sample yields the same 7 transitions of fingers 1-4 (the thumb is excluded from G3). | `gesture_compare.py:extract_finger_state_sequence`, `smooth_finger_states`, `extract_finger_transitions` (MEASURED*) |
| 6 | `fig_face_score_zones.png` | 4.4.1 Face anchor | Mapping from SFace cosine similarity to face decision and confidence (`utils/face_auth.py:classify_face_score`). Below 0.400: stranger zone, rejected. 0.400 to 0.530: look-alike zone, rejected. From 0.530: match zone, accepted; mapped confidence reaches 1.0 at 0.78. Also marked: the soft-consensus minimum raw cosine (0.70) and the template-aging guard (confidence 0.70, cosine ≈ 0.59). | facts.md A4, B9 |
| 7 | `fig_score_fusion_weights.png` | 4.4.6 Gesture score fusion (also cited in 4.4.9) | Weights of the four fused scores, coloured by modality. Only the gesture score $S_{macro}$ (≥ 0.55 per template) and the hand-biometric score B (≥ 0.50, soft consensus only) enter decisions; the two multimodal scores are computed and reported but do not affect the grant. | facts.md A1, B6, B10, B11 |
| 8 | `fig_velocity_profile.png` | 4.4.8 Kinematics | Mean fingertip speed of enrolment sample 1 of profile res (genuine, MEASURED*) and of a benchmark "jerky" impostor generated from the same sample (SIMULATED: `evaluate_biometric_security.generate_jerky_kinematic_impostors`, seed 303, which also rescales the hand and inserts frame freezes). Both are scored with the kinematic profile calibrated from the pose templates, as in the benchmark. The impostor's jerk ratio of 2.01 exceeds the 1.75 limit and fails the kinematic check; the genuine sample's ratio is 0.87. | `utils/kinematics.py`; values printed by the script |
| 9 | `fig_cohort_acceptance.png` | 5.3 Quantitative Results (discussed in 5.4) | Acceptance per cohort and configuration in the two synthetic benchmarks (SIMULATED, 30 trials per cohort, profile res, run 2026-10-02). For the genuine cohort the bar equals 100 − FRR; for each impostor cohort it is the attack-specific false-acceptance rate. Whiskers are 95% Clopper-Pearson intervals. Impostor gestures are derived from the enrolled templates, so the rates describe a perfect-replay attacker, not real-world performance (Section 5.4). | notes/results/benchmarks_2026-10-02.md (SIMULATED) |

## Real screenshots (supplied by the team 2026-10-02, used as-is)

The team supplied the four screenshots by overwriting the placeholder files. They were moved unchanged to `report/figures/screenshots/` (SHA-256 identical before and after) and the placeholder files no longer exist; with that folder non-empty, `make_figures.py` will not write placeholders again. They are raster screen captures of about 1,210 px width (registration 1,734 px), so at 15.8 cm they print at roughly 190 dpi (registration about 280 dpi). They are not upscaled.

| File | Referenced in | Draft caption (to confirm, see todo_for_me.md) | What the image shows |
|---|---|---|---|
| `screenshots/screen_registration.png` | 5.2 Qualitative Results | Registration (`gesture_capture.py`): face enrolment confirmation (left) and the first gesture sample with MediaPipe hand landmarks (right). | user "mani"; status bar shows "???" for "—" (discrepancies.md #16) |
| `screenshots/screen_granted.png` | 5.2 | Authentication dashboard after a genuine attempt on profile res: face verified (cosine 0.74), DTW 1.43, all four macro gates passed, anatomy and kinematics passed, ACCESS GRANTED. | "Fused Multi-Score 64.4%" is $S_{macro}$ (discrepancies.md #18) |
| `screenshots/screen_denied.png` | 5.2 | Authentication dashboard after a rejected attempt on profile res: face verified (cosine 0.76) but DTW 8.86, 0 of 4 macro gates passed and the anatomy check failed, ACCESS DENIED. | reason text truncated by the UI to 26 characters |
| `screenshots/screen_face_alert.png` | 5.2 (also 4.4 face anchor) | Idle-mode face preview: a second person scores cosine 0.42 against profile res, inside the 0.400-0.530 look-alike zone (amber alert). | second person: consent needed (todo_for_me.md) |

Numbers in these captions are read from the screenshots themselves (MEASURED, single attempts).

## Batch 2 (report/scripts/make_figures_batch2.py, 2026-10-02)

| File | Referenced in | Source / label |
|---|---|---|
| `fig_landmark_map.png` | 3.1.1 Hand landmark data | idealised hand from `cohort_library._build_hand_frame` (schematic) |
| `fig_cohort_gestures.png` | 3.1.3 Synthetic data | `cohort_library.generate_cohort_library` + G2 finger-state rule (SIMULATED) |
| `fig_wrist_trajectories.png` | 3.2.3 Wrist trajectory | res raw recordings via `extract_wrist_trajectory` (MEASURED*); shows the wrist moves < 0.1 palm lengths |
| `fig_kinematic_smoothing.png` | 3.2.4 Kinematic sequence | res raw recording 1: raw vs linear vs Savitzky-Golay + cubic (MEASURED*) |
| `fig_hand_ratios.png` | 4.4.11 Hand anthropometrics | schematic hand with the five ratio segments |

All figures are now placed in the Word master except `fig_cohort_acceptance.png` (Chapter 5, pending) and the four screenshots (Chapter 5.2, pending). `fig_dtw_calibration`, `fig_finger_angle_geometry`, `fig_aging_flowchart` and `fig_dashboard_render` were dropped: the text covers them (calibration numbers in text and table; aging in the end-to-end flowchart; real screenshots replace the dashboard render).

**Update (session 5, 2026-10-02):** all figures are placed, including `fig_cohort_acceptance.png` (5.3) and the four screenshots (5.2). Batch 3 (`report/scripts/make_figures_batch3.py`) added `fig_wavelock_concept.png` (1.1), `fig_survey_taxonomy.png` (2.1), `fig_existing_method_1.png` (4.1, AirAuth, drawn from Aumi and Kratz 2014) and `fig_existing_method_2.png` (4.2, Leap Password, drawn from Chahar et al. 2015). The table below is historical.

## Planned but not yet created (notes/report_plan.md) - historical

| Planned file | Section | Status |
|---|---|---|
| `fig_wavelock_concept.png` | 1.1 | later (Chapter 1 session) |
| `fig_survey_taxonomy.png` | 2.1 | after papers_index.md |
| `fig_existing_method_1.png`, `fig_existing_method_2.png` | 4.1, 4.2 | after papers_index.md |
| `fig_landmark_map.png`, `fig_cohort_gestures.png` | 3.1 | next figure batch |
| `fig_wrist_trajectories.png`, `fig_kinematic_smoothing.png` | 3.2 | next figure batch |
| `fig_dtw_calibration.png` | 4.4.2 | next figure batch |
| `fig_finger_angle_geometry.png`, `fig_hand_ratios.png` | 4.4.3, 4.4.7 | next figure batch |
| `fig_aging_flowchart.png` | 4.4.10 | next figure batch (may be dropped: aging is in the end-to-end flowchart) |
| `fig_dashboard_render.png` | 4.4.12 | next figure batch, or replaced by your screenshots |

\* MEASURED only after you confirm `templates/res` is a real registration.
