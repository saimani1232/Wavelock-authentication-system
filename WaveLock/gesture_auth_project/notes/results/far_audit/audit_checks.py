"""Targeted checks (read-only). argv[1] = replay.json from audit_replay.py."""
import sys, json
import numpy as np
sys.path.insert(0, ".")
from evaluate_biometric_security import load_benchmark_user
from gesture_compare import (authenticate_with_details, compute_pairwise_distances,
                             compute_threshold_details, load_all_user_templates)
from utils.anthropometrics import (extract_gesture_anthropometric_signature,
                                   calibrate_anthropometric_profile, compare_anthropometric_signatures)
from utils.kinematics import extract_velocity_profile, extract_mid_gesture_dwell

D = json.load(open(sys.argv[1])); R = D["rows"]
user = load_benchmark_user(["--user", "res"]); T = user["templates"]

print("=== C1. DTW threshold: calibrated value vs floor ===")
det = compute_threshold_details(compute_pairwise_distances(T), min_threshold=0.0)
print(f"pairwise genuine (real enrolment) DTW: min {min(compute_pairwise_distances(T)):.3f} max {det['max_pairwise_distance']:.3f}")
print(f"calibrated candidate without floor: {det['threshold']:.4f}; stored threshold (floor MIN_THRESHOLD): {user['threshold']}")

print("\n=== C2. Real enrolment anatomical variation (leave-one-out, MEASURED from res templates) ===")
loo = []
for i in range(len(T)):
    prof = calibrate_anthropometric_profile([t for j, t in enumerate(T) if j != i])
    sig = extract_gesture_anthropometric_signature(T[i])
    _, _, d = compare_anthropometric_signatures(sig, prof["baseline"], prof["tolerance"])
    loo.append([d[k] for k in ("palm_aspect", "diag_idx", "diag_pky", "idx_to_palm", "thumb_to_idx")])
loo = np.array(loo)
print("per-feature max relative deviation, held-out template vs other 4:", np.round(loo.max(0), 4))
print("largest single-feature deviation over all held-out templates:", round(float(loo.max()), 4))

print("\n=== C3. Sensitivity: same 180 trials with the un-floored DTW threshold ===")
import evaluate_multimodal_security as ems  # rebuild identical cohorts
from evaluate_biometric_security import (generate_genuine_variations, generate_distinct_hand_impostors,
                                         generate_similar_hand_impostors)
from cohort_library import generate_cohort_library
from utils.face_auth import classify_face_score
N = ems.N_TRIALS; rng = np.random.RandomState(2026); master = ems.random_unit_embedding(rng)
lib = generate_cohort_library(); rand_g = (lib * (N // len(lib) + 1))[:N]
C = [("1_genuine", ems.face_cohort(master, N, rng, ems.GENUINE_COSINE), generate_genuine_variations(T, N, seed=5555)),
     ("2_zero_effort", ems.face_cohort(master, N, rng), rand_g),
     ("3_distinct_hand", ems.face_cohort(master, N, rng), generate_distinct_hand_impostors(T, N, seed=6666)),
     ("4_similar_hand", ems.face_cohort(master, N, rng), generate_similar_hand_impostors(T, N, seed=7777)),
     ("5_photo_copied", ems.face_cohort(master, N, rng, ems.PHOTO_COSINE), generate_distinct_hand_impostors(T, N, seed=9999)),
     ("6_lookalike", ems.face_cohort(master, N, rng, ems.LOOKALIKE_COSINE), generate_similar_hand_impostors(T, N, seed=8888))]
theta_cal = det["threshold"]
for name, faces, hands in C:
    acc = macro = 0
    for f, h in zip(faces, hands):
        s = float(np.dot(master, f)); fp, fc, fr = classify_face_score(s)
        g, _, _, d = authenticate_with_details(h, T, theta_cal, user["fst"], user["tt"], user["st"],
            user["anthro_prof"], user["kin_prof"], face_match=fp, face_confidence=fc,
            face_details={"score": s, "reason": fr})
        acc += g; macro += d["passes_macro"]
    print(f"{name:16s} theta={theta_cal:.3f}: macro {macro:2d}/30, granted {acc:2d}/30")

print("\n=== C4. Anatomy rule: which rows would a per-feature limit reject? (offline, recorded deviations) ===")
tol = D["anthro_tol"]
for lim_name, lim in (("current: mean<=tol AND >=4/5 within 2.2*tol", None), ("all 5 within 2.2*tol", 2.2 * tol), ("all 5 within tol", tol)):
    out = {}
    for c in ("1_genuine", "3_distinct_hand", "5_photo_copied", "4_similar_hand", "6_lookalike"):
        rows = [r for r in R if r["cohort"] == c]
        if lim is None:
            out[c] = sum(r["anthro_match"] for r in rows)
        else:
            out[c] = sum(r["anthro_match"] and max(r["anthro_devs"]) <= lim for r in rows)
    print(f"{lim_name:45s}", out)
print("cohort-5 granted rows that would fail 'all 5 within 2.2*tol':",
      sum(r["granted"] and max(r["anthro_devs"]) > 2.2 * tol for r in R if r["cohort"] == "5_photo_copied"), "/ 9")
print("cohort-5 granted rows that would fail 'all 5 within tol':",
      sum(r["granted"] and max(r["anthro_devs"]) > tol for r in R if r["cohort"] == "5_photo_copied"), "/ 9")

print("\n=== C5. Does the simulated hesitation pause survive the generator's own noise? ===")
base = T[0].copy(); frozen = base.copy(); frozen[20:30] = frozen[20]
for label, g in (("freeze, no noise", frozen),
                 ("freeze + noise 0.005 (as generate_similar_hand_impostors)",
                  frozen + np.random.RandomState(0).normal(0, 0.005, frozen.shape))):
    v = extract_velocity_profile(g)
    print(f"{label:58s} mean v {v.mean():.4f}; stillness cut {0.2 * v.mean():.4f}; "
          f"mean v inside pause {v[20:29].mean():.4f}; detected dwell {extract_mid_gesture_dwell(g)} frames "
          f"(allowed {user['kin_prof']['max_allowed_dwell']})")
print("dwell of the 5 enrolment templates:", [extract_mid_gesture_dwell(t) for t in T])
