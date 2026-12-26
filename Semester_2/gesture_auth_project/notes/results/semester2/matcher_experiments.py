"""
Matcher experiments on the REAL enrolment recordings (read-only).

Each variant temporarily replaces one piece of the matcher in memory and
re-runs evaluate_real_recordings.evaluate() (leave-one-out genuine trials,
cross-user zero-effort impostor trials, production evaluate_attempt).
Nothing is written to templates/ and no project file is changed.

Run from gesture_auth_project/:
    python notes/results/semester2/matcher_experiments.py [variant ...]
"""
import contextlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, ".")
import evaluate_real_recordings as ev      # noqa: E402
import gesture_compare as gc               # noqa: E402
import gesture_auth as ga                  # noqa: E402
from utils import kinematics as kin        # noqa: E402
from utils.normalize import normalize_temporal  # noqa: E402
from dtaidistance import dtw_ndim          # noqa: E402

TPL = gc.TEMPLATES_DIR


@contextlib.contextmanager
def patched(obj, name, value):
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


# ---------------------------------------------------------------- variants
def thumb_transitions(gesture):
    states = gc.smooth_finger_states(gc.extract_finger_state_sequence(gesture))
    out = []
    for i in range(1, states.shape[0]):
        for f in range(0, 5):                                   # thumb included
            if states[i - 1, f] == 0.0 and states[i, f] == 1.0:
                out.append((f, "up"))
            elif states[i - 1, f] == 1.0 and states[i, f] == 0.0:
                out.append((f, "down"))
    return [t for k, t in enumerate(out) if k == 0 or out[k - 1] != t]


def trim_idle(raw, keep_from=0.03, keep_to=0.97, min_fraction=0.6):
    """Drop still frames at the start / end: keep the span between 3 % and
    97 % of the cumulative landmark motion (at least 60 % of the frames)."""
    raw = np.asarray(raw, float)
    if raw.shape[0] < 10:
        return raw
    step = np.linalg.norm(np.diff(raw[:, :, :2], axis=0), axis=2).sum(axis=1)
    cum = np.concatenate([[0.0], np.cumsum(step)])
    if cum[-1] <= 1e-9:
        return raw
    cum /= cum[-1]
    a = int(np.searchsorted(cum, keep_from))
    b = int(np.searchsorted(cum, keep_to)) + 1
    n = raw.shape[0]
    need = int(np.ceil(min_fraction * n))
    if b - a < need:                                           # widen symmetrically
        extra = need - (b - a)
        a = max(0, a - extra // 2)
        b = min(n, a + need)
        a = max(0, b - need)
    return raw[a:b]


def aligned_pairs(a, b):
    fa = a.reshape(a.shape[0], -1).astype(np.float64)
    fb = b.reshape(b.shape[0], -1).astype(np.float64)
    return dtw_ndim.warping_path(fa, fb)


def aligned_finger_mismatch(a, b):
    sa, sb = gc.extract_finger_state_sequence(a), gc.extract_finger_state_sequence(b)
    path = aligned_pairs(a, b)
    return float(np.mean([np.mean(np.abs(sa[i] - sb[j])) for i, j in path]))


def aligned_segment_max(a, b, n_segments=gc.SEGMENT_COUNT):
    sa, sb = gc.extract_finger_state_sequence(a), gc.extract_finger_state_sequence(b)
    path = aligned_pairs(a, b)
    worst = 0.0
    seg = max(1, len(path) // n_segments)
    for s in range(n_segments):
        part = path[s * seg:(s + 1) * seg if s < n_segments - 1 else len(path)]
        if part:
            worst = max(worst, float(np.mean([np.mean(np.abs(sa[i] - sb[j])) for i, j in part])))
    return worst


def windowed_dtw(a, b, frac=0.25):
    fa = a.reshape(a.shape[0], -1).astype(np.float64)
    fb = b.reshape(b.shape[0], -1).astype(np.float64)
    w = max(abs(fa.shape[0] - fb.shape[0]) + 1, int(round(frac * max(fa.shape[0], fb.shape[0]))))
    return dtw_ndim.distance(fa, fb, window=w)


_savgol = kin.savgol_filter


def savgol_nearest(x, window, poly, axis=0):
    return _savgol(x, window, poly, axis=axis, mode="nearest")


_traj = gc.extract_wrist_trajectory


def trajectory_with_depth(seq, frame_aspect=1.0, target_length=60):
    """Wrist path plus a depth proxy: log of the palm length relative to its
    median (the hand looks bigger when it moves toward the camera)."""
    seq = np.asarray(seq, float)
    base = _traj(seq, frame_aspect, target_length)
    s = seq.copy()
    s[..., 0] *= float(frame_aspect)
    palm = np.linalg.norm(s[:, 9, :2] - s[:, 0, :2], axis=1)
    depth = np.log(np.maximum(palm, 1e-6) / np.median(palm))
    depth = normalize_temporal(depth[:, None, None].repeat(3, axis=2), target_length)[:, 0, 0]
    out = base.copy()
    out[:, 2] = depth
    return out


_spatial = kin.normalize_spatial


def spatial_palm_scale(frame, frame_aspect=1.0):
    """Wrist-centred like normalize_spatial, but scaled by the palm length
    (wrist to middle-finger knuckle, landmark 9) instead of the largest
    wrist distance, which shrinks whenever the fingers curl."""
    f = np.array(frame, dtype=np.float64, copy=True)
    if frame_aspect != 1.0:
        f[:, 0] *= frame_aspect
    f -= f[0].copy()
    palm = np.linalg.norm(f[9])
    if palm > 1e-6:
        f /= palm
    return f


def run(variant, users):
    stack = contextlib.ExitStack()
    with stack:
        if variant == "thumb":
            stack.enter_context(patched(gc, "extract_finger_transitions", thumb_transitions))
        elif variant == "trim":
            orig = ev.load_recordings

            def load_trimmed(u, d):
                rec = orig(u, d)
                if rec is not None:
                    rec["raws"] = [trim_idle(r) for r in rec["raws"]]
                return rec
            stack.enter_context(patched(ev, "load_recordings", load_trimmed))
        elif variant == "align":
            stack.enter_context(patched(gc, "compute_finger_state_mismatch", aligned_finger_mismatch))
            stack.enter_context(patched(gc, "compute_segment_max_mismatch", aligned_segment_max))
        elif variant == "window":
            stack.enter_context(patched(gc, "compute_dtw_distance", windowed_dtw))
        elif variant == "kinedge":
            stack.enter_context(patched(kin, "savgol_filter", savgol_nearest))
        elif variant == "depth":
            stack.enter_context(patched(gc, "extract_wrist_trajectory", trajectory_with_depth))
            stack.enter_context(patched(ga, "extract_wrist_trajectory", trajectory_with_depth))
        elif variant == "kinpalm":
            stack.enter_context(patched(kin, "normalize_spatial", spatial_palm_scale))
        elif variant.startswith("trajfloor"):
            stack.enter_context(patched(gc, "MIN_TRAJECTORY_THRESHOLD", float(variant[9:])))
        elif variant.startswith("floor"):
            # compute_threshold_details binds min_threshold=MIN_THRESHOLD when it is
            # defined, so the default argument is replaced (the trajectory gate
            # passes its own floor explicitly and is unaffected).
            floor = float(variant[5:])
            orig_ctd = gc.compute_threshold_details

            def ctd(pairwise, min_threshold=floor):
                return orig_ctd(pairwise, min_threshold=min_threshold)
            stack.enter_context(patched(gc, "compute_threshold_details", ctd))
        elif variant != "base":
            raise SystemExit(f"unknown variant {variant}")
        with contextlib.redirect_stdout(open(os.devnull, "w")):
            used, rows = ev.evaluate(users, TPL)
    return ev.summarise(rows, used), rows


if __name__ == "__main__":
    variants = sys.argv[1:] or ["base", "thumb", "trim", "align", "window", "kinedge", "depth",
                                "kinpalm", "floor1.5"]
    users = gc.list_registered_users()
    for v in variants:
        s, rows = run(v, users)
        g, im = s["genuine"]["granted"], s["impostor"]["granted"]
        five = [r for r in rows if r["target"] in ev.CONFIRMED_DISTINCT and r["probe"] in ev.CONFIRMED_DISTINCT]
        g5 = sum(r["granted"] for r in five if r["kind"] == "genuine")
        print(f"{v:<10} genuine {g['k']}/{g['n']} ({g['pct']} %, CI {g['ci95']})  impostor {im['k']}/{im['n']}"
              f"   | 5 confirmed users: genuine {g5}/25   reasons {dict(s['rejection_reasons'])}", flush=True)
        with open(f"notes/results/semester2/matcher_exp_{v}.json", "w") as f:
            json.dump({"variant": v, "summary": s, "trials": rows}, f, indent=1,
                      default=lambda o: dict(o) if hasattr(o, "items") else str(o))
