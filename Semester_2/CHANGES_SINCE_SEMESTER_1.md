# WaveLock: changes since Semester 1

Baseline: `Downloads\WaveLock\Semester_1` (frozen copy made 2026-10-13, identical to git commit 9987a70).
Working copy: `Downloads\WaveLock\Semester_2`. Nothing is committed to git yet.
Compiled 2026-10-18 by comparing the two folders file by file.

## 1. Security fixes in the existing code (2026-10-13)

Each fix found in the code review (`notes/results/code_review_2026-10-13.md`) and covered by a new self-test.

| # | Problem in Semester 1 | Fix in Semester 2 | Files |
|---|---|---|---|
| N1 | If `face_embedding.npy` was missing or damaged, the face check was skipped silently (login possible without a face) | Login refused; message tells the user to re-enrol the face | `gesture_compare.py:load_user_profile` |
| N2 | MediaPipe x and y are in different units (frame width vs height), so hand ratios and finger angles changed when the hand tilted | New optional pose method `aspect_x_wrist_unit_v2` (x scaled by width/height). Off by default; chosen with `--pose-method aspect`. Leave-one-out on real recordings: 22/25 genuine accepted (current) vs 20/25 (corrected); anatomy match with 45° tilt 22/25 vs 25/25. Decision left to the semester-2 evaluation | `utils/normalize.py`, `utils/kinematics.py`, `gesture_compare.py`, `gesture_capture.py` |
| N3 | One frame with a face out of six sampled frames was enough to pass the face check | A face must be found in most sampled frames (new reason `insufficient_face_frames`) | `utils/face_auth.py:verify_face_over_frames` |
| N4 | Registration accepted an inconsistent sample after 3 retries, loosening the DTW threshold (2.00 → 2.83 in a test) | Sample never accepted; the whole set is recorded again (up to 2 restarts), then registration stops and any old profile is kept | `gesture_capture.py:collect_gesture_samples` |
| new | No limit on failed attempts | 5 failures in a row → 30 s lock, doubling per lockout (max 15 min); survives restarts; every attempt logged in `templates/.attempts/` | `utils/attempt_limit.py` (new), `gesture_auth.py` |
| new | Per-gate scores shown after every attempt (lets an observer tune an imitation) | Normal login shows only GRANTED / DENIED; scores with `--debug` | `gesture_auth.py` |

Also new: `migrate_profiles.py` rebuilds existing profiles with the corrected pose method from their raw recordings (backup first, face kept, `--dry-run` available).

## 2. Web GUI (2026-10-14)

A browser front end on the same backend and the same `templates/` folder. The desktop programs still work unchanged. No new Python package needed.

Start: `python web_app.py` (opens http://127.0.0.1:8765). Developer mode: `python web_app.py --debug`. Other options: `--camera N`, `--port N`, `--no-browser`.

**Architecture**
- `web_app.py`: entry point.
- `web_backend/camera.py`: one background thread owns the webcam (MediaPipe Hands, YuNet face box, JPEG frames); `FACE_LOCK` stops two threads using the face models at once.
- `web_backend/service.py`: workflows that call the existing functions (`evaluate_attempt`, `collect_gesture_samples`, `validate_sample_quality`, `save_registration`, `save_face_embedding`, attempt limit, template aging). No decision logic re-implemented.
- `web_backend/server.py`: HTTP API (Python standard library), camera frames via `/api/frame` (and `/api/stream`), static files.
- `web/`: single-page app: `index.html`, `css/app.css`, `js/` (`app.js` router/theme/polling, `api.js`, `camera.js` live preview, `ui.js` components, `theme-init.js`), `js/views/` (one file per page), `assets/logo.svg`, `README.md` (architecture, API, security model, troubleshooting).

**Pages**
- Dashboard: user counts, face coverage, today's attempts, locked accounts, system status, recent activity, quick actions.
- Sign in: username → live camera with "hand detected" / "face in view" chips → record (button, R or Space) with a countdown ring → granted / denied with attempts left or lockout countdown. Developer mode adds every gate's value against its limit.
- Register: 4-step wizard (account and pose method → face anchor or skip → 5 gesture samples with accepted/rejected/restart feedback → review with calibrated limits and warnings). Re-registering an existing name asks for confirmation.
- Users: profile cards; sign in, enrol / replace face (camera dialog), re-register.
- Security: protections in force, known limitations, sign-in log; developer mode adds a SIMULATED benchmark runner.
- Settings: light / dark / system theme, camera choice and scan, frame-rate diagnosis (camera wait vs processing time), version information.
- Light and dark mode with a toggle; layout works down to phone width.

**Security of the GUI**: listens on 127.0.0.1 only, refuses foreign Host headers and cross-site requests, every action needs a JSON POST with a custom header, strict Content-Security-Policy. Scores are sent only when the server was started with `--debug`.

**Bugs fixed after real-webcam use (2026-10-14)**
- Black camera preview: the camera was reported "running" before its first frame and the stream gave up. Fixed; preview now loads frames one at a time and recovers by itself. Measured with the real webcam: picture after 1.5-2.5 s, about 15-30 fps.
- Face models used from two threads at once; idle sign-in screen blocking other pages; a second registration tab orphaning the first; hidden stream left running; dashboard tile colour.
- Low fps report: measured 30-33 fps with the webcam free; drops to 15 fps are most likely webcam auto-exposure in dim light (not proven). Settings → Camera now shows which one limits the rate.
- Hand skeleton: kept MediaPipe's default multicolour style, same as the desktop programs (team choice); colours verified to reach the browser.

**UI review and enhancements (2026-10-18, branch `ui-enhancements`)**
Reviewed in headless Chrome at 1440 / 768 / 375 px in both themes (124 screenshots before, 124 after; SIMULATED camera). Presentation only: no API contract, authentication, DTW or MediaPipe change. Only server-side addition: `camera.brightness` in `/api/status` (lighting hint, not used by any decision) and no burned-in "Face in view" text in protected mode.
- Fixed: empty band above the navigation on tablet/phone; broken-image icon when the camera fails (now Retry / Choose camera, and capture/record disabled until the picture is live); protected-mode pipeline showing green ticks on a denied attempt (now "Checked", only the decision coloured); phone layout (status chips under the picture, result banner inside the camera); text contrast now WCAG AA in both themes; sign-in placeholder no longer shows a real username.
- New: hand brand mark (21 MediaPipe landmarks with a keyhole palm) and "Your hand is your password" hero; scan ring around the frame while recording; live coaching hints (raise your hand, face the camera, low light) with a hand-placement guide; 7-day granted/denied chart and 2-column phone tiles on the dashboard; padlock-opening success, shake on denial, lockout countdown ring; theme toggle is an accessible "Dark mode" switch. All animations are CSS-only and stop under reduced motion.

**Developer-mode frame rate and keyboard shortcuts (2026-10-19)**
- Face models (preview, identity label, face capture) now run on their own thread and pause during gesture recordings; the camera thread only does camera, hands and image. Real webcam, developer mode, on battery: about 11.7 to about 25 frames/s; this fixed correct gestures being rejected for lack of frames.
- Keyboard shortcuts: R/Space record, T try again, D done, U switch user, C/S capture or skip face, N register another, Esc cancel, ? list (details in `gesture_auth_project/web/README.md`).

## 3. Tests

| Suite | Semester 1 | Semester 2 |
|---|---|---|
| `test_wavelock.py` (core) | 18 tests | 35 tests (fixes above + section 7), all pass |
| `test_web_backend.py` (new) | — | 15 tests through the real HTTP server with a SIMULATED camera (incl. liveness with a simulated user), all pass |
| `test_web_ui_e2e.py` (new, optional, needs `selenium` + Chrome) | — | Headless browser run of every workflow, both modes, both themes, phone width; no problems |

## 4. Paper revision and new measurements (2026-10-16, forked session)

- `docs/wavelock_paper.tex` revised for the reviewers' comments; still 6 pages. New PDF: `docs/WaveLock Multilayer Gesture Authentication Using Hand Anthropometrics and Neuromotor Kinematics.pdf`. The old `docs/wavelock_paper.pdf` is not in Semester 2.
- `docs/WaveLock_Response_to_Reviewers.docx`: point-by-point response letter.
- `notes/results/real_user_eval/`: MEASURED leave-one-out on the 5 real profiles (genuine 22/25 accepted; cross-user zero-effort 0/100 accepted), SIMULATED benchmarks on all 5 profiles, and MEASURED decision latency (median 274.7 ms for `evaluate_attempt`, face off). Scripts: `real_user_eval.py`, `replay_user.py`, `latency.py`.

## 5. Notes and data

- `notes/results/code_review_2026-10-13.md`, `notes/results/semester2_fixes_2026-10-13.md`; `notes/progress.md` has rows for sessions 17-20.
- `README.md`: new Authenticate details (debug mode, attempt limit, damaged face profile) and a Web UI section.
- `templates/ui/`: a test profile registered through the web GUI on 2026-10-14 (5 samples, face enrolled). `templates/.attempts/`: attempt counter and log.

## 6. Open decisions (updated 2026-10-19)

- DTW threshold floor (`MIN_THRESHOLD` 2.0) kept. Lowering it to 1.5 removed the SIMULATED perfect-replay distinct-hand acceptances of the three floor-bound profiles (res 6, lm 3, ui 5 of 30 -> 0) at no MEASURED genuine cost on the single-session recordings, but raised lm's SIMULATED genuine rejections from 2 to 8 of 30. Your decision; numbers in `notes/results/semester2/README.md`.
- The corrected pose method (N2) stays opt-in.
- Real-user evaluation across sessions and with real attack material (photos, videos, imitators) is not possible now; all attack numbers stay SIMULATED.
- Not done, with reasons: score normalisation / learned fusion and a learned gesture embedding (5-7 users with 5 same-session recordings each; zero-effort impostors are already separated by every method, so no gain could be shown and a learned model would be fitted to the test data).
- Committed on branch `semester2-features` (from `main`); not merged, not pushed.

## 7. Semester-2 plan work (2026-10-19, branch `semester2-features`)

Commits `72998b2` .. `7f783d1`; every step tested before the next.

| # | Change | Files |
|---|---|---|
| 1 | `evaluate_real_recordings.py`: leave-one-out evaluation on the stored real recordings (read-only), Clopper-Pearson intervals, ablation, DTW-KNN baseline (Shin 2022). Baseline: 5 confirmed users genuine 22/25, zero-effort impostors 0/100 (MEASURED) | new file |
| 2 | Benchmarks: per-attack rates with intervals (no pooled FAR), held-out genuine probes, similar-hand pause frozen after the noise, cohorts named "perfect replay" | `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` |
| 3 | Owner check for re-registration and face changes (granted sign-in in the last 10 min); usernames listed only with `--debug`; dashboard texts corrected | `utils/attempt_limit.py`, `gesture_capture.py`, `enroll_face.py`, `gesture_auth.py`, web |
| 4 | Liveness challenge before every sign-in (fingers, head turn, face bound to the enrolled face), web and desktop; `--no-liveness` | `utils/liveness.py` (new), `gesture_auth.py`, web |
| 5 | Encryption at rest (Windows DPAPI) for new `.npy` files; `migrate_profiles.py --encrypt/--decrypt`. Your existing profiles were left plain | `utils/secure_store.py` (new), `gesture_compare.py`, `utils/face_auth.py`, `migrate_profiles.py` |
| 6 | Face enrolment from 5 frames 0.35 s apart, refused if the frames do not show the same person | `utils/face_auth.py`, `gesture_capture.py`, `enroll_face.py`, web |
| 7 | Matcher variants tested on the real recordings (thumb, idle trim, DTW-aligned finger gates, DTW window, kinematic smoothing / palm scale, depth in the wrist path, DTW and wrist-path floors): none reduced genuine rejections, so the matcher was not changed. Handedness: same sign in all 35 recordings; mirrored own recordings accepted 0/35, so no handedness gate | `notes/results/semester2/` only |
| 8 | Template aging: drift anchor (`anchor_N.npy`) and `aging_log`; signing in no longer rewrites `config.json` | `gesture_compare.py` |
| 9 | Get-ready lead-in (1.5 s) between the liveness check and the gesture recording; web camera never feeds a frame captured before the recording started | `utils/liveness.py`, `gesture_auth.py`, web |
| 10 | Bugs found while testing: desktop recorded the frame that passed the challenge (genuine attempts rejected on kinematics in simulation); web server reset the connection on refused POSTs with a body (32 of 300 in a stress run) | `gesture_auth.py`, `web_backend/server.py` |
| 11 | Kinematic coordinate frame reviewed and documented (wrist-centred; palm scaling changed no decision) | `utils/kinematics.py` docstring |
| 12 | Temporal trim (`temporal_trim = "motion_span_v1"`): still frames at the start and end are ignored, because a gesture started at another moment of the window failed the frame-by-frame checks (lm / new sign-in failures). New registrations get it; `migrate_profiles.py --trim`; lm and new recalibrated (backups `templates/.backup_lm_20261019_213658`, `.backup_new_20261019_213702`). Real recordings: genuine 36/40 -> 37/40, impostors 0/280 both | `gesture_compare.py`, `gesture_auth.py`, `gesture_capture.py`, web, `migrate_profiles.py` |
| 13 | Liveness bug: the identity frame was the last face frame (head turned), so the owner could fail with `liveness_face_mismatch`; now the most frontal frame | `web_backend/camera.py`, `gesture_auth.py` |
| 14 | Liveness: all five fingers count (thumb by its sideways reach, threshold 0.40 from the real frames), so five fingers no longer answer "show 4"; after the check the user starts the recording with R within 20 s (timeout not counted) | `utils/liveness.py`, web, `gesture_auth.py` |
| 15 | Check level per profile: Relaxed leaves the kinematic check out of the decision (Register / `--check-level`; `migrate_profiles.py --check-level`); Security, Register and Users pages updated with the semester-2 protections and limits | `gesture_compare.py`, web, `migrate_profiles.py` |

Observations for the report: every profile's wrist-path threshold is its 3.0 floor (a genuine distance was 0.23); the 2.0 DTW floor sets the threshold of lm, res and ui. Profile `lm` was re-saved on 2026-10-19 at 15:54 (all files at once, as a registration does), before this work.

## 8. Mobile app (2026-10-20, branch `mobile-pwa`, deployed)

Live at https://wavelock-mobile.vercel.app (Vercel project `wavelock-mobile`, static files from `gesture_auth_project/mobile/dist`). Everything runs on the phone; nothing biometric is uploaded. Details: `gesture_auth_project/mobile/README.md`.

- The desktop Python modules run unchanged in Pyodide (browser); stand-ins for cv2 / mediapipe and a NumPy DTW (identical to dtaidistance). Results identical to the desktop within 1e-9 (CPython and Pyodide, 27 checks).
- Face: YuNet + SFace in ONNX Runtime Web; identical detections, embedding cosine >= 0.99994 vs OpenCV.
- Hands: MediaPipe Tasks Vision web hand landmarker. Profiles in the browser's IndexedDB (unencrypted).
- Existing web pages reused; own Settings / Security pages; shared texts made input-neutral ("start the recording").
- `utils/face_auth.py`: face decision split into `decide_face_over_samples` (behaviour identical on 20000 cases).
- End-to-end test (headless Chrome, synthetic hand input): 23/23 locally and against the deployed site.
- Limits: not measured with real users or attacks on phones; phone profiles separate from desktop ones; developer mode / liveness switchable by whoever holds the unlocked phone.
