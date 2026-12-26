## Proposed Design / Methodology {#sec:proposed-design-s2}

The gesture gates, the anatomy and kinematic checks, the face tiers, the fusion weights and the calibration rules of the first semester are unchanged (`MIN_THRESHOLD` 2.0, `MIN_TRAJECTORY_THRESHOLD` 3.0, `FUSION_WEIGHTS` (0.45, 0.30, 0.25), `FUSION_ACCEPTANCE_THRESHOLD` 0.55, soft consensus 0.70 / 0.35 / 0.50, `OUTLIER_REJECTION_FACTOR` 1.4). Eleven alternatives to parts of the matcher were tested on the stored recordings, and none was adopted (@sec:results-variants). This section describes what was added around the matcher. @fig:s2-decision-logic summarises the decision rule as it stands, including the two changes that touch it: the fail-closed face check and the check level.

![Decision rule of WaveLock after the second semester (`gesture_compare.py:authenticate_with_details`). A: the gesture gates per stored template. B: the identity checks, including the documented soft-consensus exception. C: the final conjunction. The kinematic check is left out of the decision for profiles with the Relaxed check level.](../figures_s2/fig_s2_decision_logic.png){#fig:s2-decision-logic width=15.8cm}

### Fail-closed face check and majority face rule {#sec:face-fail-closed}

**Fail-closed loading (N1).** `gesture_compare.py:load_user_profile` now refuses to load a profile whose face was enrolled but whose embedding is missing or unreadable. This applies when `config.json` has `face_enrolled` set or a `face_embedding.npy` file exists that cannot be loaded. The error message tells the user to re-enrol the face. A damaged face file therefore blocks the sign-in instead of silently removing the face check. Unknown values of `check_level` and `temporal_trim` are refused in the same way (`check_level_of`, `matching_recording`).

**Majority rule (N3).** The face check of an attempt samples six frames spread evenly over the recording (`utils/face_auth.py:verify_face_over_frames`, `face_sample_indices`). The decision on these samples is made by `decide_face_over_samples`. With $n$ sampled frames, $n_F$ of them containing a face and $\tilde s$ the median cosine similarity over those faces, the face check passes only if

$$
n_F \ge \left\lceil \tfrac{n}{2} \right\rceil, \qquad
\#\{\, j : \text{frame } j \text{ matches} \,\} \ge \left\lceil \tfrac{n}{2} \right\rceil, \qquad
\tilde s \ge 0.530
$$ {#eq:face-majority}

where 0.530 is `SFACE_COSINE_THRESHOLD`. A recording with no face fails with `no_face_detected`. One with faces in fewer than half the frames fails with `insufficient_face_frames`. One whose median passes but whose individual frames mostly fail is reported as `unstable_face_match`. The decision function was separated from the OpenCV calls so that the mobile application, which computes the cosines in JavaScript, uses exactly the same rule.

### Registration safeguards {#sec:registration-s2}

@fig:s2-registration-flow shows registration after the second semester.

![Registration after the second semester: owner check for an existing username, optional face enrolment from five spaced frames of one person, five gesture samples through the quality gate with restarts instead of forced acceptance, calibration, and saving of the complete profile at the end (`gesture_capture.py`, `utils/face_auth.py`, `gesture_compare.py:save_registration`).](../figures_s2/fig_s2_registration_flow.png){#fig:s2-registration-flow width=15.8cm}

**No forced acceptance (N4).** `gesture_capture.py:collect_gesture_samples` gives every sample up to three attempts (`MAX_RETRIES_PER_SAMPLE`) through the quality gate of the first semester. If a sample is still rejected, it is never accepted. Instead the whole set of samples is recorded again, up to two times (`MAX_REGISTRATION_RESTARTS`). After the second restart, registration stops, any existing profile of that name is kept unchanged, and the user is advised to practise the gesture. The same function is used by the web and mobile registration pages.

**Spaced and consistent face enrolment.** The face is enrolled from five frames at least 0.35 s apart, which must show the same person (@sec:face-enrolment-s2).

**Owner check.** Re-registering an existing username, or enrolling or replacing its face, is allowed only within 600 s of a granted sign-in of that user (`utils/attempt_limit.py:verified_recently`, `OWNER_VERIFICATION_SEC`). A successful change uses up the verification (`consume_verification`), so each sign-in allows one change, and any failed attempt clears it. The check applies in `gesture_capture.py`, `enroll_face.py` and the web and mobile pages. A new username can still be registered by anyone who can use the computer, which the web documentation states as a known limit.

**Options at registration.** The user may choose the check level (@sec:check-level) and the pose method (@sec:pose-method). New profiles always get the temporal trim (@sec:trim).

### Liveness challenge {#sec:liveness}

The liveness challenge is a presentation-attack countermeasure of the challenge-response kind [@ramachandra2017]. Before the gesture is recorded, the user must react to an instruction chosen at random at the moment of sign-in, which a printed photograph or a video recorded in advance cannot do. `utils/liveness.py:new_challenge` draws the challenge with the operating system's random number generator (`random.SystemRandom`). It has two steps, which must both be completed within `CHALLENGE_TIMEOUT_SEC` = 12 s (@tbl:s2-challenge).

| Step | Instruction | Passed when | Constants |
|---|---|---|---|
| 1 | "Show $N$ fingers", $N$ drawn from 1 to 4 | the finger count (index to little finger by the straight-finger rule, thumb by @eq:thumb-reach) equals $N$ continuously for 0.6 s; five fingers never pass a request for four | `HOLD_SEC` 0.6, `THUMB_OUT_MIN` 0.40, `EXTENDED_ANGLE_DEG` 150 |
| 2, face enrolled | "Turn your head toward the arrow", left or right at random | after two frontal baseline samples, the yaw proxy of @eq:yaw-proxy changes by at least 0.10 in the requested direction in two consecutive face samples | `BASELINE_SAMPLES` 2, `HEAD_TURN_MIN` 0.10, `HEAD_HOLD_SAMPLES` 2 |
| 2, no face enrolled | a second finger count, different from the first | as step 1 | as step 1 |

: Steps of the liveness challenge (`utils/liveness.py`). {#tbl:s2-challenge}

**Binding to the enrolled face.** A video of someone else could answer the instructions while a photograph of the user is held up for the face check. To prevent this, the face seen during the challenge must be the enrolled face. While the challenge runs, the frame with the most frontal face (smallest $|\psi|$) is kept. When the challenge is passed, this frame is verified against the enrolled embedding. The challenge fails with `liveness_no_face` if no face was seen and with `liveness_face_mismatch` if the face does not match (`gesture_auth.py:main`, `web_backend/service.py`). The most frontal frame is used because SFace scores turned faces low. An earlier version took the last frame, at the end of the head turn, and rejected the owner in a live test; this was corrected (notes/results/semester2/README.md).

**Start when ready.** After a passed challenge, the user starts the gesture recording with R, the space bar or a button within `RECORD_READY_WINDOW_SEC` = 20 s, just as at registration. The gesture therefore starts at the same moment of the 3 s window as the enrolment samples. If the recording is not started in time, the attempt is cancelled and not counted as a failure. In the web and mobile applications, the recording waits up to `HAND_WAIT_AFTER_CHALLENGE_SEC` = 3.0 s for the hand to be in view. A failed challenge counts as a failed attempt for the attempt limit (@sec:attempt-limit). @fig:ui-liveness shows the challenge in the web application.

![The liveness challenge on the Sign in page of the web application, recorded with the SIMULATED camera of the test suite (drawn face, synthetic hand). (a) Step 1 of 2: "Show 1 finger", with 12 s for the whole challenge. (b) After the challenge: the user starts the gesture recording within 20 s.](../figures_s2/fig_ui_liveness.png){#fig:ui-liveness width=13cm}

**Chance of a random video.** Consider a video recorded in advance that happens to show one particular finger count and one head turn. It passes step 1 with probability 1/4. With a face enrolled, it passes step 2 with probability 1/2; without a face, step 2 asks for one of the three counts different from the first, so the probability is 1/3. The probability of passing the challenge is therefore

$$
P_{\text{face}} = \tfrac14 \cdot \tfrac12 = \tfrac18, \qquad P_{\text{no face}} = \tfrac14 \cdot \tfrac13 = \tfrac1{12}
$$ {#eq:liveness-chance}

as stated in the module docstring. This is before the gesture, hand and face checks are applied to the same attempt, and before the attempt limit. It assumes that the attacker cannot adapt the video to the instruction.

**Limits.** The module docstring states three limits. A live attacker who copies the gesture and shows their own face and hand passes the challenge itself, and must then be stopped by the identity checks. A real-time deep-fake video could follow the instructions. The thresholds are geometric estimates that have not been measured on many people. The challenge can be switched off with `--no-liveness` on the desktop and in the web application, and with a toggle in the mobile Settings page. As the survey noted, challenge-response needs the user's cooperation and is aimed mainly at photograph and replay attacks [@ramachandra2017].

### Temporal trim in sign-in {#sec:trim-signin}

For a profile with `temporal_trim` = `motion_span_v1`, the evaluation of an attempt (`gesture_auth.py:evaluate_attempt`) applies the trim of @sec:trim to the live recording before normalisation, so the attempt and the templates are cut by the same rule. The untrimmed recording is kept as `result["raw"]`, so template aging stores an untrimmed recording, as registration does. The trim changes neither the gates nor their thresholds. It changes which frames the gates see.

### Check level {#sec:check-level}

Each profile has a check level, chosen at registration (`--check-level`, or the Register page) and stored in `config.json` (`gesture_compare.py:CHECK_LEVELS`). At the default, Standard, all checks decide. At Relaxed, the kinematic check is still computed and reported but does not decide (`use_kinematics` = `False` in `authenticate_with_details`, set by `gesture_auth.py:evaluate_attempt`). In that case the combined hand score used by the soft consensus is the anatomy confidence alone. Face, liveness, the gesture gates and the anatomy check are unchanged, and template aging still requires a kinematic confidence of at least 0.65. The code comment states the cost: the kinematic check is what rejects a hesitant imitator, so a Relaxed profile is weaker against imitation. The option exists for users whose live sign-ins fail mainly on rhythm (@sec:results-check-level).

### Attempt limit and lockout {#sec:attempt-limit}

`utils/attempt_limit.py:record_attempt` is called after every evaluated attempt, by every front end. A granted attempt resets the state. After `MAX_CONSECUTIVE_FAILURES` = 5 failures in a row, the account is locked, and the failure counter restarts. With $L$ the number of lockouts since the last granted attempt, the lock lasts

$$
t_{\mathrm{lock}} = \min\bigl(900,\ 30 \cdot 2^{\,L-1}\bigr)\ \text{s}
$$ {#eq:lockout}

so 30 s, 60 s, 120 s and so on, up to 900 s (`LOCKOUT_BASE_SEC`, `LOCKOUT_MAX_SEC`). The state is kept in `templates/.attempts/<user>.json`, outside the profile folder. It therefore survives restarts and re-registration. Every attempt is appended with its time and reason to `templates/.attempts/<user>.log`. A failed liveness challenge counts as a failure. A recording with fewer than 10 hand frames, which is never evaluated, and a recording not started within 20 s do not count. A damaged state file is read as a fresh lockout rather than as a clean record (`load_attempt_state`). @fig:s2-after-decision shows what happens after the decision.

![What happens after the decision. A: the attempt limit and the owner verification window (`utils/attempt_limit.py`). B: template aging after a granted attempt, with the drift anchor (`gesture_compare.py:update_templates_if_high_confidence`, `_aging_anchor`).](../figures_s2/fig_s2_after_decision.png){#fig:s2-after-decision width=15.8cm}

The module docstring states the limit of this design: the state files are ordinary local files, so anyone who can delete or edit them can reset the counter or fake a verification. Protecting them requires access control from the operating system.

### Template aging with a drift anchor {#sec:template-aging-s2}

Template aging still replaces at most one template after a granted attempt, and only when every layer is confident. The face confidence must be at least 0.70 (or no face enrolled), the anatomy confidence at least 0.85, the kinematic confidence at least 0.65, and the best DTW distance at most $0.70\,\theta$ (`AGING_*` constants). The candidate is the stored template with the largest mean DTW distance to the others. It is replaced only if the live gesture's mean distance to the others is smaller. This guard resembles the stringent self-update criterion discussed by Rattani et al. [@rattani2009].

The second semester added a drift anchor (`gesture_compare.py:_aging_anchor`). The first time a template is about to be replaced, the current templates are saved as `anchor_1.npy` … `anchor_5.npy`, together with the threshold $\theta_{\mathrm{anchor}}$ of that time. Every later replacement additionally requires

$$
\min_{j} D_{\mathrm{DTW}}(A, T^{\mathrm{anchor}}_j) \le 1.0 \cdot \theta_{\mathrm{anchor}}
$$ {#eq:aging-anchor}

where $A$ is the live gesture and the factor is `AGING_ANCHOR_RATIO`. However many small updates have been made, a new template must still be within the original threshold of the templates as they were before aging began. If a recorded anchor cannot be read, aging is skipped (fail closed). Every replacement and every refusal by the anchor is written to `config.json` under `aging_log`, which keeps the last 20 events (`AGING_LOG_MAX`). When a template is replaced, the pose template and its raw recording are replaced together, all thresholds are recalibrated with `build_profile_config`, and the files are written atomically. Signing in no longer writes `config.json` in any other case. The anchor cannot prevent slow drift that stays within the original threshold, and it does not remove an impostor sample that passed every check.

### Encryption at rest {#sec:encryption}

Profile arrays are written through `utils/secure_store.py`. When DPAPI is available, which is the case on Windows, `encode_array` encrypts every new `.npy` file by default. The encrypted file starts with the marker `WLDPAPI1` followed by the DPAPI blob, created with an additional entropy string bound into each blob [@dpapi]. File names do not change, plain files written before encryption existed are still read, and a damaged or foreign file is refused with a clear message. Existing profiles can be converted with `migrate_profiles.py --encrypt` and back with `--decrypt` (for example before moving profiles to another computer). Each file is re-read and compared before it replaces the original. The six profiles registered before this change were left as plain files (@tbl:s2-profiles).

The module docstring states two limits. Anything running under the same Windows account can decrypt the files, so the protection is against other accounts and other computers, not against malware in the user's session. `config.json`, with thresholds and summary statistics, stays plain JSON. In addition, the arrays are decrypted in memory for every comparison. As Jain et al. noted for standard encryption, the template is therefore exposed during every authentication attempt [@jain2008]. The mobile application does not encrypt its profiles (@sec:mobile-app).

### Hidden scores and developer mode {#sec:hidden-scores}

In normal operation, all front ends show only GRANTED or DENIED, the attempts left before a lockout and the lockout time. The per-gate scores, cosine values, thresholds and failure reasons, which could help an observer tune an imitation attempt by attempt, are shown only in developer mode (`--debug` for `gesture_auth.py` and `web_app.py`). In the web application the browser cannot switch developer mode on. The list of registered usernames is also shown only in developer mode on the desktop. On the phone, developer mode is a setting, so whoever holds the unlocked phone can switch it on (`mobile/README.md`, limits).

### Web application {#sec:web-app}

`web_app.py` starts the web application on `http://127.0.0.1:8765`. Its three back-end modules divide the work:

- **Camera.** `web_backend/camera.py` runs one background thread that owns the webcam. For every frame it does what the desktop programs do: mirroring, MediaPipe Hands and a throttled YuNet face box. It then feeds any active recording or face capture and encodes a JPEG for the browser. The face networks are not thread-safe, so they are used under one lock (`FACE_LOCK`). The camera is kept in Python, not in the browser, so that the landmarks come from the same MediaPipe build and capture settings as the stored templates.
- **Workflows.** `web_backend/service.py` sequences the existing functions for sign-in, registration and face enrolment, one activity at a time.
- **HTTP.** `web_backend/server.py` uses only the Python standard library and applies the security measures of @tbl:s2-web-security.

| Threat | Measure (`web_backend/server.py`) |
|---|---|
| Access from other computers | the server binds only to 127.0.0.1 and refuses any other host address at start |
| DNS rebinding | requests whose `Host` header is not `127.0.0.1:<port>` or `localhost:<port>` are refused |
| Actions triggered by other web sites | every state-changing request must be a JSON POST with the header `X-WaveLock-Client`; no CORS headers are ever sent |
| Cross-site reading of the API or the camera stream | refused using the `Sec-Fetch-Site` header |
| Injected content | strict Content-Security-Policy (`'self'` only, no framing), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`; static files only from `web/` |
| Observation of scores | scores only with `--debug` (@sec:hidden-scores) |

: Security measures of the local web server. {#tbl:s2-web-security}

The browser application has six pages (`web/README.md`). The Dashboard shows users, today's attempts, active lockouts and system status. Sign in runs the liveness challenge, records the gesture and shows the decision. Register is a four-step wizard: account, face, five gesture samples and a review of the calibrated thresholds. Users lists the profiles with their protections. Security lists the protections in force and the attempt log. Settings covers the theme, the camera and the developer-mode status. The desktop programs keep working alongside the web application and share the same `templates/` folder, attempt limit and owner check.

### On-device mobile application {#sec:mobile-app}

The mobile application (@fig:s2-mobile-app) brings the same decisions to a phone without a server. The build script `mobile/build.py` packages the desktop Python modules unchanged, together with:

- **Stand-ins.** Small replacement modules stand in for the parts that cannot run in a browser. Placeholders for `cv2` and `mediapipe` raise an error if used, and a DTW written in NumPy replaces the C extension of dtaidistance with identical distances (`mobile/py/shims/`).
- **Glue.** `mobile/py/mobile_core.py` exposes the registration, sign-in, liveness, attempt-limit and aging functions to the JavaScript side as JSON-safe calls.
- **Face pipeline.** A JavaScript implementation of the YuNet and SFace pre- and post-processing runs the desktop's two ONNX models in ONNX Runtime Web (`mobile/src/js/local/face_core.js`).

The pages of the web application are reused with a local service in place of the HTTP server. The phone's camera feeds MediaPipe Tasks Vision, whose landmarks go to the Python worker. Profiles are written to the browser's IndexedDB on the phone.

The phone produces landmarks with a different hand-model build, camera and frame rate from the desktop, so phone profiles are kept separate from desktop profiles. The face check samples six frames at evenly spaced times rather than by index. The team's parity tests compared the mobile code with the desktop (`mobile/README.md`, verified 2026-10-20):

- the Python side gave identical results within $10^{-9}$ for the quality gate, registration report, saved configuration, sign-in results and template aging;
- the NumPy DTW differed from dtaidistance by 0.0;
- YuNet detections were identical, and SFace embeddings had a cosine of at least 0.99994 to those of OpenCV.

The application's own limits are listed in its documentation:

- profiles are not encrypted; they are protected only by the phone lock and the browser's per-site isolation;
- whoever holds the unlocked phone can switch on developer mode or switch off the liveness check;
- it has not been measured with real users or real attacks on phones.

### Limitations of the design {#sec:design-limitations}

The design changes leave the following limitations, which are carried into the discussion (@sec:discussion-s2):

- **Liveness.** The challenge is aimed at photographs and pre-recorded video. It does not stop a live attacker or a real-time deep fake, and its thresholds (0.40 thumb reach, 0.10 yaw change, 0.6 s hold, 12 s and 20 s windows) were set from geometry and from development, not measured on many people [TODO: any reasons the team knows for the values 5 failures, 30 s, 600 s, 12 s and 20 s].
- **Matcher.** The thumb is still excluded from gate G3 (`gesture_compare.py:extract_finger_transitions`), and the soft-consensus override in `authenticate_with_details` is unchanged.
- **Storage.** Encryption protects stored files only, and only on Windows. The attempt files can be reset by anyone with file access, and the mobile profiles are plain.
- **Untested conditions.** Masks and other face coverings remain untested.
