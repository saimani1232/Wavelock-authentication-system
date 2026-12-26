"""
Timing-shift probe on the REAL enrolment recordings (read-only, SIMULATED shift).

Hypothesis (2026-10-19, lm / new sign-in failures): at sign-in the recording
starts automatically after the liveness check, so the same gesture may start
earlier or later inside the fixed recording window than at registration.

Leave-one-out: a profile is built from four recordings (temporary folder);
the fifth is shifted and presented. "late s": the first frame is held for
s frames and the end is cut (the window length stays the same); "early s":
the first s frames are cut and the last frame is held. Matcher variants from
matcher_experiments.py are applied in memory.

Run from gesture_auth_project/:
    python notes/results/semester2/timing_shift.py [user ...]
"""
import collections
import contextlib
import json
import os
import shutil
import sys
import tempfile

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "notes/results/semester2")
import evaluate_real_recordings as ev      # noqa: E402
import gesture_compare as gc               # noqa: E402
import matcher_experiments as mx           # noqa: E402

SHIFTS = [0, 4, 8, 12]                     # frames (about 0.25 / 0.5 / 0.75 s at 16 fps)
VARIANTS_TO_RUN = tuple(os.environ.get("WL_VARIANTS", "base,align,trim,trimcode").split(","))  # trimcode = the implemented trim


def shifted(raw, s, late=True):
    raw = np.asarray(raw, float)
    if s == 0:
        return raw
    n = raw.shape[0]
    if late:
        return np.concatenate([np.repeat(raw[:1], s, axis=0), raw[:n - s]])
    return np.concatenate([raw[s:], np.repeat(raw[-1:], s, axis=0)])


def variant_ctx(name):
    stack = contextlib.ExitStack()
    if name == "align":
        stack.enter_context(mx.patched(gc, "compute_finger_state_mismatch", mx.aligned_finger_mismatch))
        stack.enter_context(mx.patched(gc, "compute_segment_max_mismatch", mx.aligned_segment_max))
    return stack


def run(user, variant):
    rec = ev.load_recordings(user, gc.TEMPLATES_DIR)
    raws, aspect = rec["raws"], rec["aspect"]
    if variant == "trim":
        raws = [mx.trim_idle(r) for r in raws]
    ev_variant = "trim" if variant == "trimcode" else "current"   # trimcode: the implemented trim
    rows = []
    tmp = tempfile.mkdtemp(prefix="wl_shift_")
    try:
        with variant_ctx(variant):
            for k in range(len(raws)):
                rest = [r for i, r in enumerate(raws) if i != k]
                profile = ev.build_profile(tmp, f"u{k}", rest, aspect, ev_variant)
                for late in (True, False):
                    for s in SHIFTS:
                        if s == 0 and not late:
                            continue
                        probe = shifted(rec["raws"][k], s, late)
                        if variant == "trim":
                            probe = mx.trim_idle(probe)
                        res = ev.evaluate_attempt(list(probe), [], aspect, profile)
                        rows.append({"rec": k + 1, "shift": ("late " if late else "early ") + str(s),
                                     "granted": bool(res["granted"]), "reason": res["reason"]})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return rows


if __name__ == "__main__":
    users = sys.argv[1:] or ["new", "lm"]
    out = {}
    for user in users:
        for variant in VARIANTS_TO_RUN:
            rows = run(user, variant)
            by = collections.OrderedDict()
            for r in rows:
                by.setdefault(r["shift"], []).append(r)
            line = "  ".join(f"{sh}: {sum(x['granted'] for x in rs)}/{len(rs)}" for sh, rs in by.items())
            print(f"{user:<5} {variant:<6} {line}", flush=True)
            fails = collections.Counter(r["reason"] for r in rows if not r["granted"])
            print(f"        rejections: {dict(fails.most_common(4))}", flush=True)
            out[f"{user}/{variant}"] = rows
    with open(os.environ.get("WL_OUT", "notes/results/semester2/timing_shift.json"), "w") as f:
        json.dump(out, f, indent=1)
