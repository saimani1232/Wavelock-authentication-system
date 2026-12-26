# WaveLock: project summary

Source of truth: the .py files (read in full on 2026-10-02). Statements marked **(per docs)** come from docs/*.md or README.md and describe stated purpose or claims only; they are not proof of behaviour. Code citations use `file.py:function_name`.

---

## 1. What the system is

WaveLock is a desktop, webcam-based user authentication program written in Python. A user registers by (optionally) enrolling their face and then performing a self-chosen hand gesture five times in front of a webcam. To log in, the user performs the same gesture once (3 s recording); the program grants or denies access by combining:

1. **Face verification** (OpenCV YuNet detector + SFace 128-D recogniser, cosine similarity), optional per user (`utils/face_auth.py`).
2. **Gesture matching** ("macro gates") on 21 MediaPipe hand landmarks, normalised to 60 frames: DTW distance, per-frame finger-state mismatch, finger-transition order (edit distance), worst-segment finger mismatch, and a wrist-path DTW gate for users registered with raw landmarks (`gesture_compare.py:authenticate_with_details`).
3. **Hand anthropometrics**: five palm/finger length ratios compared with a calibrated baseline (`utils/anthropometrics.py`).
4. **Kinematics**: fingertip velocity rhythm, jerk ratio, peak-velocity phase and mid-gesture pause length compared with a calibrated baseline (`utils/kinematics.py`).

The final decision is **conjunctive** (all required checks must pass), with one exception, the soft-consensus override (Section 6). A weighted "multimodal fused score" is computed but is **not** used in the grant decision (Section 6).

It is a single-machine prototype: no network, no database, no encryption of stored templates; profiles are plain `.npy`/`.json` files under `templates/<user>/`.

## 2. The problem it addresses

**(per docs)** README/PROJECT_GUIDE.md frame three weaknesses:
- passwords/PINs can be observed (shoulder surfing), logged or brute-forced;
- stand-alone 2-D face recognition can be fooled by printed photos, replays and look-alike relatives;
- stand-alone gesture passwords can be copied by an observer.

The stated aim is to bind "who you are" (face, hand geometry), "what you know" (the secret gesture/finger order) and "how you move" (kinematics) so that an observer who copies the gesture is still rejected.

**(per docs)** MULTIMODAL_WALKTHROUGH.md says the face layer was added in response to a review-panel question about twins/similar hands, quoting a 63% FAR for similar hands under hand biometrics alone (synthetic benchmark, earlier version).

## 3. Threat model (attacks the project claims to resist)

| Attack | Claimed defence (per docs) | What the code actually does |
|---|---|---|
| Zero-effort impostor (random gesture) | macro gates | DTW / finger / transition / segment / path gates (`gesture_compare.py:authenticate_with_details`). Tested only with 6 synthetic cohort gestures (`cohort_library.py`). |
| Shoulder-surfer copying the gesture with own hand | hand anthropometrics + kinematics | 5-ratio check and kinematic check (`utils/anthropometrics.py:compare_anthropometric_signatures`, `utils/kinematics.py:compare_kinematic_signatures`). Evaluated only on synthetic perturbations of the enrolled templates. |
| Hesitant / jerky imitation | jerk ratio <= 1.75, dwell limit | Implemented (`utils/kinematics.py:compare_kinematic_signatures`). |
| Similar hand (sibling) | face anchor | Face must match when enrolled (conjunctive rule). |
| Sibling look-alike face | threshold raised to 0.530, look-alike band 0.400-0.530 | Implemented as score tiers (`utils/face_auth.py:classify_face_score`). The sibling/spectacles test result (cosine 0.53, "75%") is **per docs only**; no code or data records it. |
| 2-D printed photo of the user | conjunction with hand biometrics | No liveness/anti-spoofing detection exists in the code. A photo that passes the face check is stopped only if the hand checks fail (stated explicitly in `evaluate_multimodal_security.py` docstring). |
| Template poisoning via adaptive updates | confidence guards on aging | Implemented (`gesture_compare.py:update_templates_if_high_confidence`). |
| Wrong finger order | transition-order hard gate | Implemented; thumb excluded (`gesture_compare.py:extract_finger_transitions`). |

Not addressed in code: replay of recorded video, deep-fake faces, liveness, masks (untested), template theft (files are unencrypted), brute-force rate limiting (no attempt counter or lockout).

## 4. User workflow

### 4.1 Registration: `python gesture_capture.py [user] [--camera N]` (`gesture_capture.py:main`)
1. Username is normalised (lower case, spaces to `_`, safe characters only) (`gesture_compare.py:normalize_username`). Re-registering an existing user asks for confirmation.
2. MediaPipe Hands (1 hand) and the camera (640x480 requested) are opened.
3. **Face stage** (`gesture_capture.py:capture_face_enrollment_phase`): user presses SPACE/F; 5 face embeddings are captured, averaged and L2-normalised. S skips (gesture-only, "legacy" mode); Q cancels. The embedding is held in memory until the final save.
4. **Gesture stage**: 5 samples. For each, user presses R; landmarks are recorded for 3 s (only frames where a hand is detected). Fewer than 10 hand frames means automatic retry. Each sample is pose-normalised to (60, 21, 3); the raw (N, 21, 3) recording and frame aspect ratio are kept (`gesture_capture.py:record_one_sample`).
5. **Quality gate** from the 3rd sample on: a sample whose mean DTW to accepted samples exceeds 1.4 x the median inter-sample DTW is rejected; after 3 rejections it is accepted anyway (`gesture_capture.py:validate_sample_quality`, `main`).
6. Thresholds are calibrated and printed; warnings are printed (not enforced) if no finger ever changes state, or if the gesture is within 1.5x of a synthetic cohort gesture (`cohort_library.py:validate_gesture_uniqueness`).
7. Everything is saved atomically via a staging folder (`gesture_compare.py:save_registration`).

Separate face (re-)enrolment for an existing user: `python enroll_face.py --user NAME` (`enroll_face.py:enroll_face_interactive`).

### 4.2 Authentication: `python gesture_auth.py [user] [--camera N]` (`gesture_auth.py:main`)
1. User chooses a registered username; the full profile is loaded (`gesture_compare.py:load_user_profile`).
2. Idle mode: a live face check runs every 0.25 s and draws a coloured box (display only, not the decision).
3. User presses R; for 3 s every camera frame is stored (clean copy for face) and hand landmarks are stored when a hand is visible.
4. `gesture_auth.py:evaluate_attempt` runs the decision: face over up to 6 evenly sampled frames (median cosine + majority vote), then `authenticate_with_details`.
5. The result screen shows GRANTED/DENIED, per-gate values and a failure reason. T retries, Q quits.
6. If granted, adaptive template aging may replace one template (`gesture_compare.py:update_templates_if_high_confidence`) and the profile is reloaded.

## 5. Implemented vs only claimed in the docs

| Item | Status |
|---|---|
| Face + gesture + anthropometrics + kinematics conjunctive decision | Implemented |
| Wrist-path (trajectory) gate | Implemented, only for profiles with `gesture_N_raw.npy` and `trajectory_threshold` |
| "Stage 4 score fusion 40/35/25 fuses into a unified grant decision" (per docs) | **Not as described.** `multimodal_fused_score` is computed and returned in `details` only; the grant is a conjunction of booleans. The UI prints the 40/35/25 text as a label (`gesture_auth.py:build_dashboard`) and shows the gesture `fused_score`, not the multimodal score, as "Fused Multi-Score". |
| "Sequential cascade with early exit after face" (per docs) | **Not implemented.** All checks are computed for every attempt; face failure only affects the final boolean and the reason string. |
| "Dimensionless jerk J_dim" (per docs) | **Not implemented.** Code uses mean absolute jerk of the fingertip-speed envelope, as a ratio to the user's baseline (`utils/kinematics.py:extract_jerk_metric`). |
| Transition example "... Thumb Up" (per docs) | Thumb transitions are excluded in code. |
| Aging "updates the oldest template" (per docs) | Code replaces the template with the largest mean DTW to the other templates, not the oldest. |
| Liveness / anti-photo detection | Not implemented (stated in `evaluate_multimodal_security.py` docstring). |
| "640x480 @ 30 FPS" (per docs) | Width/height requested in code; FPS is never set. |
| "Fast 3-second face enrollment" (per docs) | Code captures 5 detected-face frames; no time limit. |
| Real-world sibling test (cosine 0.53) and 180-trial benchmark table (FAR 0.0%) (per docs) | No measured data in the repository. Benchmarks in code are **SIMULATED** (synthetic perturbations and synthetic face vectors); PROJECT_GUIDE.md itself notes the table came from an earlier benchmark version. |
| Cohort uniqueness check | Implemented as a warning only; registration is not blocked. |
| Unit/self tests | `test_wavelock.py` (camera-free, synthetic gestures). |

## 6. Two decision paths the report must describe honestly

- **Soft-consensus override** (`gesture_compare.py:authenticate_with_details`): if anthropometrics fail but kinematics pass, anthropometric confidence >= 0.35, face matched, **raw** face cosine >= 0.70, and `0.60*anthro_conf + 0.40*kin_conf >= 0.50`, the hand-anatomy failure is overridden.
- **face_match=None legacy path**: if no face is enrolled, `face_match` is None, face is treated as passing (`face_ok = True`), the face cannot trigger soft consensus, the multimodal score uses `0.60*gesture + 0.40*biometric`, and aging skips the face check.

## 7. Stack

- Python (requirements.txt says 3.9-3.12; system here 3.12.4). See notes/library_versions.md.
- MediaPipe Hands 0.10.21 (`mp.solutions.hands`, 21 landmarks, max 1 hand, detection 0.7, tracking 0.5).
- OpenCV 4.11.0.86: camera I/O (DirectShow on Windows), UI drawing, YuNet `face_detection_yunet_2023mar.onnx` and SFace `face_recognition_sface_2021dec.onnx` in `models/`.
- NumPy, SciPy (`interp1d`, `CubicSpline`, `savgol_filter`), dtaidistance (`dtw_ndim.distance`).
- Storage: NumPy `.npy` and JSON under `templates/`.
- UI: OpenCV windows (`cv2.imshow`), keyboard control; 980x560 dashboard during authentication.

## 8. Repository state observed

- One enrolled profile on disk: `templates/res/` (5 pose templates, 5 raw recordings, face embedding, config.json with `face_enrolled: true`). Its DTW threshold (2.0) and trajectory threshold (3.0) equal the code floors `MIN_THRESHOLD` and `MIN_TRAJECTORY_THRESHOLD`.
- `models/` contains both ONNX files.
- `gesture_auth_project/venv` belongs to another machine and is not usable here.
