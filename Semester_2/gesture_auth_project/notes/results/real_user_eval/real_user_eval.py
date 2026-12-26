"""Real-data evaluation on the five enrolled profiles (MEASURED, enrollment recordings).

Read-only with respect to the project: imports project code, builds temporary profiles
in a temp folder, never writes to templates/. Run from gesture_auth_project/:
    python notes/results/real_user_eval/real_user_eval.py out.json

A. Genuine, leave-one-out: each recording of user u is authenticated against a profile
   calibrated from u's other four recordings (face stage off).
B. Zero-effort impostors: each recording of user v is authenticated against the profile of
   every other user u, calibrated from all five of u's recordings (face stage off).
For every trial the production path gesture_auth.evaluate_attempt() is used, and the
trajectory-only baseline (accept iff min_j DTW(live, T_j) <= tau_DTW, as in AirAuth-style
DTW matching) is computed from the same comparisons.
"""
import json
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, ".")
from gesture_compare import save_registration, load_user_profile, POSE_METHOD_LEGACY  # noqa: E402
from gesture_auth import evaluate_attempt                                             # noqa: E402

USERS = ["lib", "res", "saimani", "test", "umesh"]
TPL = "templates"


def load(u):
    cfg = json.load(open(os.path.join(TPL, u, "config.json")))
    pose = [np.load(os.path.join(TPL, u, f"gesture_{k}.npy")) for k in range(1, 6)]
    raw = [np.load(os.path.join(TPL, u, f"gesture_{k}_raw.npy")) for k in range(1, 6)]
    return pose, raw, float(cfg.get("frame_aspect") or 4 / 3)


def profile(tmp, name, pose, raw, aspect):
    save_registration(name, pose, templates_dir=tmp, raw_samples=raw, frame_aspect=aspect,
                      pose_method=POSE_METHOD_LEGACY)
    p = load_user_profile(name, tmp)
    p["face_embedding"] = None                     # face stage off: no face frames are stored
    return p


def trial(p, raw, aspect):
    r = evaluate_attempt(list(raw), [], aspect, p)
    d = r["details"]
    dmin = min(c["distance"] for c in d["comparisons"])
    return dict(granted=r["granted"], macro=bool(d["passes_macro"]),
                anthro=bool(d["anthropometric_match"]), kin=bool(d["kinematic_match"]),
                dtw_min=round(dmin, 4), tau=p["threshold"], dtw_only=bool(dmin <= p["threshold"]),
                reason=r["reason"], frames=len(raw))


data = {u: load(u) for u in USERS}
rows = []
with tempfile.TemporaryDirectory() as tmp:
    for u in USERS:
        pose, raw, asp = data[u]
        for i in range(5):                                  # A. genuine leave-one-out
            keep = [k for k in range(5) if k != i]
            p = profile(tmp, f"{u}_loo{i}", [pose[k] for k in keep], [raw[k] for k in keep], asp)
            rows.append(dict(kind="genuine", target=u, probe=u, rec=i + 1, **trial(p, raw[i], asp)))
        p_full = profile(tmp, f"{u}_full", pose, raw, asp)  # B. zero-effort impostors
        for v in USERS:
            if v == u:
                continue
            _, raw_v, asp_v = data[v]
            for j in range(5):
                rows.append(dict(kind="impostor", target=u, probe=v, rec=j + 1,
                                 **trial(p_full, raw_v[j], asp_v)))

json.dump(rows, open(sys.argv[1], "w"), indent=1)
for kind in ("genuine", "impostor"):
    r = [x for x in rows if x["kind"] == kind]
    print(f"{kind:9s} n={len(r):3d}  granted {sum(x['granted'] for x in r):3d}  "
          f"gesture gates {sum(x['macro'] for x in r):3d}  DTW-only {sum(x['dtw_only'] for x in r):3d}  "
          f"anthro {sum(x['anthro'] for x in r):3d}  kin {sum(x['kin'] for x in r):3d}")
for u in USERS:
    g = [x for x in rows if x["kind"] == "genuine" and x["target"] == u]
    im = [x for x in rows if x["kind"] == "impostor" and x["target"] == u]
    print(f"  {u:8s} genuine {sum(x['granted'] for x in g)}/5 (DTW-only {sum(x['dtw_only'] for x in g)}/5)  "
          f"impostor granted {sum(x['granted'] for x in im)}/20 (DTW-only {sum(x['dtw_only'] for x in im)}/20)")
