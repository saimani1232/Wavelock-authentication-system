"""
Handedness (chirality) analysis on the REAL enrolment recordings (read-only).

For one frame, z of (index knuckle - wrist) x (pinky knuckle - wrist) in
image coordinates (x scaled by the frame aspect) has one sign for a right
palm facing the camera and the other for a left palm (or a right hand seen
from the back). A pose-normalised template cannot tell a hand from its
mirror image, so this asks: is the sign stable within each user's recordings,
and would it ever separate users?

Prints aggregates only (fraction of frames with a positive sign per
recording). Run from gesture_auth_project/:
    python notes/results/semester2/handedness_analysis.py
"""
import json
import sys

import numpy as np

sys.path.insert(0, ".")
import evaluate_real_recordings as ev      # noqa: E402
import gesture_compare as gc               # noqa: E402


def chirality_fraction(raw, aspect=1.0):
    raw = np.asarray(raw, float)
    a = (raw[:, 5, :2] - raw[:, 0, :2]) * [aspect, 1.0]
    b = (raw[:, 17, :2] - raw[:, 0, :2]) * [aspect, 1.0]
    z = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    return float(np.mean(z > 0))


if __name__ == "__main__":
    out = {}
    for user in gc.list_registered_users():
        rec = ev.load_recordings(user, gc.TEMPLATES_DIR)
        if rec is None:
            continue
        aspect = rec["aspect"]
        fr = [round(chirality_fraction(r, aspect), 3) for r in rec["raws"]]
        out[user] = fr
        flips = sum(1 for f in fr if 0.1 < f < 0.9)
        print(f"{user:<8} positive-sign fraction per recording {fr}   mixed recordings {flips}/5")
    with open("notes/results/semester2/handedness_analysis.json", "w") as f:
        json.dump(out, f, indent=1)
