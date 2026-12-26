"""Figures of the WaveLock journal paper (IEEE two-column: 8.8 cm column, 18.2 cm page).

Data figures read the result files in notes/results/journal/ (written by the
experiment scripts); diagrams follow the code (gesture_compare.py,
gesture_auth.py, utils/liveness.py, web_backend/service.py). Reuses the drawing
helpers and the validated palette of report/scripts/make_figures.py.
Run from anywhere: python docs/journal/figures/make_journal_figures.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RES = os.path.join(PROJECT, "notes", "results", "journal")
sys.path.insert(0, os.path.join(PROJECT, "report", "scripts"))
import make_figures as mf                      # noqa: E402
import matplotlib.pyplot as plt                # noqa: E402
from matplotlib.patches import Patch           # noqa: E402
import numpy as np                             # noqa: E402

box, arrow, poly_arrow, tint = mf.box, mf.arrow, mf.poly_arrow, mf.tint
F, G, H, L = mf.FACE_C, mf.GEST_C, mf.HAND_C, mf.YELLOW     # face, gesture, hand, liveness
N = "#f4f3ef"
CM = mf.CM


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"{name}.{ext}"), dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ======================================================================= 1. architecture
def fig_architecture():
    W, Hh = 18.2, 9.0
    fig, ax = mf.canvas(W, Hh)
    fs = 7.0

    # column 1: capture and liveness
    box(ax, 0.1, 7.55, 3.2, 1.0, "RGB webcam\n640 × 480 requested", N, fs=fs)
    box(ax, 0.1, 5.75, 3.2, 1.35, "Liveness challenge\nshow $n$ fingers (all five count),\nturn head left / right", tint(L), L, fs=fs)
    box(ax, 0.1, 4.25, 3.2, 1.05, "Ready: the user starts\nthe 3 s recording (≤ 20 s)", tint(L), L, fs=fs)
    box(ax, 0.1, 2.45, 3.2, 1.35, "MediaPipe Hands\n21 landmarks $(x, y, z)$\nper frame, $N$ frames", tint(G), G, fs=fs)
    box(ax, 0.1, 0.35, 3.2, 1.6, "YuNet + SFace\n128-D embedding;\nmost frontal challenge\nface bound to the profile", tint(F), F, fs=fs)
    arrow(ax, (1.7, 7.55), (1.7, 7.1))
    arrow(ax, (1.7, 5.75), (1.7, 5.3))
    arrow(ax, (1.7, 4.25), (1.7, 3.8))

    # column 2: preprocessing
    box(ax, 3.8, 6.55, 3.3, 1.4, "Temporal trim\nkeep 3–97 % of the\nlandmark motion (≥ 60 %)", tint(G), G, fs=fs)
    box(ax, 3.8, 4.75, 3.3, 1.25, "Pose normalisation\nwrist origin, unit sphere,\n$T = 60$: $\\mathbf{X}_{norm}$", tint(G), G, fs=fs)
    box(ax, 3.8, 3.05, 3.3, 1.25, "Wrist path\nmean-centred, in palm\nlengths, $T = 60$", tint(G), G, fs=fs)
    box(ax, 3.8, 1.35, 3.3, 1.25, "Kinematic sequence\nSavitzky–Golay +\ncubic resampling", tint(H), H, fs=fs)
    # MediaPipe -> trim; trim -> bus at x = 7.35 -> the three streams' outputs are on the right;
    # the streams take the trimmed recording from a bus on their left (x = 3.6)
    poly_arrow(ax, [(3.3, 3.4), (3.5, 3.4), (3.5, 7.25), (3.8, 7.25)])
    ax.plot([5.45, 5.45, 3.65, 3.65], [6.55, 6.35, 6.35, 1.95], color=mf.INK2, lw=0.8)
    for y in (5.35, 3.65, 1.95):
        arrow(ax, (3.65, y), (3.8, y))

    # column 3: matchers
    box(ax, 7.6, 6.2, 4.8, 2.35,
        "Layers 1–2: gesture gates (per template)\n$d_{DTW} \\leq \\tau_{DTW}$,  $D_{trans} \\leq \\tau_{trans}$\n"
        "$M_{avg} \\leq \\tau_{finger}$  or  $M_{seg} \\leq \\tau_{seg}$\n$d_{path} \\leq \\tau_{path}$,  $S_{fused} \\geq 0.55$",
        tint(G), G, fs=fs)
    box(ax, 7.6, 3.4, 4.8, 2.35,
        "Layer 3: hand biometrics\nAnthroOK: $\\bar\\delta \\leq \\tau_A$, ≥ 4 of 5 within $2.2\\,\\tau_A$\n"
        "KinOK: rhythm, jerk, peak phase, pause\n(not deciding on a relaxed profile)", tint(H), H, fs=fs)
    box(ax, 7.6, 0.35, 4.8, 2.6,
        "Layer 4: face anchor\nFaceOK: face in most of ≤ 6 sampled\nframes, majority pass, median\ncosine ≥ 0.530 (look-alike band\n0.400–0.530)", tint(F), F, fs=fs)
    arrow(ax, (7.1, 5.35), (7.6, 7.1))
    arrow(ax, (7.1, 3.65), (7.6, 6.5))
    arrow(ax, (7.1, 5.0), (7.6, 4.9))
    arrow(ax, (7.1, 1.95), (7.6, 3.9))
    poly_arrow(ax, [(3.3, 1.15), (6.9, 1.15), (6.9, 1.6), (7.6, 1.6)])

    # column 4: decision and lockout
    box(ax, 12.9, 3.0, 2.75, 3.6,
        "Decision rule\nGRANTED iff\n≥ 1 template passes\nall gesture gates\n$\\wedge$ FaceOK $\\wedge$ AnthroOK$'$\n$\\wedge$ KinOK (standard)\n\n5 failures in a row:\nlock 30 s, doubling\nto 15 min",
        N, mf.INK2, fs=fs)
    for y0, y1 in ((7.35, 5.6), (4.55, 4.8), (1.6, 3.5)):
        arrow(ax, (12.4, y0), (12.9, y1))

    # column 5: outcome, aging
    box(ax, 16.1, 5.4, 2.0, 1.2, "GRANTED /\nDENIED", "white", mf.INK, bold=True, fs=fs)
    box(ax, 16.1, 2.9, 2.0, 1.95, "Guarded aging\n(after a grant):\nconfidence gates\n+ drift anchor", N, fs=fs)
    arrow(ax, (15.65, 5.2), (16.1, 5.9))
    arrow(ax, (17.1, 5.4), (17.1, 4.85))

    box(ax, 12.9, 0.35, 5.2, 2.05,
        "Enrolled profile (DPAPI-encrypted arrays):\n5 templates, 5 raw recordings, face embedding,\n"
        "anchor templates; config: thresholds,\n$\\mathbf{r}_{base}, \\tau_A$, kinematic baseline,\ntemporal-trim tag, check level, aging log",
        "white", mf.INK2, fs=6.6)
    arrow(ax, (14.2, 2.4), (14.2, 3.0), dashed=True)
    arrow(ax, (17.1, 2.9), (17.1, 2.4), dashed=True)

    handles = [Patch(fc=tint(L), ec=L, label="liveness"), Patch(fc=tint(F), ec=F, label="face"),
               Patch(fc=tint(G), ec=G, label="gesture"), Patch(fc=tint(H), ec=H, label="hand biometrics"),
               plt.Line2D([], [], color=mf.INK2, ls="--", lw=0.8, label="profile read / write")]
    ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.998, 0.998), ncol=3,
              frameon=False, fontsize=6.6, handlelength=1.3, columnspacing=0.8)
    save(fig, "fig_architecture")


# ======================================================================= 2. sign-in sequence
def fig_signin_sequence():
    W, Hh = 8.8, 11.2
    fig, ax = mf.canvas(W, Hh)
    fs = 6.8
    steps = [
        ("Username entered; profile loaded", N, mf.INK2),
        ("R: random challenge, 12 s limit\nshow $n$ fingers, $n \\in \\{1..4\\}$, held 0.6 s", tint(L), L),
        ("Head turn (face enrolled): yaw cue\n$\\geq 0.10$ toward the arrow, 2 samples", tint(L), L),
        ("Most frontal challenge face vs.\nenrolled face (cosine $\\geq$ 0.530)", tint(F), F),
        ("Passed: user presses R when ready\n(within 20 s; timeout not counted)", tint(L), L),
        ("3 s recording: hand frames + clean frames", tint(G), G),
        ("Decision (Fig. 1); denied attempts\ncount towards the lockout", N, mf.INK2),
    ]
    h, gap, x, w = 1.08, 0.42, 0.35, 5.3
    y = Hh - 0.25 - h
    ys = []
    for text, fc, ec in steps:
        box(ax, x, y, w, h, text, fc, ec, fs=fs)
        ys.append(y)
        y -= h + gap
    for a, b in zip(ys[:-1], ys[1:]):
        arrow(ax, (x + w / 2, a), (x + w / 2, b + h))
    fails = {1: "timeout\n(fingers)", 2: "timeout\n(head turn)", 3: "face\nmismatch",
             6: "denied"}
    for i, t in fails.items():
        yy = ys[i] + h / 2
        arrow(ax, (x + w, yy), (x + w + 0.55, yy), color=mf.CRITICAL)
        ax.text(x + w + 0.62, yy, t, fontsize=6.2, va="center", ha="left", color=mf.INK)
    ax.text(x + w + 0.62, ys[4] + h / 2, "no R in 20 s:\nback to ready", fontsize=6.2,
            va="center", ha="left", color=mf.INK2)
    save(fig, "fig_signin_sequence")


# ======================================================================= 3. timing shift
def fig_timing_shift():
    data = json.load(open(os.path.join(RES, "timing_shift.json")))
    users = sorted({k.split("/")[0] for k in data})
    shifts = [-12, -8, -4, 0, 4, 8, 12]

    def accepted(variant):
        out = []
        for s in shifts:
            label = "late 0" if s == 0 else (f"late {s}" if s > 0 else f"early {-s}")
            out.append(sum(r["granted"] for u in users for r in data[f"{u}/{variant}"] if r["shift"] == label))
        return out

    n = 5 * len(users)
    base, trim = accepted("base"), accepted("trimcode")
    fig, ax = plt.subplots(figsize=(8.8 * CM, 5.6 * CM))
    ax.plot(shifts, base, color=mf.BLUE, marker="o", ms=4.5, lw=1.6, label="current matcher")
    ax.plot(shifts, trim, color=mf.ORANGE, marker="s", ms=4.5, lw=1.6, ls="--", label="with temporal trim")
    ax.set_xticks(shifts)
    ax.set_xlabel("Gesture start relative to enrolment (frames; − early, + late)")
    ax.set_ylabel(f"Genuine trials accepted (of {n})")
    ax.set_ylim(0, n + 1)
    ax.yaxis.grid(True, color=mf.GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.text(12.4, base[-1], "current", color=mf.INK, fontsize=7.5, va="center")
    ax.text(12.4, trim[-1], "trim", color=mf.INK, fontsize=7.5, va="center")
    ax.set_xlim(-13, 15.5)
    ax.legend(loc="upper left", frameon=False, fontsize=7.2)
    fig.tight_layout(pad=0.3)
    save(fig, "fig_timing_shift")
    return {"shifts": shifts, "current": base, "trim": trim, "n": n}


# ======================================================================= 4. thumb reach
def fig_thumb_reach():
    d = json.load(open(os.path.join(RES, "thumb_reach.json")))
    v = np.array(d["values"])
    fig, ax = plt.subplots(figsize=(8.8 * CM, 5.0 * CM))
    ax.hist(v, bins=np.arange(-1.2, 1.61, 0.05), color=mf.BLUE, edgecolor="white", linewidth=0.4)
    ax.axvline(0.40, color=mf.INK, lw=1.0, ls="--")
    ax.text(0.43, ax.get_ylim()[1] * 0.92, "threshold 0.40", fontsize=7.2, color=mf.INK, va="top")
    ax.set_xlabel("Thumb-tip reach beyond the index knuckle (palm widths)")
    ax.set_ylabel("Frames")
    ax.yaxis.grid(True, color=mf.GRID, lw=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3)
    save(fig, "fig_thumb_reach")


if __name__ == "__main__":
    fig_architecture()
    fig_signin_sequence()
    fig_thumb_reach()
    print(fig_timing_shift())
