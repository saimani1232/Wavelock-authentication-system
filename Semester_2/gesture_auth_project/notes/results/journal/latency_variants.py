"""Matching latency of gesture_auth.evaluate_attempt (face stage off) for the
current and the trimmed matcher, on the stored recordings of the five confirmed
participants. Excludes capture and MediaPipe / YuNet / SFace inference.
Run from gesture_auth_project/: python notes/results/journal/latency_variants.py"""
import json, shutil, statistics, sys, tempfile, time
sys.path.insert(0, ".")
import evaluate_real_recordings as ev
from gesture_auth import evaluate_attempt
USERS = ev.CONFIRMED_DISTINCT
out = {}
for variant in ("current", "trim"):
    times = []
    tmp = tempfile.mkdtemp(prefix="wl_lat_")
    try:
        recs = {u: ev.load_recordings(u, ev.TEMPLATES_DIR) for u in USERS}
        for u in USERS:
            p = ev.build_profile(tmp, "p" + u, recs[u]["raws"], recs[u]["aspect"], variant)
            for v in USERS:
                for r in recs[v]["raws"]:
                    evaluate_attempt(list(r), [], recs[v]["aspect"], p)          # warm-up
                    t0 = time.perf_counter(); evaluate_attempt(list(r), [], recs[v]["aspect"], p)
                    times.append(1000 * (time.perf_counter() - t0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    times.sort()
    out[variant] = {"n": len(times), "median_ms": round(statistics.median(times), 1),
                    "p95_ms": round(times[int(0.95 * len(times)) - 1], 1), "max_ms": round(times[-1], 1)}
    print(variant, out[variant], flush=True)
json.dump(out, open("notes/results/journal/latency_variants.json", "w"), indent=1)
