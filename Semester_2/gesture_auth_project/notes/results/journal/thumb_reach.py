"""Sideways thumb reach beyond the index knuckle (palm widths) on every frame of
the five confirmed participants' enrolment recordings (aggregates only).
Run from gesture_auth_project/: python notes/results/journal/thumb_reach.py"""
import json, sys
import numpy as np
sys.path.insert(0, ".")
import evaluate_real_recordings as ev
vals = {}
for u in ev.CONFIRMED_DISTINCT:
    rec = ev.load_recordings(u, ev.TEMPLATES_DIR)
    v = []
    for r in rec["raws"]:
        for f in r:
            p = np.asarray(f)[:, :2] * [rec["aspect"], 1.0]
            w = p[5] - p[17]; width = np.linalg.norm(w)
            v.append(float(np.dot(p[4] - p[5], w / width) / width))
    vals[u] = v
allv = np.concatenate([np.array(v) for v in vals.values()])
edges = np.round(np.arange(-1.2, 1.61, 0.1), 2)
hist, _ = np.histogram(allv, bins=edges)
res = {"frames": int(allv.size), "percentiles_1_5_25_50_75_95_99": np.round(np.percentile(allv, [1, 5, 25, 50, 75, 95, 99]), 3).tolist(),
       "between_0.1_and_0.6": int(((allv > 0.1) & (allv < 0.6)).sum()), "above_0.4": int((allv > 0.4).sum()),
       "hist_edges": edges.tolist(), "hist_counts": hist.tolist(), "values": [round(x, 4) for x in allv.tolist()]}
print({k: v for k, v in res.items() if k not in ("values", "hist_edges", "hist_counts")})
json.dump(res, open("notes/results/journal/thumb_reach.json", "w"))
