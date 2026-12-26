# Semester-2 results (real enrolment recordings + simulated benchmarks)

All real-data numbers come from `evaluate_real_recordings.py` (MEASURED: the five enrolment
recordings per profile, same session, face stage off, zero-effort impostors only). Thresholds
come from enrolment; nothing is tuned on the test trials beyond choosing between method variants,
which is stated wherever it happens.

## Step 1 - baseline (current matcher), 2026-10-19

Five confirmed-distinct users (lib, res, saimani, test, umesh): genuine accepted 22/25 (88.0 %,
95 % CI 68.8-97.5), zero-effort impostors accepted 0/100 (CI 0-3.6). Ablation: DTW only 25/25 and
0/100; gesture gates 23/25; + anatomy 23/25; + kinematics 22/25. DTW-KNN (Shin et al. 2022, k=3,
closed-set): 25/25 and 0/100. EER of the fused score and of the DTW ratio: 0 % (the impostor set
is easy: other people performing different gestures). Genuine rejections: transition_order 2,
low_confidence 1, impostor_kinematic_dynamics 1. Reproduces the 2026-10-16 figures exactly.

All seven profiles (adds lm, ui; ownership not confirmed): genuine 30/35, impostors 0/210.

Reading: with zero-effort impostors every method separates users perfectly, so the measurable
difference between methods is genuine false rejection. Attack resistance (imitation, replay,
photo) is only available from the SIMULATED benchmarks.

## Step 7 - matcher variants on the real recordings (MEASURED), 2026-10-19

Script: `matcher_experiments.py <variant>` (each variant replaces one piece of the matcher in
memory, then reruns `evaluate_real_recordings.evaluate()` on all seven profiles; results in
`matcher_exp_<variant>.json`). Same trials as step 1: 35 leave-one-out genuine trials and 210
cross-user zero-effort impostor trials (25 and 100 for the five confirmed users).

| Variant | What changes | Genuine, 7 profiles | Genuine, 5 confirmed | Impostors |
|---|---|---|---|---|
| base | current matcher | 30/35 | 22/25 | 0/210 |
| thumb | thumb included in the transition-order gate | 27/35 | 19/25 | 0/210 |
| trim | still frames at start/end trimmed (3-97 % of motion, keep >= 60 %) | 30/35 (4 decisions differ) | 22/25 | 0/210 |
| align | finger-state and segment gates compared along the DTW warping path | 30/35 | 22/25 | 0/210 |
| window | DTW with a Sakoe-Chiba window (25 % of length) | 30/35 (25 DTW ratios changed) | 22/25 | 0/210 |
| kinedge | Savitzky-Golay edges in "nearest" mode | 30/35 | 22/25 | 0/210 |
| kinpalm | kinematic frames scaled by palm length, not largest wrist distance | 30/35 | 22/25 | 0/210 |
| depth | log palm size as a depth proxy in the wrist path | 30/35 | 22/25 | 0/210 |
| floor1.5 / floor1.0 | DTW threshold floor 1.5 / 1.0 instead of 2.0 | 30/35 | 22/25 | 0/210 |
| trajfloor1.0 | wrist-path threshold floor 1.0 instead of 3.0 | 30/35 | 22/25 | 0/210 |
| trajfloor0.5 | wrist-path threshold floor 0.5 | 29/35 | 21/25 | 0/210 |

Checks: each patch was confirmed to change its own quantity on one trial (saimani, recording 5:
kinematic confidence 0.8598 base, 0.8816 kinpalm, 0.8061 kinedge; wrist-path distance 0.2285
base, 0.2657 depth). A first floor run had no effect because `compute_threshold_details` binds
`min_threshold=MIN_THRESHOLD` at definition time; the reported floor runs replace the default.

Decision: no variant reduced genuine rejections, and zero-effort impostors are 0 for all, so
none was adopted (no matcher code changed). With 25-35 genuine trials a difference of one trial
is not meaningful.

Observations:
- Every profile's wrist-path threshold is the 3.0 floor, while a genuine wrist-path distance was
  0.23 (saimani): the floor, not the enrolment data, sets this gate.
- The 2.0 DTW floor sets the threshold of lm, res and ui (statistical thresholds 1.60, 1.25, 1.10).

## Operating point - DTW floor vs SIMULATED attacks (`floor_benchmark.py`, `floor_benchmark.txt`)

`evaluate_biometric_security.py` for the three floor-bound users, floor 2.0 vs 1.5 (accepted / 30):

| User | Floor | Genuine rejected (held-out, SIMULATED) | Perfect replay, distinct hand | Perfect replay, similar hand |
|---|---|---|---|---|
| res | 2.0 | 6 | 6 | 30 |
| res | 1.5 | 6 | 0 | 30 |
| lm | 2.0 | 2 | 3 | 19 |
| lm | 1.5 | 8 | 0 | 19 |
| ui | 2.0 | 4 | 5 | 24 |
| ui | 1.5 | 4 | 0 | 24 |

Not changed: the MEASURED genuine trials come from one enrolment session, which favours genuine
acceptance, and the floor exists to protect consistent users across sessions; the gain is on a
SIMULATED attacker only. Decision left to the project owner (constant `MIN_THRESHOLD`).

## Handedness (`handedness_analysis.py`, `mirror_attack.py`)

Chirality sign of every frame of all 35 recordings is the same (fraction of positive frames 1.0
for every recording, every user): stable within a user, but identical across users, so it cannot
separate these users. Mirrored copies of each user's own recordings (x -> 1 - x) against the
profile built from the same recordings: accepted 0/35 (rejected by DTW distance: 18 distance,
17 distance + low confidence). A separate handedness gate would add nothing measurable; not added.

## Sign-in failures of lm and new: timing within the recording window (2026-10-19 evening)

Live attempts (MEASURED, developer-mode scores read from the running web app's `/api/status`,
`timing_shift.py` for the offline part). `new` (registered 21:00) failed 3 times with the shape
matching (DTW 1.08 / 1.39 / 1.23, limit 2.0) but the frame-by-frame checks failing: finger states
0.40 / 0.45 / 0.30 (limit 0.17), worst segment 0.66 / 0.70 / 0.48 (0.34), rhythm 0.42 / 0.39 / 0.38
(0.35). lm's granted attempt: DTW 1.257, fused 0.630 (limit 0.55); with lm's finger and segment
values the fused score falls below 0.55 above DTW ~1.6, so lm's effective DTW limit is ~1.6.

Offline (SIMULATED shift of the real recordings, leave-one-out, accepted / 5):

| Start | new current | new trim | lm current | lm trim |
|---|---|---|---|---|
| on time | 5 | 5 | 4 | 5 |
| 4 frames late | 3 | 4 | 3 | 4 |
| 8 frames late | 0 | 4 | 0 | 3 |
| 12 frames late | 0 | 3 | 0 | 2 |
| 4 frames early | 0 | 3 | 2 | 5 |
| 8 frames early | 0 | 0 | 0 | 4 |

Implemented as `temporal_trim = "motion_span_v1"` (commit 460d5fb). Evaluation of all 8 profiles
(MEASURED): current genuine 36/40, impostors 0/280; trim 37/40, 0/280; five confirmed users 22/25
both. A gesture started before the recording begins loses its start; the trim cannot recover it.

## Live check after the trim (2026-10-19 21:38-21:39, user new, MEASURED)

Five sign-ins on the restarted server: 3 granted (before the fix 1 of 6); finger-state and
worst-segment checks passed every time (0.08-0.16 of 0.24; 0.14-0.32 of 0.50). Failures: one
finger order 0.667 (limit 0.40), one rhythm 0.352 (limit 0.35), one liveness_face_mismatch caused
by a bug (the identity frame was taken from the end of the head turn), fixed in the next commit.

Open finding (not changed): the kinematic peak phase is the argmax of the velocity curve; when a
gesture has two similar speed peaks it jumps between them (phase shift ~0.85-0.95). On the
synthetic test gesture at 45-60 simulated frames/s this rejected 2-4 of 6-12 genuine attempts,
equally with and without the trim (60 fps: 10/12 granted both). The test suites run at 90 fps
and pass; under heavy CPU load the simulated rate drops and a web test can fail this way.

## Liveness thumb rule, start-when-ready, check level (2026-10-19 late evening)

- Thumb: sideways reach of the thumb tip beyond the index knuckle (axis pinky knuckle -> index
  knuckle, in palm widths) over the 2710 real enrolment frames: pct 1/5/25/50/75/95/99 =
  -0.79/-0.64/-0.53/-0.35/-0.05/0.99/1.17; histogram bimodal (folded -0.9..0.1, spread 0.6..1.3,
  about 60 frames = 2 % between 0.1 and 0.6). Threshold THUMB_OUT_MIN = 0.40.
- Check level, real recordings (MEASURED, leave-one-out, 8 profiles, both with the trim):
  standard 37/40 genuine, 0/280 impostors; relaxed 37/40, 0/280 (five confirmed users 22/25 both).
  With the trim the kinematic check rejects none of the recorded genuine attempts, so relaxed
  shows no gain on these recordings; its effect can only appear in live sign-ins (new's live
  rhythm values 0.28-0.41 against 0.35). Against imitation it is weaker: the SIMULATED jerky /
  hesitant cohort is rejected by the kinematic check.
