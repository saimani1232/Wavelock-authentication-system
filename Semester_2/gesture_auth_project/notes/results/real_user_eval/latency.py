"""Matching latency of gesture_auth.evaluate_attempt on stored real recordings (face stage off).
Excludes camera capture and MediaPipe/YuNet/SFace inference (landmarks are pre-recorded).
Run from gesture_auth_project/: python notes/results/real_user_eval/latency.py"""
import sys, time, json, os, tempfile, statistics
import numpy as np
sys.path.insert(0, ".")
from gesture_compare import save_registration, load_user_profile, POSE_METHOD_LEGACY
from gesture_auth import evaluate_attempt
USERS = ["lib", "res", "saimani", "test", "umesh"]
times = []
with tempfile.TemporaryDirectory() as tmp:
    for u in USERS:
        pose = [np.load(f"templates/{u}/gesture_{k}.npy") for k in range(1, 6)]
        raw = [np.load(f"templates/{u}/gesture_{k}_raw.npy") for k in range(1, 6)]
        save_registration(u, pose, templates_dir=tmp, raw_samples=raw, frame_aspect=4 / 3,
                          pose_method=POSE_METHOD_LEGACY)
        p = load_user_profile(u, tmp); p["face_embedding"] = None
        for v in USERS:
            for k in range(1, 6):
                r = list(np.load(f"templates/{v}/gesture_{k}_raw.npy"))
                evaluate_attempt(r, [], 4 / 3, p)                    # warm-up
                t0 = time.perf_counter(); evaluate_attempt(r, [], 4 / 3, p)
                times.append(1000 * (time.perf_counter() - t0))
times.sort()
print(f"n={len(times)} median {statistics.median(times):.1f} ms, "
      f"p95 {times[int(0.95 * len(times)) - 1]:.1f} ms, max {times[-1]:.1f} ms")
