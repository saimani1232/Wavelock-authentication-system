"""
DTW threshold floor vs the SIMULATED attack benchmark (read-only).

Runs evaluate_biometric_security.main() for the users whose DTW threshold
is set by the MIN_THRESHOLD floor (2.0), once with the floor at 2.0 and
once at 1.5. The threshold of the enrolled profile and of every held-out
genuine profile is recalibrated with the given floor in memory; nothing is
written. Prints the per-attack acceptance block of each run.

Run from gesture_auth_project/:
    python notes/results/semester2/floor_benchmark.py [user ...]
"""
import contextlib
import io
import sys

sys.path.insert(0, ".")
import evaluate_biometric_security as ebs   # noqa: E402
import gesture_compare as gc                # noqa: E402

ORIG = gc.compute_threshold_details


def run(user, floor):
    def ctd(pairwise, min_threshold=floor):
        return ORIG(pairwise, min_threshold=min_threshold)

    def user_threshold(username, templates_dir=gc.TEMPLATES_DIR):
        templates = gc.load_all_user_templates(username, templates_dir)
        return ctd(gc.compute_pairwise_distances(templates))["threshold"]

    saved = (gc.compute_threshold_details, ebs.load_user_threshold, sys.argv)
    gc.compute_threshold_details = ctd
    ebs.load_user_threshold = user_threshold
    sys.argv = ["evaluate_biometric_security.py", "--user", user]
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            ebs.main()
    finally:
        gc.compute_threshold_details, ebs.load_user_threshold, sys.argv = saved
    text = out.getvalue()
    start = text.find("ACCEPTANCE RATES PER ATTACK")
    return text[start:start + 1600]


if __name__ == "__main__":
    for user in sys.argv[1:] or ["res", "lm", "ui"]:
        for floor in (2.0, 1.5):
            print(f"===== {user}  floor {floor} =====")
            print(run(user, floor))
