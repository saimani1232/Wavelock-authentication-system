# Paper revision experiments (2026-10-16)

Run from `gesture_auth_project/` on the Semester_2 code (legacy pose method, the default). SHA-256 of every file in `templates/` was identical before and after all runs. Machine: Intel Core i7-12650H, Windows 11, Python 3.12.4, MediaPipe 0.10.21, OpenCV 4.11.0, dtaidistance 2.4.0, NumPy 2.3.5, SciPy 1.15.3.

## Real recordings (MEASURED), `real_user_eval.py` -> `real_user_eval_2026-10-16.json`

Five profiles (lib, res, saimani, test, umesh) = five different people (confirmed by the team, 2026-10-16). Same-session enrollment recordings; face stage off (no face images stored).

| Trials | WaveLock accepted | DTW-only baseline accepted | Gesture gates passed | Anatomy matched | Kinematics matched |
|---|---|---|---|---|---|
| Genuine, leave-one-out (25) | 22 [68.8, 97.5] | 25 | 23 | 25 | 24 |
| Zero-effort, cross-user (100) | 0 [0, 3.6] | 0 | 0 | 91 [83.6, 95.8] | 47 |

Genuine per user: lib 3/5, saimani 4/5, res, test, umesh 5/5.

## Benchmarks on all five profiles (SIMULATED)

`bench_hand_<user>.txt`, `bench_multi_<user>.txt` (the benchmark default user is now `lib`; `res` reproduces the 2026-10-02 numbers exactly). `replay_user.py` (per-user copy of far_audit/audit_replay.py) -> `replay_<user>.json`; its granted counts match the benchmark output for every user. DTW-only baseline = accept iff min_j DTW <= tau_DTW.

Multimodal, summed over 5 profiles (150 per cohort): DTW-only / gesture gates / +anthro+kin / face only / full
- genuine 150 / 139 / 138 / 150 / 138
- zero-effort 0 / 0 / 0 / 0 / 0
- replay distinct hand, stranger 85 / 74 / 64 / 0 / 0
- replay similar hand, stranger 150 / 133 / 130 / 0 / 0
- photo + replay 68 / 60 / 56 / 150 / 56 [29.6, 45.6] (per profile 20, 9, 16, 5, 6 of 30)
- look-alike + similar hand 150 / 131 / 123 / 0 / 0

Hand-only, summed (gates / +anthro / +anthro+kin): genuine 142/142/141; zero-effort 0/0/0; distinct 56/51/51; similar 128/128/123; jerky 132/132/12.

## Latency (MEASURED), `latency.py` -> `latency_2026-10-16.txt`

evaluate_attempt on 125 real recordings, 5 templates, face off: median 274.7 ms, p95 280.0 ms. Excludes capture and MediaPipe/YuNet/SFace inference. The old paper's "under 12 ms" claim is not supported.
