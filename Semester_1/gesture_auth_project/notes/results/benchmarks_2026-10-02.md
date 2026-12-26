# Benchmark run, 2026-10-02 (SIMULATED)

**Label: SIMULATED.** Every trial is synthetic. Gestures are perturbations of the enrolled templates of profile `res`; impostor faces are random 128-D unit vectors placed at chosen cosines (not SFace outputs). These figures describe how the decision logic behaves on synthetic data. They are not real-world FAR/FRR.

## Provenance
| Item | Value |
|---|---|
| Run time | 2026-10-02 13:39 +05:30 |
| Commands (cwd `gesture_auth_project/`) | `python evaluate_biometric_security.py --user res`; `python evaluate_multimodal_security.py --user res` |
| Exit codes / runtime | 0 / 27 s; 0 / 48 s |
| Python, libraries | 3.12.4; numpy 2.3.5, scipy 1.15.3, dtaidistance 2.4.0, opencv-python 4.11.0.86 (notes/library_versions.md) |
| Code version | commit 7837147 **plus uncommitted working-tree changes**. SHA-256 prefixes: evaluate_biometric_security.py c1adf27fb4d61c04, evaluate_multimodal_security.py 78dc7cf2271cbb50, gesture_compare.py 22c4d4812ae0a3c1 |
| Profile | `templates/res` (5 templates). SHA-256 of every file in templates/res identical before and after both runs: profile not modified |
| Randomness | fixed seeds in code (genuine 42, distinct 101, similar 202, jerky 303; multimodal master 2026, cohorts 5555/6666/7777/9999/8888) |
| Raw output | evaluate_biometric_security_2026-10-02.txt, evaluate_multimodal_security_2026-10-02.txt (this folder) |

What both benchmarks do **not** exercise (per `evaluate_biometric_security.py:load_benchmark_user`): the wrist-path gate, and the smoothed raw-landmark kinematic profile. The kinematic baseline is recalibrated from the 60-frame pose templates (legacy method), which is why the printed kinematic tolerance is 51.6% while `templates/res/config.json` stores 0.35 for the live profile. Neither benchmark runs liveness detection, because the code has none.

## 1. Hand-only benchmark (`evaluate_biometric_security.py`, face_match=None)
30 trials per cohort, 150 trials, 120 impostor attempts. Cells show accepted / trials.

| Cohort | Macro gates only | + Hand anatomy | Full (+ kinematics) |
|---|---|---|---|
| 1. Genuine variations | 27/30 (90%) | 27/30 (90%) | 27/30 (90%) |
| 2. Zero-effort impostors | 0/30 (0%) | 0/30 (0%) | 0/30 (0%) |
| 3. Shoulder-surfers, distinct hands | 6/30 (20%) | 6/30 (20%) | 6/30 (20%) |
| 4. Shoulder-surfers, similar hands | 30/30 (100%) | 30/30 (100%) | 30/30 (100%) |
| 5. Shoulder-surfers, jerky/hesitant | 29/30 (97%) | 29/30 (97%) | 0/30 (0%) |

| Configuration | FRR | FAR | HTER |
|---|---|---|---|
| Macro gates only | 10.0% | 54.2% | – |
| Macro + hand anatomy | 10.0% | 54.2% | – |
| Full (macro + anatomy + kinematics) | 10.0% | 30.0% | 20.0% |

## 2. Multimodal benchmark (`evaluate_multimodal_security.py`)
30 trials per cohort, 180 trials, 150 impostor attempts.

| Cohort | Face cosine range | Macro only | Gesture + hand biometrics | Face only | Full multimodal |
|---|---|---|---|---|---|
| 1. Genuine (face + gesture) | 0.64-0.84 | 28/30 (93%) | 28/30 (93%) | 30/30 (100%) | 28/30 (93%) |
| 2. Zero-effort impostor | -0.22-0.24 | 0/30 (0%) | 0/30 (0%) | 0/30 (0%) | 0/30 (0%) |
| 3. Shoulder-surfer, distinct hand | -0.15-0.17 | 10/30 (33%) | 10/30 (33%) | 0/30 (0%) | 0/30 (0%) |
| 4. Similar hand, stranger face | -0.16-0.20 | 29/30 (97%) | 29/30 (97%) | 0/30 (0%) | 0/30 (0%) |
| 5. 2-D photo + copied gesture | 0.58-0.78 | 9/30 (30%) | 9/30 (30%) | 30/30 (100%) | 9/30 (30%) |
| 6. Sibling look-alike | 0.41-0.52 | 27/30 (90%) | 27/30 (90%) | 0/30 (0%) | 0/30 (0%) |

| Configuration | FRR | FAR | HTER |
|---|---|---|---|
| Macro gesture only | 6.7% | 50.0% | 28.3% |
| Gesture + hand biometrics | 6.7% | 50.0% | 28.3% |
| Face recognition alone | 0.0% | 20.0% | 10.0% |
| Full multimodal | 6.7% | 6.0% | 6.3% |

## 3. Observations (read directly from the two tables; no further analysis yet)
1. **Hand anatomy rejected no impostor that had passed the gesture gates.** The "macro" and "+ anatomy" columns are identical in both runs, including the distinct-hand cohort (20-35% scale changes): 6/30 and 10/30 accepted.
2. **Kinematics was the only hand check that changed any result**, and only for the jerky cohort (29/30 → 0/30). The similar-hand cohort, which includes an inserted 6-11 frame pause, passed the kinematic check in 30/30 and 29/30 trials.
3. **All 9 multimodal false accepts come from cohort 5** (photo-level face cosine plus copied gesture with a distinct hand), so the full-multimodal FAR of 6.0% is 9/150. This matches the documented limitation that there is no liveness detection.
4. **The docs' benchmark table (FAR 0.0%, FRR 16.7%) does not match this run** (FAR 6.0%, FRR 6.7%). PROJECT_GUIDE.md says that table came from an earlier benchmark version (notes/discrepancies.md #11). Only these current figures may be quoted, labelled SIMULATED.
5. The genuine FRR differs between the two scripts (10.0% vs 6.7%) because they use different genuine-variation seeds (42 vs 5555).

Points 1-2 need investigation before Chapter 5 interprets them: whether the anthropometric tolerance (0.12) is wide relative to the generators' perturbations, or whether the perturbations are partly undone by re-normalisation. No conclusion is drawn here.
