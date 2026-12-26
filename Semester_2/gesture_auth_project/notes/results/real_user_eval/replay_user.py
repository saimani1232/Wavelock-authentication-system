"""Per-user version of far_audit/audit_replay.py (usage: replay_user.py out.json USER). Forensic replay of evaluate_multimodal_security.py: same seeds, same call order,
per-trial gate values. Read-only: imports project code, writes JSON to argv[1]."""
import sys, json
import numpy as np
sys.path.insert(0, ".")
import evaluate_multimodal_security as ems
from evaluate_biometric_security import (load_benchmark_user, generate_genuine_variations,
    generate_distinct_hand_impostors, generate_similar_hand_impostors)
from cohort_library import generate_cohort_library
from gesture_compare import authenticate_with_details
from utils.face_auth import classify_face_score

user = load_benchmark_user(["--user", sys.argv[2]])
T = user["templates"]; N = ems.N_TRIALS
rng = np.random.RandomState(2026)
master = ems.random_unit_embedding(rng)
lib = generate_cohort_library()
rand_g = (lib * (N // len(lib) + 1))[:N]
cohorts = {   # identical construction order to ems.main (rng consumed in this order)
 "1_genuine": (ems.face_cohort(master, N, rng, ems.GENUINE_COSINE), generate_genuine_variations(T, N, seed=5555), True),
 "2_zero_effort": (ems.face_cohort(master, N, rng), rand_g, False),
 "3_distinct_hand": (ems.face_cohort(master, N, rng), generate_distinct_hand_impostors(T, N, seed=6666), False),
 "4_similar_hand": (ems.face_cohort(master, N, rng), generate_similar_hand_impostors(T, N, seed=7777), False),
 "5_photo_copied": (ems.face_cohort(master, N, rng, ems.PHOTO_COSINE), generate_distinct_hand_impostors(T, N, seed=9999), False),
 "6_lookalike": (ems.face_cohort(master, N, rng, ems.LOOKALIKE_COSINE), generate_similar_hand_impostors(T, N, seed=8888), False),
}
rows = []
for name, (faces, hands, gen) in cohorts.items():
    for k, (f, h) in enumerate(zip(faces, hands)):
        sim = float(np.dot(master, f)); fp, fc, fr = classify_face_score(sim)
        g, dist, bi, d = authenticate_with_details(h, T, user["threshold"], user["fst"], user["tt"],
            user["st"], user["anthro_prof"], user["kin_prof"], face_match=fp, face_confidence=fc,
            face_details={"score": sim, "reason": fr})
        ad = d["anthropometric_details"]; kd = d["kinematic_details"]
        rows.append(dict(cohort=name, k=k, genuine=gen, source_template=k % len(T), best_template=bi,
            granted=bool(g), face_sim=round(sim, 3), face_pass=bool(fp), dtw=round(dist, 3),
            theta=user["threshold"], dtw_per_template=[round(c["distance"], 3) for c in d["comparisons"]],
            passes_macro=d["passes_macro"], finger=round(d["finger_state_mismatch"], 3),
            transition=round(d["transition_dissimilarity"], 3), segment=round(d["segment_max_mismatch"], 3),
            fused=round(d["fused_score"], 3), anthro_match=bool(d["anthropometric_match"]),
            anthro_conf=round(d["anthropometric_confidence"], 3), anthro_mean_dev=ad["mean_deviation"],
            anthro_devs=[ad[x] for x in ("palm_aspect", "diag_idx", "diag_pky", "idx_to_palm", "thumb_to_idx")],
            anthro_passing=ad["passing_features"], kin_match=bool(d["kinematic_match"]),
            jerk_ratio=kd["jerk_ratio"], rhythm=kd["rhythm_distance"], dwell=kd["max_mid_dwell"],
            allowed_dwell=kd["allowed_dwell"], soft_consensus=bool(d["soft_consensus_used"]),
            reason=d["failure_reason"]))
json.dump(dict(threshold=user["threshold"], fst=user["fst"], tt=user["tt"], st=user["st"],
               anthro_tol=user["anthro_prof"]["tolerance"], kin=user["kin_prof"], rows=rows),
          open(sys.argv[1], "w"), indent=1)
for c in cohorts:
    r = [x for x in rows if x["cohort"] == c]
    print(f"{c:16s} granted {sum(x['granted'] for x in r):2d}/30  macro {sum(x['passes_macro'] for x in r):2d}"
          f"  anthro {sum(x['anthro_match'] for x in r):2d}  kin {sum(x['kin_match'] for x in r):2d}"
          f"  soft {sum(x['soft_consensus'] for x in r):2d}  best==source {sum(x['best_template']==x['source_template'] for x in r):2d}")
