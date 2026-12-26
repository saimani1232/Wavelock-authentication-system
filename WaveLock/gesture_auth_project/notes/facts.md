# WaveLock: facts from the code

Every value below was read from the .py files on 2026-10-02 (line numbers refer to that state). Nothing here comes from docs/*.md. Where a value is checked against `templates/res/config.json`, that is stated.

Notation: θ = per-user DTW threshold; P90 = 90th percentile; MAD = median absolute deviation.

---

## A. Numeric constants and thresholds

### A1. gesture_compare.py (module constants)
| Name | Value | Line | Used for |
|---|---|---|---|
| `NUM_REGISTRATION_SAMPLES` | 5 | 58 | samples recorded at registration |
| `DEFAULT_THRESHOLD` | 5.0 | 63 | DTW θ fallback (no config / single sample) |
| `MIN_THRESHOLD` | 2.0 | 67 | floor for θ |
| `THRESHOLD_MULTIPLIER` | 1.5 | 70 | legacy cap = 1.5 × max pairwise DTW |
| `THRESHOLD_STD_FACTOR` | 2.0 | 76 | `statistical_threshold` (metadata only) |
| `THRESHOLD_PERCENTILE` | 90 | 77 | P90 of pairwise DTW |
| `THRESHOLD_SAFETY_MARGIN` | 1.15 | 78 | × P90 |
| `THRESHOLD_MAX_MARGIN` | 1.25 | 79 | cap = 1.25 × max pairwise DTW |
| `THRESHOLD_METHOD` | "statistical_v2" | 81 | defined, not used |
| `DEFAULT_FINGER_STATE_THRESHOLD` | 0.28 | 85 | Gate 2 fallback |
| `MIN_FINGER_STATE_THRESHOLD` | 0.12 | 86 | Gate 2 floor |
| `MAX_FINGER_STATE_THRESHOLD` | 0.30 | 87 | Gate 2 cap |
| `FINGER_STATE_MARGIN` | 0.08 | 88 | added to max genuine mismatch |
| `FINGER_EXTENDED_ANGLE_DEG` | 150.0 | 89 | finger counted extended if joint angle >= this |
| `FINGER_TIP_DISTANCE_MARGIN` | 1.02 | 90 | tip-to-wrist >= 1.02 × reference joint-to-wrist |
| `FINGER_JOINTS` | thumb (1,2,3,4), index (5,6,7,8), middle (9,10,11,12), ring (13,14,15,16), pinky (17,18,19,20) | 93-99 | MediaPipe landmark indices |
| `TRANSITION_SMOOTHING_WINDOW` | 5 | 105 | majority-vote window (frames) |
| `DEFAULT_TRANSITION_THRESHOLD` | 0.30 | 106 | Gate 3 fallback |
| `MIN_TRANSITION_THRESHOLD` | 0.10 | 107 | Gate 3 floor |
| `MAX_TRANSITION_THRESHOLD` | 0.40 | 108 | Gate 3 cap |
| `TRANSITION_MARGIN` | 0.08 | 109 | added to max genuine dissimilarity |
| `SEGMENT_COUNT` | 6 | 115 | temporal segments |
| `DEFAULT_SEGMENT_THRESHOLD` | 0.35 | 116 | Gate 4 fallback |
| `MIN_SEGMENT_THRESHOLD` | 0.12 | 117 | Gate 4 floor |
| `MAX_SEGMENT_THRESHOLD` | 0.50 | 118 | Gate 4 cap |
| `SEGMENT_MARGIN` | 0.10 | 119 | added to max genuine segment mismatch |
| `MAD_CONSISTENCY_CONSTANT` | 1.4826 | 124 | MAD → σ estimate |
| `ROBUST_STD_FACTOR` | 2.5 | 125 | robust θ = median + 2.5·σ_MAD |
| `THRESHOLD_METHOD_ROBUST` | "robust_statistical_v3" | 126 | method tag |
| `OUTLIER_REJECTION_FACTOR` | 1.4 | 130 | registration quality gate |
| `MIN_IMPOSTOR_DISTANCE_RATIO` | 1.5 | 134 | defined, not used (cohort check uses its own default 1.5) |
| `FUSION_WEIGHTS` | (0.45, 0.30, 0.25) | 138 | DTW, finger, segment |
| `FUSION_ACCEPTANCE_THRESHOLD` | 0.55 | 139 | minimum gesture fused score |
| `AGING_CONFIDENCE_RATIO` | 0.70 | 143 | aging requires DTW <= 0.70·θ |
| `AGING_MIN_FACE_CONFIDENCE` | 0.70 | 144 | mapped face confidence (comment: ≈ cosine 0.59) |
| `AGING_MIN_ANTHRO_CONFIDENCE` | 0.85 | 145 | |
| `AGING_MIN_KINEMATIC_CONFIDENCE` | 0.65 | 146 | |
| `SOFT_CONSENSUS_MIN_FACE_COSINE` | 0.70 | 150 | raw cosine |
| `SOFT_CONSENSUS_MIN_ANTHRO_CONFIDENCE` | 0.35 | 151 | |
| `SOFT_CONSENSUS_MIN_BIOMETRIC_SCORE` | 0.50 | 152 | |
| `MIN_TRAJECTORY_THRESHOLD` | 3.0 | 159 | floor for wrist-path θ (comment calls it a calibration knob to retune with real registrations) |
| `TRAJECTORY_METHOD` | "wrist_path_dtw_v1" | 160 | |
| `FACE_FAILURE_REASONS` | impostor_face_identity, lookalike_sibling_detected, no_face_detected, unstable_face_match | 164-169 | |
| `USERNAME_PATTERN` | `^[a-z0-9][a-z0-9_.-]{0,63}$` | 173 | plus "no `..`" (182) |

Inline values in gesture_compare.py:
| Value | Line | Meaning |
|---|---|---|
| 1e-8 | 293 | degenerate vector → angle 0 |
| 0.5 | 578 | majority vote: smoothed state = 1 if mean >= 0.5 |
| 1e-6 | 465 | median below this → consistency 100 |
| neutral anthro profile: baseline [0.55, 1.02, 0.80, 0.75, 0.50], std [0.03]×5, tolerance 0.15 | 1076-1078 | used only if no templates exist |
| neutral kinematic profile: binned velocity [0.1]×10, jerk 0.001, peak phase 0.5, tolerance 0.35 | 1114-1117 | used only if no templates exist |
| 0.60 / 0.40 | 1367 | biometric fused score weights (anthro, kin) |
| 0.60 / 0.40 | 1421 | multimodal score, no face enrolled (gesture, biometric) |
| 0.40 / 0.35 / 0.25 | 1425-1427 | multimodal score, face enrolled (face, gesture, biometric) |
| 2 | 1630 | trajectory gate calibrated only with >= 2 raw samples |
| 1.0 | 1172, 1624 | default frame aspect if none stored |
| float32 (128,) | 1701 | stored face embedding format |

### A2. utils/anthropometrics.py
| Name / value | Value | Line |
|---|---|---|
| `NUM_ANTHRO_FEATURES` | 5 | 19 |
| `MIN_ANTHRO_TOLERANCE` | 0.12 | 22 |
| `DEFAULT_ANTHRO_TOLERANCE` | 0.15 | 23 |
| `MAX_ANTHRO_TOLERANCE` | 0.25 | 24 |
| palm-length floor | 1e-6 | 35-36 |
| tolerance multiplier on max relative deviation | 1.6 | 97 |
| per-feature pass limit | 2.2 × tolerance | 125 |
| features required to pass | >= 4 of 5 | 126 |
| confidence denominator | 1.6 × tolerance | 129 |
| relative-deviation epsilon | 1e-6 | 93, 117 |

### A3. utils/kinematics.py
| Name / value | Value | Line |
|---|---|---|
| `FINGERTIP_INDICES` | [8, 12, 16, 20] (thumb tip 4 excluded) | 27 |
| `DEFAULT_KINEMATIC_TOLERANCE` | 0.35 | 30 |
| `KINEMATIC_METHOD_SMOOTHED` | "smoothed_raw_v2" | 36 |
| `SMOOTHING_WINDOW_FRACTION` | 0.15 (comment: tuned on synthetic jitter σ=0.003; retune on real data) | 44 |
| `SMOOTHING_POLYORDER` | 3 | 45 |
| target length | 60 | 48 |
| Savitzky-Golay window | max(5, int(0.15·N) forced odd), reduced to largest odd <= N | 74-76 |
| minimum velocity length for jerk | 3 | 119 |
| dwell stillness ratio | 0.20 × mean velocity | 129, 148 |
| minimum velocity length for dwell | 20 | 139 |
| dwell window | velocity indices 10 to 49 (`vel[10:50]`) | 147 |
| velocity bins | 10 | 182 |
| calibration tolerance | max(0.35, 1.6 × max rhythm deviation), capped 0.55 | 246-247 |
| max deviation fallback | 0.1 (if no signatures) | 245 |
| dwell allowance | max(5, max genuine dwell + 3); fallback dwell 2 | 250-251 |
| default baseline jerk / floor | 0.001 / 1e-6 | 287-289 |
| default live jerk | 0.001 | 290 |
| default peak phase | 0.5 | 294-295 |
| default allowed dwell | 6 | 300 |
| jerk limit | jerk_ratio <= 1.75 | 309 |
| phase limit | |Δ peak phase| <= 0.40 | 310 |
| rhythm confidence denominator | 1.25 × tolerance | 315 |
| jerk confidence slope | 0.75 | 316 |
| dwell confidence slope | 4.0 frames | 317 |
| kinematic confidence weights | 0.45 rhythm, 0.30 jerk, 0.25 dwell | 318 |

### A4. utils/face_auth.py
| Name / value | Value | Line |
|---|---|---|
| YuNet model file | `models/face_detection_yunet_2023mar.onnx` | 17 |
| SFace model file | `models/face_recognition_sface_2021dec.onnx` | 18 |
| `SFACE_PUBLIC_THRESHOLD` | 0.363 (defined, not used) | 24 |
| `SFACE_COSINE_THRESHOLD` | 0.530 (operational threshold) | 25 |
| `SFACE_LOOKALIKE_FLOOR` | 0.400 | 26 |
| `SFACE_L2_THRESHOLD` | 1.128 (defined, not used) | 27 |
| detector default input size | (320, 320), reset to frame size on each call | 35, 93 |
| YuNet score_threshold / nms_threshold / top_k | 0.70 / 0.30 / 5000 | 46-48 |
| backend / target | OpenCV DNN / CPU | 49-50, 70-71 |
| detection min_confidence | 0.70 | 76 |
| face selection | largest bounding-box area | 105 |
| aligned crop | done by `recognizer.alignCrop` (comment: 112×112) | 122-123 |
| genuine-zone upper anchor | 0.78 | 176 |
| `max_samples` frames per attempt | 6 | 191 |

### A5. gesture_capture.py
| Name | Value | Line |
|---|---|---|
| `RECORDING_DURATION_SEC` | 3 | 68 |
| `TARGET_FRAMES` | 60 | 69 |
| `MIN_RECORDED_FRAMES` | 10 | 70 |
| `DETECTION_CONFIDENCE` | 0.7 | 79 |
| `TRACKING_CONFIDENCE` | 0.5 | 80 |
| `max_num_hands` | 1 | 203 |
| `CAMERA_INDEX` | None (auto-detect) | 83 |
| `CAMERA_WIDTH` × `CAMERA_HEIGHT` | 640 × 480 | 84-85 |
| face frames per enrolment (`REQUIRED_FRAMES`) | 5 | 439 |
| `max_retries_per_sample` | 3 | 580 |
| quality gate active from | 2 accepted samples | 376 |
| cohort ratio printed as minimum | "1.50x" (hard-coded text) | 716 |

### A6. gesture_auth.py
| Name | Value | Line |
|---|---|---|
| `CANVAS_WIDTH` × `CANVAS_HEIGHT` | 980 × 560 | 51-52 |
| camera viewport | 640 × 480 at (15, 40) | 53-56 |
| `FACE_PREVIEW_INTERVAL_SEC` | 0.25 | 71 |
| face meter scale | cosine mapped from [-0.1, 0.8] to [0, 1] | 211-212 |
| face confidence passed when no face enrolled | 1.0 | 357 |

### A7. enroll_face.py
| Value | Line |
|---|---|
| 5 face frames, camera 640 × 480 | 44, 41 |

### A8. utils/normalize.py
| Value | Line | Meaning |
|---|---|---|
| 1e-6 | 53 | skip scaling if max wrist distance ~0 |
| 60 | 60, 113, 161 | default target length |
| 1e-6 → scale 1.0 | 196-197 | trajectory palm-length floor |

### A9. utils/camera_utils.py
| Value | Line | Meaning |
|---|---|---|
| OpenCV log level 1 (FATAL) | 21 | |
| CAP_DSHOW on Windows, else CAP_ANY | 26-28 | backend |
| PowerShell device query timeout | 5 s | 47 |
| `max_tested` cameras | 4 | 65, 120, 155 |
| probe brightness frames / sleep / READY level | 16 / 0.04 s / mean > 5.0 | 95-103 |
| `open_camera` defaults | 640 × 480, 18 warm-up frames | 194 |
| warm-up "ready" level | mean > 8.0 | 249 |

### A10. cohort_library.py (synthetic data)
| Item | Value | Line |
|---|---|---|
| MCP positions | thumb (0.25,-0.35,-0.05), index (0.10,-0.55,-0.02), middle (0.00,-0.58,-0.01), ring (-0.10,-0.55,-0.02), pinky (-0.20,-0.48,-0.04) | 29-35 |
| extended offsets | (0,-0.12,0), (0,-0.11,0), (0,-0.10,0) | 38-42 |
| curled offsets | (0,-0.04,0.06), (0,0.02,0.08), (0,0.04,0.06) | 44-48 |
| noise σ | 0.002 (seeds 42, 123, 77) | 98, 131, 147 |
| wave period | state flips every 15 frames | 142 |
| flutter seed | 999 | 151 |
| cohort size | 6 gestures × 60 frames | 168-192 |
| uniqueness `min_ratio` | 1.5 | 221 |

### A11. Evaluation scripts (SIMULATED)
evaluate_biometric_security.py:
| Item | Value | Line |
|---|---|---|
| `N_TRIALS` per cohort | 30 (5 cohorts = 150 trials, 120 impostor) | 356 |
| genuine: time-warp amplitude, noise σ, seed | ±0.08, 0.005, 42 | 101, 113, 91 |
| distinct hand: palm-width / finger-length / thumb scale choices | {0.70, 0.75, 1.25, 1.30} / {0.75, 0.80, 1.20, 1.30} / {0.80, 0.85, 1.15, 1.25}; noise 0.005; seed 101 | 149-151, 173, 128 |
| similar hand: uniform scales | [0.92,1.08] / [0.93,1.07] / [0.94,1.06]; pause start 15-35, length 6-11 frames; noise 0.005; seed 202 | 202-204, 222-223, 228 |
| jerky: scales | [0.88,1.12] / [0.90,1.10]; freeze 2-4 frames every 5th frame; skip-ahead every 8th; noise 0.007; seed 303 | 251-252, 269-275, 281 |
| zero-effort cohort | 6 cohort gestures repeated to 30 | 361 |
| face handling | `face_match=None`, `face_confidence=0.0` | 304-306 |

evaluate_multimodal_security.py:
| Item | Value | Line |
|---|---|---|
| `N_TRIALS` | 30 (6 cohorts = 180 trials, 150 impostor) | 41 |
| `GENUINE_COSINE` | (0.62, 0.85) | 46 |
| `PHOTO_COSINE` | (0.58, 0.78) | 47 |
| `LOOKALIKE_COSINE` | (0.41, 0.52) | 48 |
| strangers | random unit 128-D vectors | 51-53, 65-66 |
| seeds | master 2026; cohorts 5555, 6666, 7777, 9999, 8888 | 109, 118-133 |

### A12. test_wavelock.py pass criteria
| Criterion | Line |
|---|---|
| genuine acceptance >= 9 of 10 synthetic attempts | 146 |
| jerk ratio across 45/60/75/90-frame recordings < 1.75 | 241-242 |
| synthetic frame aspect 640/480 | 27 |

---

## B. Formulas actually implemented

### B1. Normalisation (`utils/normalize.py`)
- Spatial, per frame (`normalize_spatial`): p'_k = (p_k − p_0) / max_j ‖p_j − p_0‖ (no scaling if max <= 1e-6).
- Temporal (`normalize_temporal`): linear interpolation of the 63 features from N to 60 frames on t ∈ [0, 1].
- Wrist trajectory (`extract_wrist_trajectory`): x ← x · (w/h); w_t = wrist; s = median_t ‖p9 − p0‖; path = (w_t − mean(w)) / s; resampled linearly to 60. MediaPipe z of the wrist is ~0, so depth is not captured (docstring, lines 172-173).

### B2. DTW (`gesture_compare.py:compute_dtw_distance`)
Each frame flattened to 63 values (or 3 for trajectories); distance = `dtaidistance.dtw_ndim.distance(A, B)` with library defaults (no window or penalty arguments passed).

### B3. DTW threshold calibration (`gesture_compare.py:compute_threshold_details`)
From the 10 pairwise distances d of 5 samples:
- median m, MAD = median|d − m|, σ_MAD = 1.4826·MAD
- robust = m + 2.5·σ_MAD
- percentile = 1.15·P90(d)
- max_margin = 1.25·max(d); legacy = 1.5·max(d)
- **θ = max(min_threshold, min(max(robust, percentile), max_margin, legacy))** (lines 458-463); min_threshold = 2.0 for pose, 3.0 for wrist path.
- Note: legacy (1.5·max) can never be the minimum when max(d) > 0, because 1.25·max is smaller.
- Statistical threshold mean + 2.0·std is stored as metadata only.
- Consistency score = max(0, 100·(1 − σ_MAD/m)), or 100 if m <= 1e-6.
- No samples: θ = 5.0, method `default_single_sample`.
- Check against `templates/res/config.json`: robust 1.2473, percentile 1.2983, max_margin 1.4809 → candidate 1.2983 → floored to 2.0 = stored `threshold`; consistency 100·(1 − 0.1582/0.8519) = 81.43 = stored value.

### B4. Finger state (Gates 2 and 4) (`_is_finger_extended`, `extract_finger_state_sequence`)
- Index–pinky: angle at the PIP-side joint (lower) between base and tip; thumb: angle at landmark 3 between landmarks 1 and 4.
- Reference distance: ‖lower − wrist‖ (thumb: ‖upper − wrist‖).
- Extended ⇔ angle >= 150° AND ‖tip − wrist‖ >= 1.02 · reference.
- Gate 2 mismatch M_avg = mean over frames and 5 fingers of |s_a − s_b| for the first min(N_a, N_b) frames (frame-aligned, not DTW-aligned).
- Gate 2 threshold = min(0.30, max(0.12, max pairwise genuine M_avg + 0.08)); default 0.28.
- Gate 4: segment size = max(1, floor(n/6)) (= 10 for 60 frames); last segment takes the remainder; M_seg = max over segments of mean |s_a − s_b|. Threshold = min(0.50, max(0.12, max pairwise + 0.10)); default 0.35.
- Thumb IS included in Gates 2 and 4.
- Check against `templates/res/config.json`: 0.1167 + 0.08 = 0.1967 (finger), 0.38 + 0.10 = 0.48 (segment).

### B5. Transition order (Gate 3) (`extract_finger_transitions`, `compute_transition_dissimilarity`)
- Per-frame states smoothed by a centred 5-frame majority vote (>= 0.5).
- Transitions recorded for fingers 1-4 only (**thumb excluded**) as (finger, 'up'/'down') in frame order; consecutive identical entries removed.
- Dissimilarity = Levenshtein(T_a, T_b) / max(|T_a|, |T_b|), capped at 1.0; 0.0 if both lists are empty.
- Threshold = min(0.40, max(0.10, max pairwise + 0.08)); default 0.30.
- Consequence: a gesture with no finger transitions always gives 0.0 against another one with none, so Gate 3 cannot separate such gestures (registration only warns, `gesture_capture.py:main` lines 693-697).
- `templates/res/config.json`: all 10 pairwise transition dissimilarities are 0.0, so the stored threshold is the floor 0.10.

### B6. Gesture score fusion and macro decision (`authenticate_with_details`, lines 1328-1342)
For each stored template:
- S_dtw = max(0, 1 − DTW/θ) (0 if θ <= 0)
- S_finger = max(0, 1 − M_avg); S_seg = max(0, 1 − M_seg)
- **S_macro = 0.45·S_dtw + 0.30·S_finger + 0.25·S_seg**
- passes_gates = transition_ok AND DTW <= θ AND (M_avg <= θ_finger OR M_seg <= θ_seg) AND trajectory_ok AND S_macro >= 0.55
- trajectory_ok = True when the trajectory gate is inactive; active only when live trajectory, stored trajectories and trajectory threshold are all given and the counts match (lines 1298-1303).
- Best template: highest S_macro among passing templates; if none pass, the template with the smallest DTW (used for reporting).
- `macro_gates_passed` counts distance, finger, transition and segment passes of the best template (0-4); trajectory not counted (lines 1430-1435).

### B7. Hand anthropometrics (`utils/anthropometrics.py`)
Per frame, with palm length L = ‖p9 − p0‖ (floored at 1e-6):
- r1 palm aspect = ‖p17 − p5‖ / L
- r2 index diagonal = ‖p5 − p0‖ / L
- r3 pinky diagonal = ‖p17 − p0‖ / L
- r4 index length = ‖p8 − p5‖ / L
- r5 thumb-index span = ‖p5 − p2‖ / L

Signature = per-ratio median over all frames (computed on the pose-normalised gesture).
Calibration: baseline = mean of the template signatures; std stored; max_dev = max over templates and ratios of |s − b|/(b + 1e-6); **tolerance τ = min(0.25, max(0.12, 1.6·max_dev))**.
Comparison: δ_i = |live_i − b_i|/(b_i + 1e-6); **match ⇔ mean(δ) <= τ AND #{δ_i <= 2.2τ} >= 4**; **confidence = max(0, 1 − mean(δ)/(1.6τ))**.
Profiles whose `method` is not `metacarpal_invariant_v2` are recalibrated and rewritten on load (`gesture_compare.py:load_user_anthropometric_profile`).

### B8. Kinematics (`utils/kinematics.py`)
- Input (new profiles, method `smoothed_raw_v2`): raw landmarks → spatial normalisation per frame → Savitzky-Golay (window per A3, order 3) along time → cubic spline to 60 frames (`prepare_kinematic_sequence`). Legacy profiles (no `method`) use the 60-frame pose template directly.
- Velocity v_t = mean over fingertips {8, 12, 16, 20} of ‖Δp_t‖ (length 59 for 60 frames).
- Jerk J = mean |Δ²v| (second difference of the speed envelope; 0 if fewer than 3 velocity values).
- Dwell D = longest run of v_t < 0.20·mean(v) inside v[10:50] (0 if fewer than 20 velocity values; full length if mean(v) < 1e-6).
- Rhythm = 10 bins of v (last bin takes the remainder), normalised to sum 1.
- Peak phase = argmax(v) / (n − 1).
- Calibration: baseline rhythm = mean of bins; baseline jerk = mean J; baseline peak = mean phase; **τ_K = min(0.55, max(0.35, 1.6·max ‖rhythm_k − mean‖))**; **max_allowed_dwell = max(5, max D_k + 3)**.
- Comparison: rhythm distance R = ‖rhythm − baseline‖₂; jerk ratio ρ = J/J_base (J_base floored at 1e-6); phase shift Φ = |peak − peak_base|.
- **match ⇔ R <= τ_K AND ρ <= 1.75 AND Φ <= 0.40 AND D <= max_allowed_dwell**.
- Confidence: c_R = max(0, 1 − R/(1.25τ_K)); c_J = 1 if ρ <= 1, else max(0, 1 − (ρ − 1)/0.75); c_D = 1 if dwell ok, else max(0, 1 − (D − allowed)/4); **conf = clip(0.45c_R + 0.30c_J + 0.25c_D, 0, 1)**. Phase shift is not part of the confidence.

### B9. Face (`utils/face_auth.py`)
- Score s = SFace `match(..., FR_COSINE)` between enrolled and live embedding.
- **Tiers** (`classify_face_score`, θ_F = 0.530, floor 0.400):
  - s >= 0.530: match; conf = 0.60 + 0.40·clip((s − 0.530)/(0.78 − 0.530), 0, 1)
  - 0.400 <= s < 0.530: no match, reason `lookalike_sibling_detected`; conf = 0.35 + 0.15·(s − 0.400)/(0.530 − 0.400)
  - s < 0.400: no match, reason `impostor_face_identity`; conf = clip(0.35·max(0, s)/0.400, 0, 0.35)
- Mapped confidence 0.70 (aging guard) corresponds to s = 0.530 + 0.25·0.25 = 0.5925.
- **Per attempt** (`verify_face_over_frames`): up to 6 evenly spaced frames; only frames with a detected face count; match ⇔ median cosine >= 0.530 AND passes >= ceil(detected/2); reason `unstable_face_match` if the median passes but the majority does not; `no_face_detected` if no frame has a face. Frames are all frames captured during the 3 s recording, whether or not a hand was visible.
- Enrolment: mean of 5 embeddings, divided by its L2 norm (rejected if norm < 1e-8).

### B10. Identity decision (`authenticate_with_details`, lines 1365-1417)
- passes_biometric = anthro_match AND kin_match
- biometric score B = 0.60·anthro_conf + 0.40·kin_conf
- **Soft-consensus override** (lines 1372-1381): if NOT passes_biometric AND kin_match AND anthro_conf >= 0.35 AND face_match is True AND raw face cosine >= 0.70 AND B >= 0.50, then passes_biometric := True and `soft_consensus_used` = True. In effect a failed hand-anatomy check is overridden; a failed kinematic check never is. `impostor_hand_morphology` is then not added to the failure reasons (line 1390).
- face_ok = True if face_match is None, else face_match
- passes_multimodal = face_ok AND passes_biometric
- **granted = (at least one template passes_gates) AND passes_multimodal**
- Failure reason: joined with `_and_`; gate names (`distance`, `finger_state`+`segment_mismatch` when both fail, `transition_order`, `trajectory`, `low_confidence`) followed by identity reasons (face reason, `impostor_hand_morphology`, `impostor_kinematic_dynamics`).

### B11. face_match = None (legacy / no face enrolled)
- `gesture_auth.py:evaluate_attempt` passes face_match=None and face_confidence=1.0 when the profile has no `face_embedding.npy` (line 357).
- `verify_face` returns (True, 1.0, 1.0, None, None) if the enrolled embedding is None (lines 141-143).
- In `authenticate_with_details`: face is treated as passing (line 1384); soft consensus cannot fire (requires face_match is True); no face reason is added.
- Multimodal score: **S_multi = 0.60·S_macro + 0.40·B** (None) vs **S_multi = 0.40·face_conf + 0.35·S_macro + 0.25·B** (face enrolled) (lines 1419-1428). S_multi is returned in `details["multimodal_fused_score"]` and is **not** used in the grant decision.
- Aging: face_ok = True when face_match is None (line 1777).
- Evaluation: `evaluate_biometric_security.py` deliberately passes face_match=None.
- The backward-compatible `authenticate()` wrapper also never passes a face, so it always uses this path (not called anywhere).

### B12. Adaptive template aging (`update_templates_if_high_confidence`, called only after a grant)
Conditions, all required (lines 1777-1798):
1. face: None, or (match AND face_conf >= 0.70)
2. anthro_match AND anthro_conf >= 0.85
3. kin_match AND kin_conf >= 0.65
4. best DTW <= 0.70·θ
5. at least 2 stored templates
6. if the user has raw templates, the live raw recording must be supplied

Replacement: for each template, mean DTW to the other templates; the template with the largest mean ("worst") is chosen. It is replaced only if the live gesture's mean DTW to the other templates is smaller than the worst template's mean (lines 1802-1821). All thresholds and profiles are then recomputed with `build_profile_config`, merged into the existing config, `last_template_update` set, files written atomically (raw first, then pose, then config).

### B13. Registration quality gate (`gesture_capture.py:validate_sample_quality`)
For the 3rd sample onwards: a = mean DTW from new sample to accepted samples; m = median pairwise DTW among accepted samples; reject ⇔ a > 1.4·m (accepted if m < 1e-6). After 3 rejections the sample is accepted anyway.

### B14. Cohort uniqueness check (`cohort_library.py:validate_gesture_uniqueness`)
ratio = (min over cohort gestures of min DTW to any user sample) / (max intra-user pairwise DTW); unique ⇔ ratio >= 1.5 (∞ if intra max <= 1e-6). Only prints a warning.

### B15. Benchmark metrics (SIMULATED)
- FRR = (genuine trials − genuine accepts) / genuine trials
- FAR = impostor accepts / impostor trials (all impostor cohorts pooled)
- HTER = (FAR + FRR)/2
(`evaluate_biometric_security.py:main` lines 416-443; `evaluate_multimodal_security.py:main` lines 166-175)
- Synthetic face vector at cosine c: c·base + √(1 − c²)·u, u a random unit vector orthogonal to base (`embedding_at_cosine`).
- In both benchmarks the kinematic profile is recalibrated from the pose templates (legacy method) and the wrist-path gate is not exercised (`load_benchmark_user` docstring).

---

## C. Defined but unused (do not describe as active features)
`THRESHOLD_METHOD` ("statistical_v2"), `MIN_IMPOSTOR_DISTANCE_RATIO`, `SFACE_PUBLIC_THRESHOLD` (0.363), `SFACE_L2_THRESHOLD` (1.128), `load_user_face_profile`, `get_first_hand_landmarks`, `authenticate()` (wrapper), `statistical_threshold` (metadata only).
