# Methodology {#sec:ch-methodology}

This chapter first describes two existing designs. The first is WaveLock as it stood at the end of the first semester, which is the starting point of this work. The second is the pair of simpler gesture-matching methods from the literature that were re-implemented as baselines. The chapter then presents the architecture, the design changes and the complete sign-in flow of the second semester. Every rule and constant is taken from the code at commit `e8bf108` and cited as `file.py:function` or by the name of the constant.

## Design / Methodology 1 of Existing Work {#sec:existing-1-s2}

The existing system that the second semester builds on is the WaveLock design submitted at the end of the first semester (@fig:s1-architecture). It consisted of a registration program (`gesture_capture.py`), an authentication program (`gesture_auth.py`), a face enrolment tool (`enroll_face.py`) and a shared matching library (`gesture_compare.py` with the modules in `utils/`), all running in OpenCV windows on one computer.

![Architecture of WaveLock at the end of the first semester (reproduced from the semester-1 report). Access is granted only if at least one template passes every gesture gate and the anatomy, kinematic and face checks all pass.](../figures_s2/fig_s1_architecture.png){#fig:s1-architecture width=15.8cm}

**Matching.** One 3 s recording is checked in four ways:

- **Gesture gates.** Gate G1 compares the pose sequence with each of the five templates by multi-dimensional DTW. Gates G2 and G4 compare the per-frame finger states and the worst of six temporal segments. Gate G3 compares the order of finger transitions by edit distance. A wrist-path gate compares the path of the hand.
- **Hand anthropometrics.** Five bone-length ratios of the palm plate are compared with the enrolment mean.
- **Kinematics.** The rhythm, jerk, peak phase and pauses of the movement are compared with the enrolment.
- **Face.** The face is compared with the enrolled SFace embedding over six sampled frames, with look-alike tiers.

Thresholds are calibrated per user from the five enrolment samples with robust statistics, subject to floors (`MIN_THRESHOLD` = 2.0 for DTW, `MIN_TRAJECTORY_THRESHOLD` = 3.0 for the wrist path).

**Decision.** `gesture_compare.py:authenticate_with_details` grants access when at least one template passes all gesture gates and the fused gesture score reaches 0.55, and when the anatomy, kinematic and face checks all pass. The one exception is the soft-consensus override. A failed anatomy check is overridden when the face matches with a raw cosine of at least 0.70, the kinematic check passes and the combined hand score $0.60\,c_A + 0.40\,c_K$ is at least 0.50, where $c_A$ and $c_K$ are the anatomy and kinematic confidences. After an accepted attempt with high confidence in every layer, guarded template aging may replace the most distant template.

**Weaknesses.** The semester-1 evaluation and a code review at the start of the second semester (`notes/results/code_review_2026-10-13.md`) identified the following weaknesses of this design:

1. **No liveness.** The face stage accepted a photograph shown on a phone screen (informal observation), and replayed video was untested.
2. **Fail-open face check (N1).** A missing or damaged `face_embedding.npy` silently turned the profile into a gesture-only profile.
3. **Lenient face rule (N3).** A face found in one of the six sampled frames could be enough to pass.
4. **Forced acceptance at registration (N4).** After three rejected retries, an inconsistent sample was accepted "to avoid blocking", which in a test loosened the DTW threshold from 2.00 to 2.83.
5. **Mixed units in the pose (N2).** $x$ and $y$ were normalised in different units, so ratios and angles changed with in-plane rotation of the hand.
6. **No attempt limit and visible scores.** An attacker could try without limit, and the per-gate scores shown after every attempt could guide an imitation.
7. **Weak account control.** Re-registering a username or replacing its face required only a confirmation.
8. **Plain storage and unbounded aging.** Templates were plain NumPy files. Aging could in principle drift through many small updates, and every sign-in rewrote `config.json`.
9. **Timing sensitivity.** The frame-by-frame checks failed when a gesture started at a different moment of the window than at enrolment. This was found only during the second semester (@sec:trim).

These weaknesses define most of the design work described in @sec:proposed-design-s2.

## Design / Methodology 2 of Existing Work {#sec:existing-2-s2}

To show what each layer of WaveLock adds, two simpler gesture-authentication designs from the literature were re-implemented and run on exactly the same trials as WaveLock (`evaluate_real_recordings.py`).

**DTW only (AirAuth-style).** AirAuth accepts an attempt when the DTW distance between the attempt's trajectory and the enrolled template falls below a threshold [@aumi2014airauth]. The re-implementation keeps WaveLock's pre-processing and its per-user DTW threshold $\theta$, including the 2.0 floor, and accepts an attempt when

$$
\min_{i} D_{\mathrm{DTW}}(A, T_i) \le \theta
$$ {#eq:dtw-only}

where $A$ is the normalised attempt and $T_i$ the $i$-th template of the claimed user (`evaluate_real_recordings.py:run_trial`, field `dtw_only`). It differs from the original in sensor (webcam landmarks instead of depth-camera points), in the number of templates (four or five instead of one) and in the threshold rule. It therefore isolates the contribution of WaveLock's gates and identity checks beyond gate G1.

**DTW-KNN (Shin et al.).** Shin et al. authenticated users with a DTW-based k-nearest-neighbour classifier [@shin2022dtwknn]. In the re-implementation, every stored recording of every user is pose-normalised and placed in one gallery labelled by its owner (`evaluate_real_recordings.py:dtw_knn`). For a trial, the $k = 3$ gallery entries nearest to the probe by DTW are found, excluding the probe recording itself. The claim is accepted when the majority label among them is the claimed user. Unlike the original, which selected 246 Leap Motion features, the re-implementation uses WaveLock's 63 landmark coordinates.

@tbl:s2-baselines compares the three decision rules. DTW-KNN is a closed-set method: it needs every enrolled user's recordings in one gallery, and an impostor who is not enrolled is not represented in it. In the cross-user trials of this report, each zero-effort impostor is an enrolled user. Their own recordings are therefore in the gallery and attract the nearest neighbours, which favours rejection. The baseline's impostor results are thus optimistic for an open-set login.

| Property | DTW only | DTW-KNN | WaveLock (full gesture decision) |
|---|---|---|---|
| Data used at decision time | the claimed user's templates | the recordings of all enrolled users | the claimed user's profile |
| Decision | nearest-template DTW within the user's threshold | majority of the 3 nearest gallery recordings is the claimed user | all gesture gates, fused score, anatomy and kinematics (and the face when enrolled) |
| Threshold | per user, floor 2.0 | none | per user and per gate |
| Open set (unknown impostors) | yes | no | yes |

: Decision rules compared on the same trials (`evaluate_real_recordings.py`). {#tbl:s2-baselines}

## Proposed Architecture {#sec:architecture-s2}

The second semester kept the semester-1 decision code as the single core and placed three front ends around it (@fig:s2-system-overview in Chapter 1):

- **Desktop programs.** `gesture_capture.py`, `gesture_auth.py` and `enroll_face.py` in OpenCV windows, extended with the liveness challenge, the attempt limit and the owner check.
- **Local web application.** `web_app.py` starts a web server on the same computer. One camera thread runs MediaPipe and YuNet in Python, and the browser shows the pages of `web/` (@sec:web-app).
- **On-device mobile application.** A progressive web application runs the same Python modules in the phone's browser with Pyodide (@fig:s2-mobile-app, @sec:mobile-app).

The design rule for all three is that no front end re-implements any part of the decision. The web service calls `gesture_auth.py:evaluate_attempt`, `gesture_capture.py:collect_gesture_samples`, `gesture_compare.py:save_registration`, `update_templates_if_high_confidence` and the functions of `utils/attempt_limit.py` (module docstring of `web_backend/service.py`). The mobile core calls the same functions inside the browser (module docstring of `mobile/py/mobile_core.py`). A change to a rule therefore changes all three front ends at once, and the evaluation of the core applies to all of them. The front ends differ only in how the camera frames and landmarks are produced, which is why the hand models and frame rates are not identical on the phone (@tbl:s2-mobile-runtime).

![The on-device mobile application. The pages of the web application call a local service instead of a server; the decision code runs unchanged in Pyodide in a web worker; hand landmarks come from MediaPipe Tasks Vision and the face models run in ONNX Runtime Web; profiles are kept in the browser's IndexedDB on the phone (`mobile/README.md`).](../figures_s2/fig_s2_mobile_app.png){#fig:s2-mobile-app width=15.8cm}

@tbl:s2-modules lists the modules that the second semester added or changed in the core.

| Module | Source file | Responsibility | New or changed |
|---|---|---|---|
| Liveness challenge | `utils/liveness.py` | random two-step challenge, finger count with thumb, yaw proxy, timing constants | new |
| Attempt limit | `utils/attempt_limit.py` | failure counter, doubling lockout, attempt log, owner verification window | new |
| Encryption at rest | `utils/secure_store.py` | DPAPI encryption and decryption of profile arrays | new |
| Profile migration | `migrate_profiles.py` | rebuild profiles with the aspect method or the trim; set the check level; encrypt or decrypt | new |
| Matching library | `gesture_compare.py` | fail-closed profile loading, temporal trim, check level, anchored aging, encrypted saving | changed |
| Face verification | `utils/face_auth.py` | majority rule over sampled frames, spaced and consistent face enrolment, shared face decision | changed |
| Registration | `gesture_capture.py` | no forced acceptance, restarts, owner check, check level and pose method options | changed |
| Authentication | `gesture_auth.py` | liveness before recording, start-when-ready, attempt limit, hidden scores | changed |
| Web application | `web_app.py`, `web_backend/camera.py`, `server.py`, `service.py`, `web/` | local server, camera thread, workflows, pages | new |
| Mobile application | `mobile/py/mobile_core.py`, `mobile/py/shims/`, `mobile/src/`, `mobile/build.py` | Python core in the browser, stand-ins, pages, build | new |
| Evaluation | `evaluate_real_recordings.py`; `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` | leave-one-out evaluation and baselines; corrected synthetic benchmarks | new; changed |

: Modules added or changed in the second semester. {#tbl:s2-modules}
