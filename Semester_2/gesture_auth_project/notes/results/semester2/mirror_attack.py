"""
Mirrored-hand probe on the REAL enrolment recordings (read-only).

Each user's own five recordings are mirrored (x -> 1 - x: the other hand, or
a horizontally flipped video) and presented to a profile built from the
same five recordings in a temporary folder. This tests whether the existing
gates already reject a mirror image, which decides whether a separate
handedness gate is worth adding. The probes reuse the enrolment recordings,
so this is the most favourable case for the attacker.

Run from gesture_auth_project/:
    python notes/results/semester2/mirror_attack.py
"""
import collections
import json
import os
import shutil
import sys
import tempfile

import numpy as np

sys.path.insert(0, ".")
import evaluate_real_recordings as ev      # noqa: E402
import gesture_compare as gc               # noqa: E402

if __name__ == "__main__":
    rows = []
    tmp = tempfile.mkdtemp(prefix="wl_mirror_")
    try:
        for user in (sys.argv[1:] or gc.list_registered_users()):
            rec = ev.load_recordings(user, gc.TEMPLATES_DIR)
            if rec is None:
                continue
            profile = ev.build_profile(tmp, "u" + user.replace(".", "_"), rec["raws"],
                                       rec["aspect"], "current")
            for k, raw in enumerate(rec["raws"]):
                mirrored = np.asarray(raw, float).copy()
                mirrored[:, :, 0] = 1.0 - mirrored[:, :, 0]
                t = ev.run_trial(profile, mirrored, rec["aspect"])
                rows.append({"user": user, "recording": k + 1, "granted": t["granted"],
                             "reason": t["reason"]})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    granted = sum(r["granted"] for r in rows)
    reasons = collections.Counter(r["reason"] for r in rows)
    print(f"mirrored own recordings accepted: {granted}/{len(rows)}")
    print("rejection reasons:", dict(reasons))
    with open(os.environ.get("WL_OUT", "notes/results/semester2/mirror_attack.json"), "w") as f:
        json.dump({"granted": granted, "trials": rows}, f, indent=1)
