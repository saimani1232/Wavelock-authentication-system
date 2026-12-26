# Semester-1 code review and semester-2 recommendations (2026-10-13)

Scope: all tracked code (gesture_auth.py, gesture_capture.py, gesture_compare.py, cohort_library.py, enroll_face.py, evaluate_*.py, test_wavelock.py, utils/*). No .py file was changed. Self-tests: 18/18 pass (`python test_wavelock.py`, system Python 3.12.4; the repo venv points at another machine's interpreter and does not start).

Probes: `probe_review.py` and `probe_p2b.py` in the session scratchpad. All probe numbers are SIMULATED (synthetic hands from test_wavelock.synth_raw, temporary templates directories). Earlier findings F1 to F5 in far_audit_2026-10-02.md still stand and are not repeated here.

## 1. New findings, confirmed by probe

| # | Severity | Finding | Where | Evidence (SIMULATED) |
|---|---|---|---|---|
| N1 | High (security) | **Face check fails open.** If face_embedding.npy is missing or has the wrong shape, `load_face_embedding` returns None. The profile is then treated as "face not enrolled" and the face stage is skipped, although config.json still says `face_enrolled: true`. | utils/face_auth.py:load_face_embedding; gesture_compare.py:load_user_profile | Registered with a face, then overwrote the embedding with a 64-value array: access was granted with zero camera frames given to the face check. |
| N2 | High (correctness) | **x and y are in different units.** MediaPipe x is a fraction of frame width and y a fraction of frame height (640x480, ratio 1.333). `normalize_spatial` does not correct for this, so lengths and angles change when the hand rotates in the image. This affects the anatomy ratios, the finger-extension angles (G2-G4) and the pose DTW. `extract_wrist_trajectory` already corrects it. | utils/normalize.py:normalize_spatial | Same synthetic hand rotated in the image plane: anatomy mean deviation 0.004 (0 deg), 0.076 (30), 0.134 (45, rejected, tol 0.12), 0.229 (90, rejected). With x multiplied by the frame aspect first: 0.003 at every angle. |
| N3 | Medium (security) | **Face majority counts only frames where a face was found.** If 1 of the 6 sampled frames has a face and it passes, the attempt passes. | utils/face_auth.py:verify_face_over_frames | 1/6 frames with a face gave match=True. |
| N4 | Medium | **Registration accepts an outlier after 3 retries**, and the outlier raises the DTW threshold because the cap is relative to the largest pairwise distance. | gesture_capture.py:main (max_retries_per_sample); gesture_compare.py:compute_threshold_details | Threshold 2.000 with a clean set, 2.826 (+41%) when one warped sample replaced a clean one. |
| N5 | Medium (calibration) | **Most thresholds of the 5 real profiles sit on hand-set clamps, not on calibrated values.** Wrist path = 3.0 floor for all 5; transition = 0.10 floor (3 users) or 0.40 cap (2 users); anatomy tolerance on a clamp for 3 of 5; DTW on the 2.0 floor for res. | config.json of lib, res, saimani, test, umesh (values only) | Read from config.json; extends audit F1. |

## 2. Further findings from reading the code (not probed)

Security
- No attempt limit or lockout; [T] retries without limit (gesture_auth.py:main).
- The dashboard and console show each gate's score: DTW, order %, segment %, anatomy %, jerk and fused score. Together with unlimited retries, this lets an observer adjust an imitation step by step (hill-climbing).
- The login screen prints every registered username (gesture_auth.py:main, `Registered users:`).
- Soft consensus combined with no liveness detection: a photo scoring cosine ≥ 0.70 also re-admits a borderline wrong hand (gesture_compare.py:authenticate_with_details).
- Templates, raw landmarks and the face embedding are plain .npy files (no encryption or template protection).
- Template aging recalibrates every threshold from the new set, so the profile can drift away from enrolment step by step. There is no anchor to the original enrolment, no log and no rollback (update_templates_if_high_confidence).

Method
- Kinematics are computed on wrist-centred frames (prepare_kinematic_sequence calls normalize_spatial), so whole-hand motion through the air does not enter rhythm, jerk or dwell.
- Recording uses a fixed 3 s window with no detection of gesture start and end. Idle frames at either end shift the peak phase and the segments.
- G2 and G4 compare frame i with frame i (no alignment); the DTW warping path is not reused, so tempo differences count as finger mismatches.
- DTW has no warping window and weighs all 63 coordinates equally.
- Hand side (left/right) from MediaPipe is not stored or checked.
- Face enrolment averages 5 consecutive frames (one pose, one lighting).
- The idle dashboard text "Weights: 40% Face | 35% Gesture | 25% Hand" describes `multimodal_fused_score`, which does not affect the decision. The "Fused Multi-Score" shown after an attempt is the gesture-only score S_macro.
- Logging in can write config.json (load_user_anthropometric_profile upgrades old profiles).

## 3. Semester-2 recommendations

Rule for every change: put it behind a method/version tag in config.json, the same way `KINEMATIC_METHOD_SMOOTHED` was added, keep the current pipeline as baseline "v1" for comparison, and recalibrate existing users from their stored raw recordings (all 5 profiles have them) instead of asking them to re-register.

Phase 0, weeks 1-2: fixes (each needs explicit authorisation, one small test each)
1. Fail closed when config says face_enrolled but the embedding cannot be loaded (N1).
2. Aspect-correct x before spatial normalisation, as a new pose method; recalibrate from raw (N2).
3. Require a face in most sampled frames, not only most detected frames (N3).
4. After 3 failed retries, restart registration instead of accepting the outlier (N4).
5. Attempt limit with back-off; show only granted/denied to the user, keep scores in a developer mode or a log.

Track A (core): real-user evaluation, as planned in far_audit §6
- Recording tool that saves raw landmarks and frames; offline replay through `gesture_auth.evaluate_attempt`.
- Several sessions on different days; attacks reported separately (zero-effort, informed observer, photo, screen replay, video replay).
- Report DET curves, EER and FAR at a fixed FRR with Clopper-Pearson 95% intervals; follow ISO/IEC 19795-1 practice.
- **Ablation study:** remove one layer at a time to measure what each one adds. This is the main research result.
- Fit the floors and clamps of N5 on a development split; test on held-out users.

Track B: presentation-attack detection
- Face: photo and screen replay. Evaluate as APCER/BPCER (ISO/IEC 30107-3).
- Gesture: replay video on a screen. A cheap test is a randomised challenge (for example a prompted starting finger or tempo) that a pre-recorded video cannot follow.

Track C: base-paper comparison and learned matching
- Implement the DTW-KNN baseline (shin2022dtwknn) on the team's own dataset, so "did we do better than the base paper" is answered on the same data.
- Optional: a learned sequence embedding (Siamese/triplet) compared with the rule-based gates.

Track D (optional): fusion and normalisation
- Replace the hard AND, or test it against score-level fusion (logistic regression on normalised gate scores).
- Use other enrolled users as the cohort (Z/T-norm) instead of the six synthetic cohort gestures.

Track E (optional): templates and aging
- Encrypt templates at rest (for example Windows DPAPI). Research option: a cancelable face template (random projection) and its effect on accuracy.
- Aging study across sessions, with aging on and off, anchored to the original enrolment.

References for sources not yet in papers_index.md (ISO/IEC 19795-1, 30107-3, 24745, PAD and cancelable-biometrics papers) must be verified and added before they are cited in the report.
