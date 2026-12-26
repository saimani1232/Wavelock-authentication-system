# Semester-2 plan: verified status (2026-10-19)

Checked against the code in `Semester_2/gesture_auth_project` (main = 53509eb), not against notes.
Plan sources: report Section 6.2 + Table 6.2 (submitted semester-1 report), `code_review_2026-10-13.md` §3, `far_audit_2026-10-02.md` §5-6.

## Done (verified in code)

| Item | Source | Where |
|---|---|---|
| Face check fails closed (N1) | code review Phase 0 | `gesture_compare.py:load_user_profile` |
| Face in most sampled frames (N3) | Phase 0 | `utils/face_auth.py:verify_face_over_frames` |
| No outlier acceptance at registration (N4) | Phase 0 | `gesture_capture.py:collect_gesture_samples` |
| Attempt limit with lockout | Phase 0; report 6.2 item 5 | `utils/attempt_limit.py`, used by CLI and web |
| Scores hidden unless `--debug` | Phase 0 | `gesture_auth.py`, `web_backend/service.py` |
| Aspect-corrected pose method (N2) + migration | Phase 0 | `utils/normalize.py`, `migrate_profiles.py`; **opt-in, default off** (real-data decision pending) |
| Not in the plan: web GUI, UI review (contrast, layout, brand, coaching), face models off the camera thread, keyboard shortcuts | team requests | `web_app.py`, `web_backend/`, `web/` |

## Partly done

| Item | Done | Missing |
|---|---|---|
| Real-user evaluation (report item 2, Table 6.2 rows 2-3) | `notes/results/real_user_eval/`: leave-one-out on the 5 enrolment sets (genuine 22/25), cross-user zero-effort 0/100, Clopper-Pearson intervals, latency | No attempt recorder in the code; same-session enrolment data only; no different-day genuine attempts; no informed / observed imitation, photo or replay attacks with real people; no DET/EER; scripts live in gitignored notes, not in the codebase |
| Ablation (code review Track A) | SIMULATED: per-configuration counts (DTW-only, gates, +anatomy+kinematics, face only, full) on 5 profiles | Same ablation on real attempts |
| Base-paper comparison (Track C) | DTW-only (AirAuth-style) baseline on real recordings | Shin 2022 DTW-KNN not implemented |

## Not started

| Item | Source | Evidence |
|---|---|---|
| Liveness / presentation-attack detection (face photo, screen replay, gesture video replay; challenge-response) | report item 1 (Table 6.2 row 1), Track B | no liveness / challenge code; Security page states "No liveness detection yet" |
| Operating-point review: DTW floor, anatomy rule, soft consensus, unrecorded margins | report item 3, far_audit §5.5-5.6 | `MIN_THRESHOLD = 2.0`, 4-of-5 at 2.2τ, `SOFT_CONSENSUS_MIN_FACE_COSINE = 0.70` unchanged |
| Benchmark corrections: per-attack output, F4 pause fix, held-out genuine probes, perfect-replay label, cosine-assumption label | report item 4, far_audit §5.1-5.4 | `evaluate_biometric_security.py`, `evaluate_multimodal_security.py` byte-identical to semester 1 |
| Thumb in the transition-order gate | report item 5 | thumb still skipped (`gesture_compare.py` "Skip the thumb") |
| Depth in the wrist path | report item 5 | `utils/normalize.py`: "depth motion is not captured" |
| Multimodal score: use in decision or remove | report item 5 | still display-only; desktop dashboard still prints "Weights: 40% Face \| 35% Gesture \| 25% Hand" |
| Template encryption | report item 5, Track E | `.npy` files unencrypted |
| Kinematic smoothing edge artefact | report item 5 | `savgol_filter` unchanged (default edge mode) |
| Score-level fusion / Z-T norm | Track D (optional) | none |
| Aging study / anchored aging | Track E (optional) | aging recalibrates all thresholds, no anchor or log |

## Open issues from the code review §2 (not in the report plan)

- Re-registering a username or replacing a face needs only a confirmation, not the owner's sign-in (desktop and web).
- Usernames listed without sign-in: `gesture_auth.py` and `enroll_face.py` print them; web Users page and `/api/users`.
- Kinematics computed on wrist-centred frames (whole-hand motion not in rhythm/jerk).
- Fixed 3 s recording window; no detection of gesture start / end.
- G2 / G4 compare frame i with frame i (DTW alignment not reused); DTW has no warping window.
- Left / right hand not stored or checked.
- Face enrolment averages 5 consecutive frames of one pose.
- Signing in can write `config.json` (anthropometric profile upgrade).
