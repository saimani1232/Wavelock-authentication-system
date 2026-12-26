# WaveLock: codebase map

All paths are relative to `gesture_auth_project/`. Built from the code on 2026-10-02.

---

## 1. Pipeline: camera frame to access decision (authentication)

```
gesture_auth.py:main
 ├─ gesture_compare.py:normalize_username / list_registered_users
 ├─ gesture_compare.py:load_user_profile ───────────► profile dict (Section 4)
 ├─ gesture_capture.py:setup_mediapipe (Hands, max 1 hand, det 0.7, track 0.5)
 ├─ gesture_capture.py:setup_camera → utils/camera_utils.py:open_camera (640x480, warm-up)
 └─ loop per frame:
     cap.read → cv2.flip(frame, 1) → clean copy kept
     ├─ MediaPipe hands.process(RGB) → utils/landmarks.py:is_hand_detected
     ├─ idle: every 0.25 s utils/face_auth.py:verify_face (display box only)
     ├─ [R] recording 3 s:
     │    clean frame appended every loop; landmarks (21,3) appended when a hand is visible
     └─ after 3 s → gesture_auth.py:evaluate_attempt(recorded_frames, clean_frames, w/h, profile)
          ├─ < 10 hand frames → DENIED "too_few_frames"
          ├─ raw = (N,21,3); pose = utils/normalize.py:normalize_gesture(raw, 60)
          ├─ face (if enrolled): utils/face_auth.py:verify_face_over_frames(clean_frames, emb)
          │    up to 6 evenly spaced frames → verify_face each → median cosine + majority
          │    → classify_face_score → match / confidence / reason
          ├─ trajectory (if profile has one): utils/normalize.py:extract_wrist_trajectory(raw, aspect, 60)
          ├─ kinematic input: utils/kinematics.py:prepare_kinematic_sequence(raw, 60)
          └─ gesture_compare.py:authenticate_with_details(...)
               ├─ anthropometrics: extract_gesture_anthropometric_signature(pose)
               │    → compare_anthropometric_signatures(live, baseline, tol)
               ├─ kinematics: extract_kinematic_signature(seq) → compare_kinematic_signatures
               ├─ per stored template i (5):
               │    DTW (compute_dtw_distance), finger mismatch, transition dissimilarity,
               │    segment max mismatch, [trajectory DTW]; fused score; passes_gates
               ├─ passes_biometric = anthro_match AND kin_match  (+ soft-consensus override)
               ├─ passes_multimodal = face_ok AND passes_biometric
               └─ granted = (any template passes_gates) AND passes_multimodal
     result shown (gesture_auth.py:build_dashboard, print_result)
     if granted → gesture_compare.py:update_templates_if_high_confidence → reload profile
```

Registration pipeline (gesture_capture.py:main): username → setup → `capture_face_enrollment_phase` (5 embeddings averaged, L2-normalised) → 5 x (`record_one_sample` → `normalize_gesture` → `validate_sample_quality`) → `compute_threshold_from_samples` and the per-gate `compute_*_threshold_details` (printed) → `extract_finger_transitions` entropy warning → `cohort_library.validate_gesture_uniqueness` warning → `gesture_compare.save_registration` (which recomputes everything through `build_profile_config`).

---

## 2. What each file does

| File | Role |
|---|---|
| `gesture_capture.py` | Registration CLI/UI: face stage, 5 gesture samples, quality gate, calibration print-out, cohort warning, save. Also provides `setup_mediapipe`, `setup_camera` and the recording constants imported by `gesture_auth.py`. |
| `gesture_auth.py` | Authentication CLI/UI: profile load, idle face preview, 3 s recording, `evaluate_attempt`, dashboard rendering, template aging trigger. |
| `gesture_compare.py` | Core engine: constants, username safety, atomic I/O, DTW and finger-state metrics, threshold calibration, template/profile loading, `authenticate_with_details`, `build_profile_config`, `save_registration`, adaptive aging, a standalone DTW comparison `main`. |
| `enroll_face.py` | Stand-alone face (re-)enrolment for an existing user. |
| `cohort_library.py` | Six synthetic "impostor" gestures and the gesture-uniqueness check. |
| `evaluate_biometric_security.py` | SIMULATED benchmark, gesture-only (face_match=None): 5 cohorts x 30 trials; reports FAR/FRR for macro, macro+anatomy, full. |
| `evaluate_multimodal_security.py` | SIMULATED benchmark with synthetic face vectors: 6 cohorts x 30 trials, 4 configurations. |
| `test_wavelock.py` | Camera-free self-tests on synthetic raw landmark sequences (18 test functions). |
| `utils/normalize.py` | Spatial (wrist origin, max-distance scaling) and temporal (linear resample to 60) normalisation; wrist trajectory extraction. |
| `utils/landmarks.py` | MediaPipe result → (21, 3) NumPy array. |
| `utils/anthropometrics.py` | Five hand ratios, profile calibration, comparison. |
| `utils/kinematics.py` | Raw-landmark smoothing/resampling, velocity, jerk, dwell, signature, calibration, comparison. |
| `utils/face_auth.py` | YuNet/SFace loading, detection, embedding, cosine scoring tiers, multi-frame verification, embedding save/load. |
| `utils/camera_utils.py` | Camera backend choice (DirectShow on Windows), enumeration, diagnostics, auto-selection, warm-up. |
| `utils/__init__.py` | Package marker (one comment line). |

---

## 3. Key functions

Format: **function(inputs) → outputs**. Calls: functions it invokes from this project.

### gesture_compare.py
| Function | Inputs → outputs | Calls |
|---|---|---|
| `is_valid_username(name)` | str → bool (regex `^[a-z0-9][a-z0-9_.-]{0,63}$`, no `..`) | – |
| `normalize_username(raw)` | str → canonical str or ValueError | `is_valid_username` |
| `_atomic_write_json(path, data)` / `_atomic_save_npy(path, array)` | temp file + `os.replace` | – |
| `_read_config(username, templates_dir)` | → dict; {} if missing; ValueError if corrupt | – |
| `compute_dtw_distance(a, b)` | (N,21,3) or (N,3), (M,…) → float; flattens per frame, `dtw_ndim.distance` | – |
| `_joint_angle_degrees(a, b, c)` | 3 points → angle at b in degrees (0 if degenerate) | – |
| `_is_finger_extended(frame, name, joints)` | (21,3) → bool | `_joint_angle_degrees` |
| `extract_finger_state_sequence(g)` | (N,21,3) → (N,5) 0/1 | `_is_finger_extended` |
| `compute_finger_state_mismatch(a, b)` | → float in [0,1] (frame-by-frame, first min(N,M) frames) | `extract_finger_state_sequence` |
| `compute_pairwise_distances(samples)` | list → list of DTW for all i<j | `compute_dtw_distance` |
| `compute_threshold_details(dists, min_threshold)` | list → dict (threshold + statistics) | – |
| `compute_finger_state_pairwise_mismatches` / `compute_finger_state_threshold_details(samples)` | → list / dict | `compute_finger_state_mismatch` |
| `smooth_finger_states(states, window=5)` | (N,5) → (N,5) majority vote | – |
| `extract_finger_transitions(g)` | (N,21,3) → list of (finger 1-4, 'up'/'down'), consecutive duplicates removed | `extract_finger_state_sequence`, `smooth_finger_states` |
| `_levenshtein_distance(a, b)` | sequences → int | – |
| `compute_transition_dissimilarity(a, b)` | → edit distance / longer length, capped 1.0; 0 if both empty | `extract_finger_transitions`, `_levenshtein_distance` |
| `compute_segment_max_mismatch(a, b, n_segments=6)` | → max per-segment mean mismatch | `extract_finger_state_sequence` |
| `compute_transition_pairwise_dissimilarities` / `compute_transition_threshold_details(samples)` | → list / dict | `compute_transition_dissimilarity` |
| `compute_segment_pairwise_mismatches` / `compute_segment_threshold_details(samples)` | → list / dict | `compute_segment_max_mismatch` |
| `compute_threshold_from_samples(samples)` | → (threshold, pairwise list) | `compute_pairwise_distances`, `compute_threshold_details` |
| `load_gesture_template(path)` | → (N,21,3) array; validates shape | – |
| `load_all_user_templates(username, dir)` | → list of arrays (`gesture_1..k.npy`, else legacy `gesture.npy`) | `load_gesture_template` |
| `load_user_threshold` | → config `threshold` or 5.0 | `_read_config` |
| `load_user_finger_state_threshold` / `load_user_transition_threshold` / `load_user_segment_threshold` | → config value, else recomputed from templates (>=2), else default | `_read_config`, `load_all_user_templates`, `compute_*_threshold_details` |
| `load_user_anthropometric_profile(username, templates, dir)` | → profile dict; recalibrates and rewrites config if method != `metacarpal_invariant_v2`; neutral default if no templates | `_read_config`, `load_all_user_templates`, `calibrate_anthropometric_profile`, `_atomic_write_json` |
| `load_user_kinematic_profile(username, templates, dir, raw)` | → cached profile, else calibrate (smoothed if raw), else default | `calibrate_kinematic_profile`, `prepare_kinematic_sequence` |
| `load_user_face_profile` | → (128,) or None (not called anywhere) | `load_face_embedding` |
| `load_user_raw_templates(username, n, dir)` | → list of raw arrays aligned with templates, or None if any missing/invalid | – |
| `load_user_profile(username, dir)` | → dict with all fields in Section 4 | all `load_*`, `extract_wrist_trajectory`, `load_face_embedding` |
| `_face_failure_reason(details)` | → known reason or `impostor_face_identity` | – |
| `authenticate_with_details(live, templates, threshold, fst, tt, st, anthro_prof, kin_prof, face_match, face_confidence, face_details, live_trajectory, stored_trajectories, trajectory_threshold, live_kinematic_sequence)` | → (granted, best_distance, best_index, details dict) | anthropometric and kinematic functions, all gate metrics, `_face_failure_reason` |
| `authenticate(...)` | backward-compatible 3-tuple wrapper (no face/biometric args; not called anywhere) | `authenticate_with_details` |
| `list_registered_users(dir)` | → sorted valid usernames with `gesture_1.npy` or `gesture.npy` | `is_valid_username` |
| `build_profile_config(samples, raw_samples, frame_aspect)` | → config dict (Section 5) | all calibrations, `extract_wrist_trajectory`, `compute_threshold_details(min_threshold=3.0)` |
| `save_registration(username, samples, ..., raw_samples, frame_aspect, face_embedding)` | writes staging dir `.<user>.partial`, swaps via `.<user>.old`; → user dir | `normalize_username`, `build_profile_config` |
| `set_face_enrolled_flag(username)` | refreshes `face_enrolled` | `_read_config`, `_atomic_write_json` |
| `update_templates_if_high_confidence(username, live, best_distance, threshold, templates, ..., live_raw)` | → dict of update details or None | `load_user_raw_templates`, `compute_dtw_distance`, `build_profile_config`, atomic writers |
| `main()` | prints per-user thresholds and first-sample cross-user DTW | loaders, `compute_dtw_distance` |

### gesture_capture.py
| Function | Inputs → outputs | Calls |
|---|---|---|
| `setup_mediapipe()` | → (hands, mp_hands, mp_drawing, styles) | – |
| `setup_camera(camera_index)` | → VideoCapture | `open_camera` |
| `record_one_sample(cap, hands, …, sample_num, total, username)` | → (pose (60,21,3), raw (N,21,3), w/h) or None | `is_hand_detected`, `extract_landmarks`, `normalize_gesture`, draw helpers |
| `validate_sample_quality(new, accepted)` | → (bool, message) | `compute_dtw_distance` |
| `capture_face_enrollment_phase(cap, username)` | → (128,) embedding, None (skip) or False (cancel) | `detect_primary_face`, `extract_face_embedding` |
| `main()` | registration flow | all of the above, calibration functions, cohort functions, `save_registration`, `_read_config` |
| `draw_*` helpers | OpenCV overlays | – |

### gesture_auth.py
| Function | Inputs → outputs | Calls |
|---|---|---|
| `build_dashboard(cam_frame, state, …)` | → 980x560 BGR canvas | `draw_card`, `draw_meter_bar` |
| `new_result()` | → empty result dict | – |
| `evaluate_attempt(recorded_frames, clean_frames, frame_aspect, profile)` | → result dict | `normalize_gesture`, `verify_face_over_frames`, `extract_wrist_trajectory`, `prepare_kinematic_sequence`, `authenticate_with_details` |
| `face_info_from_result`, `gesture_info_from_result`, `hand_info_from_result` | result → dashboard dicts | – |
| `print_result`, `print_profile_summary` | console output | – |
| `main()` | authentication loop | `load_user_profile`, `verify_face`, `evaluate_attempt`, `update_templates_if_high_confidence` |

### enroll_face.py
`enroll_face_interactive(username, camera_index)` → bool; captures 5 face embeddings, averages, L2-normalises, saves. Calls `open_camera`, `detect_primary_face`, `extract_face_embedding`, `save_face_embedding`, `set_face_enrolled_flag`. `main()` parses `--user/--camera/--list-cams`.

### cohort_library.py
| Function | Inputs → outputs |
|---|---|
| `_build_hand_frame(finger_states)` | dict → idealised (21,3) frame scaled to max distance 1 |
| `_make_static_gesture`, `_make_sequential_gesture`, `_make_wave_gesture`, `_make_flutter_gesture` | → (60,21,3) synthetic gestures (fixed seeds 42, 123, 77, 999) |
| `generate_cohort_library()` | → list of 6 gestures: open hand, fist, wave, sequential forward, sequential backward, random flutter |
| `compute_impostor_distances(user_samples, cohort, dtw_fn)` | → min DTW per cohort gesture |
| `validate_gesture_uniqueness(user_samples, cohort, intra_user_max, dtw_fn, min_ratio=1.5)` | → dict (is_unique, min_impostor_distance, impostor_distances, ratio, warning) |

### utils/normalize.py
| Function | Inputs → outputs |
|---|---|
| `normalize_spatial(frame)` | (21,3) → wrist at origin, divided by max wrist distance |
| `normalize_temporal(seq, target_length=60)` | (N,21,3) → (60,21,3) via linear `interp1d` (tile if N<2) |
| `normalize_gesture(seq, target_length=60)` | validate → spatial per frame → temporal |
| `extract_wrist_trajectory(raw, frame_aspect=1.0, target_length=60)` | raw (N,21,3) → (60,3) wrist path: x scaled by aspect, centred on mean, divided by median palm length |p9-p0| |

### utils/landmarks.py
`extract_landmarks(hand_landmarks)` → (21,3); `is_hand_detected(results)` → bool; `get_first_hand_landmarks(results)` (not called anywhere).

### utils/anthropometrics.py
`extract_frame_bone_ratios(frame)` → 5 ratios; `extract_gesture_anthropometric_signature(seq)` → per-feature median over frames; `calibrate_anthropometric_profile(templates)` → {baseline, std, tolerance, method}; `compare_anthropometric_signatures(live, baseline, tol)` → (match, confidence, details).

### utils/kinematics.py
`prepare_kinematic_sequence(raw, 60)` → spatially normalised, Savitzky-Golay smoothed, cubic-resampled (60,21,3); `extract_velocity_profile` → (N-1,) mean fingertip speed; `extract_jerk_metric` → mean |Δ²v|; `extract_mid_gesture_dwell` → longest still run in vel[10:50]; `extract_kinematic_signature` → dict; `calibrate_kinematic_profile(templates, method)` → profile; `compare_kinematic_signatures(live, profile, tol)` → (match, confidence, details).

### utils/face_auth.py
`get_face_detector(input_size)` / `get_face_recognizer()` (cached singletons); `detect_primary_face(frame, min_confidence=0.70)` → (row, bbox) largest face; `extract_face_embedding(frame, row)` → (128,) via `alignCrop` + `feature`; `verify_face(frame, emb, threshold=0.530)` → (match, cosine, conf, bbox, reason), returns (True, 1.0, 1.0, None, None) if emb is None; `classify_face_score(score, threshold)` → (match, conf, reason); `verify_face_over_frames(frames, emb, max_samples=6)` → dict; `save_face_embedding` (atomic, float32 (128,)); `load_face_embedding` → (128,) float32 or None.

### utils/camera_utils.py
`get_preferred_backend()` (CAP_DSHOW on Windows); `get_windows_camera_devices()` (PowerShell `Get-PnpDevice`); `list_available_cameras(max_tested=4)`; `print_camera_diagnostics()`; `detect_best_camera(preferred_index)` (prefers external index >0 that is READY); `open_camera(index, 640, 480, warmup_frames=18)` (exits the program if the camera cannot open).

### Evaluation scripts
- `evaluate_biometric_security.py`: `load_benchmark_user` (pose-only profile; kinematic profile recalibrated from pose templates with the legacy method; no trajectory gate); generators `generate_genuine_variations`, `generate_distinct_hand_impostors`, `generate_similar_hand_impostors`, `generate_jerky_kinematic_impostors`; `evaluate_trial` (face_match=None); `main` prints FAR/FRR/HTER.
- `evaluate_multimodal_security.py`: `random_unit_embedding`, `embedding_at_cosine`, `face_cohort`, `evaluate_multimodal_trial` (uses `classify_face_score` on dot product), `main`.

---

## 4. In-memory profile (`gesture_compare.py:load_user_profile`)

Keys: `username`, `templates` (list of (60,21,3)), `raw_templates` (list or None), `threshold`, `finger_state_threshold`, `transition_threshold`, `segment_threshold`, `anthropometric_profile`, `kinematic_profile`, `trajectory_threshold` (None unless raw templates and config value exist), `trajectory_templates` (list of (60,3) or None), `frame_aspect`, `face_embedding` ((128,) or None).

---

## 5. Data on disk

### 5.1 `templates/<user>/` layout (written by `save_registration`, `save_face_embedding`, aging)
| File | Content |
|---|---|
| `gesture_1.npy` … `gesture_5.npy` | pose-normalised templates, (60, 21, 3) float64 |
| `gesture_1_raw.npy` … `gesture_5_raw.npy` | raw MediaPipe landmarks as recorded, (N, 21, 3) float64 (new registrations only) |
| `face_embedding.npy` | (128,) float32, L2-normalised mean of 5 SFace embeddings (only if face enrolled) |
| `config.json` | thresholds and baselines (5.2) |
| `gesture.npy` | legacy single-sample format (read only) |

Hidden staging folders `.<user>.partial` and `.<user>.old` are used during save and ignored by `list_registered_users`. Temporary `.tmp_*` files are used by atomic writes.

### 5.2 `config.json` fields (from `build_profile_config`, plus `save_registration`/aging)
| Key | Meaning |
|---|---|
| `threshold` | DTW gate threshold θ (rounded 4 dp) |
| `num_samples` | number of templates |
| `threshold_method` | `robust_statistical_v3` (or `default_single_sample`) |
| `pairwise_distances` | the 10 intra-user DTW distances |
| `mean_pairwise_distance`, `std_pairwise_distance`, `median_pairwise_distance`, `percentile_pairwise_distance`, `max_pairwise_distance` | statistics of the above |
| `statistical_threshold`, `percentile_threshold`, `max_margin_threshold`, `legacy_threshold`, `robust_threshold` | candidate thresholds |
| `mad_pairwise_distance`, `robust_std`, `consistency_score` | MAD statistics and 0-100 consistency |
| `threshold_std_factor`, `robust_std_factor`, `threshold_percentile`, `threshold_safety_margin`, `threshold_max_margin`, `threshold_multiplier` | copies of constants |
| `finger_state_threshold`, `finger_state_method`, `finger_state_pairwise_mismatches`, `finger_state_mean_mismatch`, `finger_state_max_mismatch`, `finger_state_margin`, `finger_state_min_threshold`, `finger_state_max_threshold` | Gate 2 |
| `transition_threshold`, `transition_method`, `transition_pairwise_dissimilarities`, `transition_mean_dissimilarity`, `transition_max_dissimilarity`, `transition_margin` | Gate 3 |
| `segment_threshold`, `segment_method`, `segment_pairwise_max_mismatches`, `segment_mean_max_mismatch`, `segment_max_max_mismatch`, `segment_margin`, `segment_count` | Gate 4 |
| `anthropometric_profile` | {`baseline` [5], `std` [5], `tolerance`, `method`: `metacarpal_invariant_v2`} |
| `kinematic_profile` | {`baseline_binned_velocity` [10], `baseline_jerk`, `baseline_peak_phase`, `max_allowed_dwell`, `tolerance`, optional `method`: `smoothed_raw_v2`} |
| `frame_aspect` | width/height (raw registrations only) |
| `trajectory_threshold`, `trajectory_method` (`wrist_path_dtw_v1`), `trajectory_pairwise_distances` | wrist-path gate (raw registrations with >= 2 samples) |
| `face_enrolled` | bool |
| `last_template_update` | 1-based index of the template replaced by aging (only after aging) |

Example on disk: `templates/res/config.json` contains all keys above except `last_template_update`.

### 5.3 Models
`models/face_detection_yunet_2023mar.onnx` (232,589 bytes) and `models/face_recognition_sface_2021dec.onnx` (38,696,353 bytes), paths fixed in `utils/face_auth.py`.
