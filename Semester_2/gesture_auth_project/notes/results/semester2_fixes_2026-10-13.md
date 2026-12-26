# Semester-2 fixes, step 1 (2026-10-13)

Folders: `Downloads\WaveLock\Semester_1` is an untouched copy of the semester-1 project (code, report, notes, templates, git history at commit 9987a70). `Downloads\WaveLock\Semester_2` is the working copy; all changes below are there only. Authorised by the team on 2026-10-13 ("perform your implementations" for the five step-1 fixes in code_review_2026-10-13.md).

Self-tests: 25/25 pass (18 existing + 7 new), `python test_wavelock.py`.

| Fix | Change | Files | Test |
|---|---|---|---|
| N1 face fails closed | Login is refused when config says face_enrolled or a face file exists, but the embedding cannot be loaded | gesture_compare.py:load_user_profile | test_face_file_missing_or_corrupt_refuses_login |
| N2 x/y units | New pose method `aspect_x_wrist_unit_v2`: x multiplied by frame width / height before wrist-centring (z unchanged). Stored as config.json["pose_method"]; live attempts, kinematics and aging use the profile's method. Profiles without the key stay `wrist_unit_v1` (legacy) and behave exactly as before. **Opt-in**: `gesture_capture.py --pose-method aspect`, or `migrate_profiles.py` for existing users | utils/normalize.py, utils/kinematics.py, gesture_compare.py, gesture_auth.py:evaluate_attempt, gesture_capture.py, migrate_profiles.py (new) | test_aspect_pose_method_makes_anatomy_rotation_stable, test_migration_rebuilds_profile_and_keeps_face |
| N3 face coverage | A face must be found in a majority of the sampled frames (new reason `insufficient_face_frames`), and a majority of the sampled frames must pass | utils/face_auth.py:verify_face_over_frames | test_face_needs_majority_of_sampled_frames |
| N4 outlier policy | A sample failing the quality gate 3 times is no longer accepted; the whole set is recorded again (max 2 restarts, then registration stops, old profile kept). Loop moved to collect_gesture_samples() | gesture_capture.py | test_registration_restarts_instead_of_accepting_outlier |
| Attempt limit | 5 consecutive failures -> 30 s lock, doubling per lockout, max 900 s; success resets; damaged state file reads as locked. State + JSON-lines log in templates/.attempts/ (hidden from user listing; survives re-registration) | utils/attempt_limit.py (new), gesture_auth.py | test_attempt_lockout |
| Scores hidden | Normal login shows only GRANTED/DENIED, attempts left and a neutral "Face in view" box; `--debug` restores the full dashboard and console scores | gesture_auth.py | test_normal_mode_hides_scores |

## Why the pose method is opt-in (MEASURED on enrolment recordings)

Leave-one-out on the 25 real enrolment recordings in templates/ (5 users x 5; each recording authenticated against a profile calibrated from the other 4 of the same user; face stage off; same session, so this is not a login FRR):

| Pose variant | Genuine leave-one-out granted | Anatomy match of the held-out recording rotated 0 / 20 / 45 deg in the image plane |
|---|---|---|
| legacy | 22/25 | 25 / 25 / 22 |
| x corrected (adopted) | 20/25 | 25 / 25 / 25 |
| x and z corrected | 19/25 | 25 / 25 / 25 |

Rotation by 45 deg is applied to the real recordings in software (augmentation), not recorded. The correction removes the rotation failures but accepted two fewer unrotated genuine recordings; with 25 recordings neither difference is conclusive. Likely cause (untested): the fixed 150 deg finger-extension angle was tuned on legacy geometry. Decide with the semester-2 real-user data; meanwhile legacy stays the default.

Migration preview (`migrate_profiles.py --dry-run`, nothing written): most thresholds change little; user `test` transition limit 0.10 -> 0.33 (looser), `res` segment 0.48 -> 0.40, `saimani` finger 0.18 -> 0.24.

## Found during this work, not changed (needs authorisation)

- `gesture_capture.py` lets anyone re-register an existing username after a y/n prompt, without authenticating as that user first. An attacker can replace a victim's profile and then log in.
- The login screen still prints all registered usernames.
- Dashboard text "Weights: 40% Face | 35% Gesture | 25% Hand" describes a score that does not decide access.
- The repo `venv/` points at another machine's Python (C:\Python312); tests were run with the system Python 3.12.4.
