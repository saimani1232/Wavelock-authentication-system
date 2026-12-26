# Discrepancies: code vs docs (code wins)

Logged 2026-10-02 while building notes/facts.md. "Docs" = docs/*.md and README.md.

| # | Docs say | Code does | Where |
|---|---|---|---|
| 1 | Stage 4 "fuses Face 40%, Gesture 35%, Hand 25% into a unified grant decision" | `multimodal_fused_score` is computed and returned only; the grant is a boolean conjunction | `gesture_compare.py:authenticate_with_details` |
| 2 | Sequential cascade with "early-exit guard: if not verified, instant abort" after the face stage | All checks run on every attempt; face only enters the final AND and the reason string | `gesture_compare.py:authenticate_with_details`, `gesture_auth.py:evaluate_attempt` |
| 3 | "Dimensionless jerk J_dim" | Mean absolute second difference of the fingertip speed envelope, as a ratio to the user's baseline | `utils/kinematics.py:extract_jerk_metric`, `compare_kinematic_signatures` |
| 4 | Transition example "Index Up → Pinky Up → Thumb Up" | Thumb transitions are excluded (fingers 1-4 only) | `gesture_compare.py:extract_finger_transitions` |
| 5 | Aging "updates the oldest stored gesture template" | Replaces the template with the largest mean DTW to the other templates | `gesture_compare.py:update_templates_if_high_confidence` |
| 6 | Webcam "640x480 @ 30 FPS" | Width and height requested; FPS never set | `utils/camera_utils.py:open_camera` |
| 7 | `enroll_face.py` "fast 3-second face enrollment" | Captures 5 frames with a detected face; no timing | `enroll_face.py:enroll_face_interactive` |
| 8 | Dashboard shows "Weights: 40% Face \| 35% Gesture \| 25% Hand" and "Fused Multi-Score" | The displayed "Fused Multi-Score" is the gesture-only `fused_score`; the weights text is a static label | `gesture_auth.py:build_dashboard`, `main` |
| 9 | `verify_face` docstring: "threshold: cosine similarity match threshold (default 0.363)" | Default is `SFACE_COSINE_THRESHOLD` = 0.530 | `utils/face_auth.py:verify_face` (in-code docstring vs code) |
| 10 | `extract_face_embedding` docstring: "normalized on unit sphere" | Returns the raw SFace feature, flattened; only the enrolment mean is L2-normalised | `utils/face_auth.py:extract_face_embedding` (docstring vs code) |
| 11 | Benchmark table: FAR 0.0%, FRR 16.7%, 180 trials (README/PROJECT_GUIDE/MULTIMODAL_WALKTHROUGH) | Produced by an earlier benchmark version (PROJECT_GUIDE itself says so); current scripts are synthetic. Re-run 2026-10-02 on res: full multimodal FAR 6.0%, FRR 6.7% (SIMULATED; notes/results/benchmarks_2026-10-02.md) | `evaluate_multimodal_security.py` |
| 12 | Sibling test "cosine 0.53 / 75% match" as real-world result | No code, data or log records it | (per docs only) |
| 13 | Aging guard "face ≥ 70%, hand ≥ 85%, jerk ≥ 65%" (MULTIMODAL_WALKTHROUGH) | 0.65 is the kinematic confidence (rhythm, jerk and dwell combined), not a jerk value | `gesture_compare.py:update_templates_if_high_confidence` |
| 14 | `requirements.txt` pins numpy < 2 | Installed numpy 2.3.5 | notes/library_versions.md |
| 15 | Comments cite "C270 webcam" jitter (σ 0.003-0.005) as empirical | No measurement in repo; value is a synthetic-benchmark assumption | `evaluate_biometric_security.py` docstring and line 112 |
| 16 | Registration status text "Sample 1/5 — Press [R] to record" | Rendered as "Sample 1/5 ??? Press [R] to record": `cv2.putText` cannot draw the non-ASCII "—" (visible in screen_registration.png) | `gesture_capture.py:record_one_sample` status strings |
| 17 | Dashboard "Captured Frames: N / 60" suggests 60 is a limit | N is the raw number of hand frames (86 and 89 in the screenshots); 60 is only the length after temporal normalisation | `gesture_auth.py:build_dashboard` |
| 18 | Dashboard "Fused Multi-Score" (screenshots: 64.4%, 17.6%) | Shows the gesture-only `fused_score` $S_{macro}$, not the multimodal score (same as #8, now confirmed on real screens) | `gesture_auth.py:main` → `result_info["fused_score"]` |
