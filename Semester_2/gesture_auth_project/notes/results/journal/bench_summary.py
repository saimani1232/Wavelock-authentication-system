"""Sum the per-participant SIMULATED benchmark tables (bench_hand_<u>.txt,
bench_multi_<u>.txt) over the five confirmed participants; 95 % Clopper-Pearson.
Run from gesture_auth_project/: python notes/results/journal/bench_summary.py"""
import json, re
from scipy.stats import beta
USERS = ["lib", "res", "saimani", "test", "umesh"]
def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return [round(100 * lo, 1), round(100 * hi, 1)]
def table(path):
    rows = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*(\d)\. ([^|]+?)\s*\|(.*)$", line)
        if m and "/30" in m.group(3):
            cells = [c for c in m.group(3).split("|")]
            counts = [int(x) for x in re.findall(r"(\d+)/30", m.group(3))]
            rows[m.group(1) + ". " + m.group(2).strip()] = counts
    return rows
out = {}
for kind, cols in (("hand", ["gates", "+anatomy", "full"]), ("multi", ["gesture gates", "gesture+hand", "face only", "full"])):
    tot, per_user = {}, {}
    for u in USERS:
        t = table(f"notes/results/journal/bench_{kind}_{u}.txt")
        per_user[u] = t
        for cohort, counts in t.items():
            tot.setdefault(cohort, [0] * len(counts))
            tot[cohort] = [a + b for a, b in zip(tot[cohort], counts)]
    n = 30 * len(USERS)
    out[kind] = {c: {"columns": cols, "accepted": v, "n": n, "ci95_last": cp(v[-1], n),
                     "per_user_last": {u: per_user[u][c][-1] for u in USERS}} for c, v in tot.items()}
    print(f"== {kind} (columns: {cols}; n={n})")
    for c, d in out[kind].items():
        print(f"  {c:<40} {d['accepted']}  CI(last) {d['ci95_last']}  per user {d['per_user_last']}")
json.dump(out, open("notes/results/journal/bench_summary.json", "w"), indent=1)
