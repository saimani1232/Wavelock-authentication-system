"""
Report figures for the WaveLock semester-1 report.

Run from gesture_auth_project/:   python report/scripts/make_figures.py [name ...]

Rules (CLAUDE.md / notes/report_plan.md):
- PNG, 300 dpi, width <= 16 cm, Times New Roman, one shared palette.
- Thresholds, weights and rates come from notes/facts.md and notes/results/.
- Curves are computed by the project's own functions from the enrolled profile
  templates/res (loaded locally, never printed or copied).
- No project .py file is modified; this script only imports them.
"""
import os
import sys
import json

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, PROJECT)
OUT = os.path.join(PROJECT, "report", "figures")
RESULTS = os.path.join(PROJECT, "notes", "results")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- style
CM = 1 / 2.54
FULL_W = 15.8 * CM          # stays under the 16 cm limit
DPI = 300

# Categorical slots validated on white paper (dataviz validate_palette.js):
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
# Status colours (reserved for good / warning / critical meaning only)
GOOD, WARNING, CRITICAL = "#0ca30c", "#fab219", "#d03b3b"
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"
HATCHES = ["", "////", "\\\\\\\\", "xxxx"]   # print/greyscale secondary encoding

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 9,
    "axes.titlesize": 9.5,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.grid": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "lines.linewidth": 1.4,
    "hatch.linewidth": 0.6,
    "savefig.dpi": DPI,
    "figure.dpi": DPI,
})


def tint(hex_color, amount=0.82):
    """Mix a colour with white (amount = share of white)."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: int(round(c + (255 - c) * amount))
    return "#{:02x}{:02x}{:02x}".format(mix(r), mix(g), mix(b))


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, facecolor="white")
    plt.close(fig)
    print("wrote", path)


def hgrid(ax):
    ax.yaxis.grid(True, color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- data access
def res_profile():
    from gesture_compare import load_user_profile
    return load_user_profile("res")


HAND_EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
              (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15),
              (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)]


def draw_hand(ax, pts, color, alpha=1.0, lw=1.0, ms=2.2):
    for a, b in HAND_EDGES:
        ax.plot([pts[a, 0], pts[b, 0]], [pts[a, 1], pts[b, 1]], color=color,
                lw=lw, alpha=alpha, solid_capstyle="round")
    ax.plot(pts[:, 0], pts[:, 1], "o", color=color, ms=ms, alpha=alpha)


TIPS = {4: "thumb", 8: "index", 12: "middle", 16: "ring", 20: "pinky"}


def moving_tip(seq):
    """Fingertip whose normalised y varies most over the sequence (for illustration)."""
    idx = max(TIPS, key=lambda i: float(np.std(seq[:, i, 1])))
    return idx, TIPS[idx]


# ---------------------------------------------------------------- diagram helpers
def box(ax, x, y, w, h, text, fc="white", ec=INK2, fs=7.5, bold=False, lw=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.18",
                                fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, weight="bold" if bold else "normal", linespacing=1.15)
    return (x, y, w, h)


def diamond(ax, cx, cy, w, h, text, fc="white", ec=INK2, fs=7.2):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc=fc, ec=ec, lw=0.8))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.1)


def arrow(ax, p, q, text=None, dashed=False, color=INK2, tpos=0.5, toff=(0.12, 0), fs=7):
    ax.annotate("", xy=q, xytext=p,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.8, mutation_scale=7,
                                linestyle="--" if dashed else "-", shrinkA=0, shrinkB=0))
    if text:
        tx = p[0] + (q[0] - p[0]) * tpos + toff[0]
        ty = p[1] + (q[1] - p[1]) * tpos + toff[1]
        ax.text(tx, ty, text, fontsize=fs, color=INK2, ha="left", va="center", style="italic")


def poly_arrow(ax, pts, dashed=False, color=INK2, text=None, tidx=0, toff=(0.1, 0.12), fs=7):
    for p, q in zip(pts[:-2], pts[1:-1]):
        ax.plot([p[0], q[0]], [p[1], q[1]], color=color, lw=0.8, ls="--" if dashed else "-")
    arrow(ax, pts[-2], pts[-1], dashed=dashed, color=color)
    if text:
        ax.text(pts[tidx][0] + toff[0], pts[tidx][1] + toff[1], text, fontsize=fs,
                color=INK2, style="italic")


def canvas(w_cm, h_cm):
    fig = plt.figure(figsize=(w_cm * CM, h_cm * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w_cm)
    ax.set_ylim(0, h_cm)
    ax.axis("off")
    return fig, ax


FACE_C, GEST_C, HAND_C = BLUE, ORANGE, AQUA     # modality colours used in every diagram


# ================================================================ 1. architecture
def fig_architecture():
    W, H = 15.8, 12.6
    fig, ax = canvas(W, H)
    neutral = "#f4f3ef"

    cam = box(ax, 4.6, 11.3, 6.6, 0.9, "Webcam frames (OpenCV, 640 × 480 requested)\nutils/camera_utils.py", neutral)
    mp_ = box(ax, 0.3, 9.5, 6.6, 1.1, "MediaPipe Hands: 21 landmarks (x, y, z) per frame\n(max. 1 hand; detection 0.7, tracking 0.5)", tint(GEST_C), GEST_C)
    fd = box(ax, 9.3, 9.5, 6.2, 1.1, "YuNet face detector + SFace recogniser\n128-D embedding (utils/face_auth.py)", tint(FACE_C), FACE_C)
    arrow(ax, (6.9, 11.3), (3.6, 10.6))
    arrow(ax, (8.9, 11.3), (12.4, 10.6))

    pn = box(ax, 0.3, 7.5, 3.2, 1.3, "Pose normalisation\nwrist origin, unit scale,\n60 frames", tint(GEST_C), GEST_C)
    wt = box(ax, 3.7, 7.5, 3.2, 1.3, "Wrist trajectory\ncentred, in palm\nlengths, 60 frames", tint(GEST_C), GEST_C)
    ks = box(ax, 7.1, 7.5, 3.2, 1.3, "Kinematic sequence\nSavitzky–Golay +\ncubic resampling", tint(HAND_C), HAND_C)
    for x in (1.9, 5.3):
        arrow(ax, (x, 9.5), (x, 8.8))
    poly_arrow(ax, [(6.4, 9.5), (6.4, 9.15), (8.7, 9.15), (8.7, 8.8)])

    g = box(ax, 0.3, 4.9, 4.9, 1.7, "Gesture gates (per template)\nG1 DTW ≤ θ · G3 transition order\nG2 finger state OR G4 segment max\nwrist path ≤ $θ_P$ · $S_{macro}$ ≥ 0.55", tint(GEST_C), GEST_C)
    an = box(ax, 5.45, 4.9, 3.2, 1.7, "Hand anthropometrics\n5 bone-length ratios\nmean dev. ≤ $τ_A$ and\n≥ 4 of 5 within 2.2$τ_A$", tint(HAND_C), HAND_C)
    kn = box(ax, 8.9, 4.9, 3.0, 1.7, "Kinematics\nrhythm, jerk ratio ≤ 1.75,\npeak phase ≤ 0.40,\ndwell limit", tint(HAND_C), HAND_C)
    fv = box(ax, 12.15, 4.9, 3.35, 1.7, "Face verification\nmedian cosine ≥ 0.530\nand majority of ≤ 6\nsampled frames", tint(FACE_C), FACE_C)
    arrow(ax, (1.9, 7.5), (1.9, 6.6))
    arrow(ax, (5.3, 7.5), (4.4, 6.6))
    arrow(ax, (2.6, 7.5), (6.6, 6.6))
    arrow(ax, (8.7, 7.5), (10.0, 6.6))
    arrow(ax, (12.6, 9.5), (12.6, 6.6))

    dec = box(ax, 0.6, 2.6, 14.6, 1.5,
              "Decision: gesture_compare.authenticate_with_details()\n"
              "GRANT if and only if (≥ 1 template passes all gesture gates) AND anatomy AND kinematics AND face\n"
              "(face treated as passed when no face is enrolled; anatomy may be overridden by soft consensus)",
              neutral, INK2, fs=7.4)
    for x0, x1 in ((2.75, 4.5), (7.05, 6.9), (10.4, 9.2), (13.8, 11.8)):
        arrow(ax, (x0, 4.9), (x1, 4.1))

    res = box(ax, 4.6, 0.6, 3.9, 1.1, "ACCESS GRANTED / DENIED\n+ failure reason", "white", INK, bold=True)
    age = box(ax, 9.3, 0.6, 4.2, 1.1, "Template aging (after a grant,\nonly under strict confidence)", neutral)
    arrow(ax, (6.55, 2.6), (6.55, 1.7))
    arrow(ax, (8.5, 1.15), (9.3, 1.15))

    prof = box(ax, 13.05, 7.3, 2.45, 2.0,
               "User profile\ntemplates/<user>/\npose + raw templates,\nface embedding,\nconfig.json\n(written at registration)",
               "white", INK2, fs=6.6)
    arrow(ax, (14.3, 7.3), (14.3, 6.6), dashed=True)
    poly_arrow(ax, [(13.5, 1.15), (15.7, 1.15), (15.7, 8.3), (15.5, 8.3)], dashed=True)

    handles = [Patch(fc=tint(FACE_C), ec=FACE_C, label="face modality"),
               Patch(fc=tint(GEST_C), ec=GEST_C, label="gesture (knowledge)"),
               Patch(fc=tint(HAND_C), ec=HAND_C, label="hand biometrics"),
               plt.Line2D([], [], color=INK2, ls="--", lw=0.8,
                          label="profile read / write\n(feeds every matcher)")]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.005, 0.0), ncol=1,
              frameon=False, fontsize=7, handlelength=1.6)
    save(fig, "fig_architecture.png")


# ================================================================ 2. end-to-end flowchart
def fig_end_to_end_flowchart():
    W, H = 15.8, 21.5
    fig, ax = canvas(W, H)
    neutral = "#f4f3ef"
    ax.text(3.75, 21.0, "Registration  (gesture_capture.py)", ha="center", fontsize=9, weight="bold")
    ax.text(11.6, 21.0, "Authentication  (gesture_auth.py)", ha="center", fontsize=9, weight="bold")

    # ---- registration lane (x centre 3.75)
    cx = 3.75; bw = 6.6
    R = []
    R.append(box(ax, cx - bw / 2, 19.6, bw, 0.8, "Enter username → normalise (lower case, safe characters)", neutral))
    R.append(box(ax, cx - bw / 2, 18.3, bw, 0.9, "Face enrolment: mean of 5 SFace embeddings,\nL2-normalised  ([S] skips → gesture-only profile)", tint(FACE_C), FACE_C))
    R.append(box(ax, cx - bw / 2, 16.9, bw, 1.0, "Record sample i: [R], 3 s of hand landmarks\n< 10 hand frames → record again\npose-normalise to 60 frames; keep raw recording", tint(GEST_C), GEST_C))
    diamond(ax, cx, 15.3, 5.8, 1.5, "i ≥ 3 and mean DTW to accepted\n> 1.4 × median DTW?", fs=7)
    R.append(box(ax, cx - bw / 2, 13.0, bw, 0.9, "Accept sample  (after 3 rejections the sample\nis accepted anyway)", neutral))
    diamond(ax, cx, 11.7, 3.0, 1.1, "i < 5 ?")
    R.append(box(ax, cx - bw / 2, 9.4, bw, 1.3, "Calibrate per-user thresholds (build_profile_config)\nθ DTW (MAD, floor 2.0) · finger · transition · segment\nanatomy τ · kinematic profile · wrist-path θ (floor 3.0)", neutral))
    R.append(box(ax, cx - bw / 2, 8.1, bw, 0.9, "Warnings only: no finger transitions;\ngesture within 1.5 × of a synthetic cohort gesture", neutral))
    R.append(box(ax, cx - bw / 2, 6.7, bw, 1.0, "Atomic save via staging folder:\n5 pose + 5 raw templates, face_embedding.npy,\nconfig.json", "white", INK))
    arrow(ax, (cx, 19.6), (cx, 19.2)); arrow(ax, (cx, 18.3), (cx, 17.9)); arrow(ax, (cx, 16.9), (cx, 16.05))
    arrow(ax, (cx, 14.55), (cx, 13.9), "no", toff=(0.12, 0))
    poly_arrow(ax, [(cx + 2.9, 15.3), (7.25, 15.3), (7.25, 17.4), (cx + bw / 2, 17.4)])
    ax.text(cx + 3.0, 15.45, "yes", fontsize=7, color=INK2, style="italic")
    ax.text(7.15, 16.35, "re-record", fontsize=7, color=INK2, style="italic", rotation=90, ha="right", va="center")
    arrow(ax, (cx, 13.0), (cx, 12.25))
    poly_arrow(ax, [(cx - 1.5, 11.7), (0.25, 11.7), (0.25, 17.4), (cx - bw / 2, 17.4)])
    ax.text(0.35, 11.85, "yes: i ← i + 1", fontsize=7, color=INK2, style="italic")
    arrow(ax, (cx, 11.15), (cx, 10.7), "no", toff=(0.12, 0))
    arrow(ax, (cx, 9.4), (cx, 9.0)); arrow(ax, (cx, 8.1), (cx, 7.7))
    store = box(ax, cx - bw / 2, 4.9, bw, 1.1, "User profile on disk: templates/<user>/\n(read at the start of every authentication)",
                "white", INK2, bold=True)
    arrow(ax, (cx, 6.7), (cx, 6.0))

    # ---- authentication lane (x centre 11.6)
    ax_ = 11.6; aw = 7.6
    box(ax, ax_ - aw / 2, 19.6, aw, 0.8, "Select registered user → load templates/<user>/ (load_user_profile)", neutral, fs=7.2)
    box(ax, ax_ - aw / 2, 18.3, aw, 0.9, "[R]: record 3 s — every camera frame kept for the face,\nhand landmarks kept when a hand is visible", tint(GEST_C), GEST_C)
    diamond(ax, ax_, 17.0, 3.6, 1.1, "≥ 10 hand frames?")
    box(ax, ax_ - aw / 2, 14.9, aw, 1.2, "Pre-processing: pose normalisation (60 frames);\nwrist trajectory (if raw templates exist);\nkinematic sequence (smoothed raw landmarks)", tint(GEST_C), GEST_C)
    box(ax, ax_ - aw / 2, 13.4, aw, 1.1, "Face: ≤ 6 evenly sampled frames → median cosine\n≥ 0.530 AND majority pass  (no face enrolled → skipped)", tint(FACE_C), FACE_C)
    box(ax, ax_ - aw / 2, 11.9, aw, 1.1, "For each of the 5 templates: G1 DTW, G2 finger state,\nG3 transition order, G4 segment max, wrist path, $S_{macro}$", tint(GEST_C), GEST_C)
    box(ax, ax_ - aw / 2, 10.6, aw, 0.9, "Hand anthropometrics and kinematics (once per attempt)", tint(HAND_C), HAND_C)
    diamond(ax, ax_, 9.15, 6.4, 1.7, "≥ 1 template passes all gesture gates\nAND anatomy (or soft consensus)\nAND kinematics AND face?", fs=7)
    gx = 12.95                                    # centre of the GRANTED branch
    box(ax, gx - 1.75, 6.75, 3.5, 0.9, "ACCESS GRANTED", tint(GOOD, 0.75), GOOD, bold=True)
    box(ax, 7.8, 6.75, 3.1, 0.9, "ACCESS DENIED\n+ failure reason", tint(CRITICAL, 0.8), CRITICAL, bold=True)
    diamond(ax, gx, 4.95, 4.8, 1.9, "Aging guards met?\nface ≥ 0.70, anatomy ≥ 0.85,\nkinematics ≥ 0.65,\nDTW ≤ 0.70 θ", fs=6.8)
    box(ax, gx - 2.15, 2.4, 4.3, 1.2, "Replace the template farthest from\nthe others; recalibrate config.json;\nreload profile", neutral)
    box(ax, 7.8, 0.7, 7.6, 0.9, "[T] try again  ·  [Q] quit", "white", INK2)

    arrow(ax, (ax_, 19.6), (ax_, 19.2)); arrow(ax, (ax_, 18.3), (ax_, 17.55))
    arrow(ax, (ax_, 16.45), (ax_, 16.1), "yes", toff=(0.12, 0))
    poly_arrow(ax, [(ax_ - 1.8, 17.0), (7.6, 17.0), (7.6, 7.2), (7.8, 7.2)])
    ax.text(7.75, 17.15, "no: too_few_frames", fontsize=7, color=INK2, style="italic")
    arrow(ax, (ax_, 14.9), (ax_, 14.5)); arrow(ax, (ax_, 13.4), (ax_, 13.0))
    arrow(ax, (ax_, 11.9), (ax_, 11.5)); arrow(ax, (ax_, 10.6), (ax_, 10.0))
    poly_arrow(ax, [(ax_ + 3.2, 9.15), (15.3, 9.15), (15.3, 7.2), (gx + 1.75, 7.2)])
    ax.text(ax_ + 3.25, 9.3, "yes", fontsize=7, color=INK2, style="italic")
    poly_arrow(ax, [(ax_ - 3.2, 9.15), (8.1, 9.15), (8.1, 7.65)])
    ax.text(8.2, 8.3, "no", fontsize=7, color=INK2, style="italic")
    arrow(ax, (gx, 6.75), (gx, 5.9))
    arrow(ax, (gx, 4.0), (gx, 3.6), "yes", toff=(0.12, 0))
    poly_arrow(ax, [(gx + 2.4, 4.95), (15.65, 4.95), (15.65, 1.15), (15.4, 1.15)])
    ax.text(15.42, 5.1, "no", fontsize=7, color=INK2, style="italic")
    arrow(ax, (gx, 2.4), (gx, 1.6))
    arrow(ax, (9.35, 6.75), (9.35, 1.6))
    save(fig, "fig_end_to_end_flowchart.png")


# ================================================================ 3. normalisation
def fig_normalisation():
    from utils.normalize import normalize_spatial, normalize_temporal
    prof = res_profile()
    raw = prof["raw_templates"][0]                      # recording 1 of profile res
    n = raw.shape[0]
    f = n // 2
    lm, lm_name = moving_tip(np.array([normalize_spatial(fr) for fr in raw]))
    fig, axes = plt.subplots(1, 3, figsize=(FULL_W, 6.0 * CM), constrained_layout=True,
                             gridspec_kw={"width_ratios": [1, 1, 1.35]})

    a = axes[0]
    pts = raw[f][:, :2].copy()
    draw_hand(a, pts, GEST_C)
    a.set_xlim(pts[:, 0].min() - 0.05, pts[:, 0].max() + 0.05)
    a.set_ylim(pts[:, 1].max() + 0.05, pts[:, 1].min() - 0.05)  # image y points down
    a.set_aspect("equal"); a.set_title("(a) Raw landmarks")
    a.set_xlabel("x (fraction of width)"); a.set_ylabel("y (fraction of height)")

    b = axes[1]
    sp = normalize_spatial(raw[f])[:, :2]
    draw_hand(b, sp, GEST_C)
    b.add_patch(plt.Circle((0, 0), 1.0, fill=False, ec=MUTED, lw=0.6, ls="--"))
    b.plot(0, 0, "o", color=INK, ms=3.5); b.annotate("wrist (0, 0)", (0, 0), (0.15, 0.25), fontsize=7.5, color=INK2)
    b.set_xlim(-1.15, 1.15); b.set_ylim(1.15, -1.15); b.set_aspect("equal")
    b.set_title("(b) Spatial normalisation"); b.set_xlabel("x / max wrist distance"); b.set_ylabel("y / max wrist distance")

    c = axes[2]
    spatial = np.array([normalize_spatial(fr) for fr in raw])
    t60 = normalize_temporal(spatial, 60)
    c.plot(np.linspace(0, 1, n), spatial[:, lm, 1], "o", ms=2.2, color=MUTED, label=f"recorded ({n} frames)")
    c.plot(np.linspace(0, 1, 60), t60[:, lm, 1], "-", color=GEST_C, lw=1.4, label="resampled (60 frames)")
    c.set_xlabel("normalised time"); c.set_ylabel(f"{lm_name} fingertip y (normalised)")
    c.set_title("(c) Temporal normalisation"); c.legend(frameon=False, loc="best"); hgrid(c)
    save(fig, "fig_normalisation_steps.png")


# ================================================================ 4. DTW alignment
def fig_dtw_alignment():
    from dtaidistance import dtw_ndim
    from gesture_compare import compute_dtw_distance
    prof = res_profile()
    A, B = prof["templates"][0], prof["templates"][1]
    fa, fb = A.reshape(60, -1), B.reshape(60, -1)
    path = dtw_ndim.warping_path(fa, fb)
    d = compute_dtw_distance(A, B)
    cfg = json.load(open(os.path.join(PROJECT, "templates", "res", "config.json")))
    assert abs(round(d, 4) - cfg["pairwise_distances"][0]) < 1e-3, (d, cfg["pairwise_distances"][0])

    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 7.2 * CM), constrained_layout=True,
                             gridspec_kw={"width_ratios": [1.6, 1]})
    a = axes[0]
    lm, lm_name = moving_tip(A)
    off = 1.2 * (np.ptp(A[:, lm, 1]) + np.ptp(B[:, lm, 1]))
    ya, yb = A[:, lm, 1], B[:, lm, 1] + off           # vertical offset for readability
    for i, j in path[::3]:
        a.plot([i, j], [ya[i], yb[j]], color=AXIS, lw=0.6, zorder=1)
    a.plot(ya, color=BLUE, label="enrolment sample 1", zorder=2)
    a.plot(yb, color=ORANGE, label=f"enrolment sample 2 (shifted +{off:.2f})", zorder=2)
    a.set_xlabel("frame (after temporal normalisation)"); a.set_ylabel(f"{lm_name} fingertip y (normalised)")
    a.set_title("(a) Frame correspondences on the full 63-D path (every 3rd shown)")
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=7.5); hgrid(a)

    b = axes[1]
    cost = np.linalg.norm(fa[:, None, :] - fb[None, :, :], axis=2)
    im = b.imshow(cost, origin="lower", cmap="Blues", aspect="equal")
    pi, pj = zip(*path)
    b.plot(pj, pi, color=ORANGE, lw=1.3)
    b.plot([0, 59], [0, 59], color=INK2, lw=0.6, ls=":")
    b.set_xlabel("frame of sample 2"); b.set_ylabel("frame of sample 1")
    b.set_title(f"(b) Local cost and warping path\nDTW distance = {d:.4f}  (θ = {prof['threshold']:.1f})")
    cb = fig.colorbar(im, ax=b, shrink=0.85); cb.set_label("Euclidean distance (63-D)", fontsize=7.5)
    cb.ax.tick_params(labelsize=7)
    save(fig, "fig_dtw_alignment.png")


# ================================================================ 5. finger-state timeline
def fig_finger_states():
    from gesture_compare import (extract_finger_state_sequence, smooth_finger_states,
                                 extract_finger_transitions, SEGMENT_COUNT)
    from matplotlib.colors import ListedColormap
    prof = res_profile()
    names = ["thumb", "index", "middle", "ring", "pinky"]
    fig, axes = plt.subplots(5, 1, figsize=(FULL_W, 11.0 * CM), sharex=True, constrained_layout=True)
    cmap = ListedColormap(["#f4f3ef", GEST_C])
    for k, (ax, t) in enumerate(zip(axes, prof["templates"])):
        st = smooth_finger_states(extract_finger_state_sequence(t))
        ax.imshow(st.T, aspect="auto", cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
        for s in range(1, SEGMENT_COUNT):
            ax.axvline(s * 10 - 0.5, color=INK2, lw=0.6, ls="--")
        ax.set_yticks(range(5)); ax.set_yticklabels(names, fontsize=7)
        n_tr = len(extract_finger_transitions(t))
        ax.set_ylabel(f"sample {k + 1}", fontsize=8)
        ax.text(60.5, 2, f"{n_tr} transitions\n(fingers 1–4)", fontsize=7, va="center", color=INK2)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
    axes[-1].set_xlabel("frame (60 after temporal normalisation); dashed lines = 6 segments used by gate G4")
    handles = [Patch(fc=GEST_C, label="extended"), Patch(fc="#f4f3ef", ec=AXIS, label="folded")]
    axes[0].legend(handles=handles, ncol=2, frameon=False, loc="lower left",
                   bbox_to_anchor=(0, 1.02), fontsize=7.5)
    save(fig, "fig_finger_state_timeline.png")


# ================================================================ 6. face score zones
def fig_face_zones():
    from utils.face_auth import classify_face_score, SFACE_COSINE_THRESHOLD, SFACE_LOOKALIKE_FLOOR
    s = np.linspace(0.0, 1.0, 1001)
    conf = np.array([classify_face_score(v)[1] for v in s])
    fig, ax = plt.subplots(figsize=(FULL_W, 7.0 * CM), constrained_layout=True)
    zones = [(0.0, SFACE_LOOKALIKE_FLOOR, CRITICAL, "stranger zone: rejected\n(impostor_face_identity)"),
             (SFACE_LOOKALIKE_FLOOR, SFACE_COSINE_THRESHOLD, WARNING, "look-alike zone: rejected\n(lookalike_sibling_detected)"),
             (SFACE_COSINE_THRESHOLD, 1.0, GOOD, "match zone: accepted")]
    for lo, hi, col, lab in zones:
        ax.axvspan(lo, hi, color=tint(col, 0.85), lw=0)
        ax.text((lo + hi) / 2, 1.03, lab, ha="center", va="bottom", fontsize=7.3, color=INK)
    for x in (SFACE_LOOKALIKE_FLOOR, SFACE_COSINE_THRESHOLD):
        ax.axvline(x, color=INK2, lw=0.8)
    ax.plot(s, conf, color=FACE_C, lw=1.6, label="mapped confidence (classify_face_score)")
    ax.axvline(0.70, color=FACE_C, lw=0.8, ls="--")
    ax.text(0.705, 0.12, "soft-consensus\nminimum raw\ncosine 0.70", fontsize=7, color=INK2)
    ax.plot([0.5925], [0.70], "o", color=INK, ms=4)
    ax.annotate("aging guard: confidence 0.70\n(cosine ≈ 0.59)", (0.5925, 0.70), (0.80, 0.40),
                fontsize=7, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    ax.axvline(0.78, color=MUTED, lw=0.6, ls=":")
    ax.text(0.785, 0.88, "upper anchor 0.78", fontsize=7, color=INK2)
    ticks = [0.0, 0.2, SFACE_LOOKALIKE_FLOOR, SFACE_COSINE_THRESHOLD, 0.70, 0.78, 1.0]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["0.0", "0.2", "0.400", "0.530", "0.70", "0.78", "1.0"])
    for lab in ax.get_xticklabels()[2:4]:
        lab.set_fontweight("bold"); lab.set_color(INK)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.0)
    ax.set_xlabel("SFace cosine similarity between live and enrolled embedding")
    ax.set_ylabel("mapped face confidence")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.93))
    hgrid(ax)
    save(fig, "fig_face_score_zones.png")


# ================================================================ 7. fusion weights
def fig_fusion_weights():
    # colour = modality (as in the diagrams); hatching separates parts of one modality
    rows = [
        ("Gesture fused score $S_{macro}$\n(decision: ≥ 0.55 per template)",
         [("DTW", 0.45, GEST_C, ""), ("finger state", 0.30, GEST_C, "////"), ("segment max", 0.25, GEST_C, "\\\\\\\\")]),
        ("Hand-biometric score $S_{bio}$\n(used by soft consensus: ≥ 0.50)",
         [("anatomy", 0.60, HAND_C, ""), ("kinematics", 0.40, HAND_C, "////")]),
        ("Multimodal score, face enrolled\n(reported only, not in decision)",
         [("face", 0.40, FACE_C, ""), ("$S_{macro}$", 0.35, GEST_C, ""), ("$S_{bio}$", 0.25, HAND_C, "")]),
        ("Multimodal score, no face\n(reported only, not in decision)",
         [("$S_{macro}$", 0.60, GEST_C, ""), ("$S_{bio}$", 0.40, HAND_C, "")]),
    ]
    fig, ax = plt.subplots(figsize=(FULL_W, 7.4 * CM), constrained_layout=True)
    for r, (label, parts) in enumerate(rows):
        y = len(rows) - 1 - r
        left = 0.0
        for k, (name, w, col, hatch) in enumerate(parts):
            ax.barh(y, w - 0.006, left=left + 0.003, height=0.62, color=col,
                    hatch=hatch, edgecolor="white", lw=0)
            ax.text(left + w / 2, y, f"{name}\n{w:.2f}", ha="center", va="center",
                    fontsize=7.5, color=INK,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
            left += w
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=7.8)
    ax.set_xlim(0, 1); ax.set_xlabel("weight (each row sums to 1.00)")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.legend(handles=[Patch(fc=FACE_C, label="face"), Patch(fc=GEST_C, label="gesture"),
                       Patch(fc=HAND_C, label="hand biometrics")],
              ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5)
    save(fig, "fig_score_fusion_weights.png")


# ================================================================ 8. kinematic velocity profile
def fig_velocity_profile():
    from evaluate_biometric_security import generate_jerky_kinematic_impostors
    from utils.kinematics import (extract_velocity_profile, extract_kinematic_signature,
                                  calibrate_kinematic_profile, compare_kinematic_signatures)
    prof = res_profile()
    T = prof["templates"]
    kp = calibrate_kinematic_profile(T)             # same (legacy) profile as the benchmark
    genuine = T[0]
    hesitant = generate_jerky_kinematic_impostors(T, count=1, seed=303)[0]   # built from T[0]
    vg, vh = extract_velocity_profile(genuine), extract_velocity_profile(hesitant)
    _, _, dg = compare_kinematic_signatures(extract_kinematic_signature(genuine), kp, kp["tolerance"])
    _, _, dh = compare_kinematic_signatures(extract_kinematic_signature(hesitant), kp, kp["tolerance"])

    verdict = lambda d: "passes" if all(d[k] for k in ("rhythm_ok", "jerk_ok", "phase_ok", "dwell_ok")) else "fails"
    fig, ax = plt.subplots(figsize=(FULL_W, 7.4 * CM), constrained_layout=True)
    x = np.arange(1, len(vg) + 1)
    top = max(vg.max(), vh.max())
    ax.axvspan(10, 50, color="#f4f3ef", lw=0)
    ax.text(48, top * 1.0, "dwell window\n(velocity samples 10–50)", ha="right", va="top",
            fontsize=7.3, color=INK2)
    for b in range(1, 10):
        ax.axvline(b * (len(vg) // 10) + 0.5, color=GRID, lw=0.5)
    ax.plot(x, vg, color=BLUE, lw=1.5,
            label=f"genuine: enrolment sample 1 (MEASURED); jerk ratio {dg['jerk_ratio']:.2f}, "
                  f"kinematic check {verdict(dg)}")
    ax.plot(x, vh, color=ORANGE, lw=1.2, ls="--",
            label=f"hesitant: benchmark 'jerky' impostor (SIMULATED); jerk ratio {dh['jerk_ratio']:.2f} > 1.75, "
                  f"kinematic check {verdict(dh)}")
    ax.set_xlabel("velocity sample (frame-to-frame, 60-frame gesture); thin lines = 10 rhythm bins")
    ax.set_ylabel("mean fingertip speed\n(normalised units / frame)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=7.3)
    ax.set_ylim(0, top * 1.08); hgrid(ax)
    print("  genuine:", dg, "\n  hesitant:", dh)
    save(fig, "fig_velocity_profile.png")


# ================================================================ 9. benchmark acceptance bars
def clopper_pearson(k, n, a=0.05):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def fig_cohort_acceptance():
    # Counts transcribed from notes/results/benchmarks_2026-10-02.md (both tables), n = 30 each.
    multi_cohorts = ["Genuine", "Zero-effort", "Copied gesture,\ndistinct hand", "Copied gesture,\nsimilar hand",
                     "Photo + copied\ngesture", "Look-alike +\nsimilar hand"]
    multi = {"Macro gesture only": [28, 0, 10, 29, 9, 27],
             "Gesture + hand biometrics": [28, 0, 10, 29, 9, 27],
             "Face only": [30, 0, 0, 0, 30, 0],
             "Full multimodal": [28, 0, 0, 0, 9, 0]}
    hand_cohorts = ["Genuine", "Zero-effort", "Copied gesture,\ndistinct hand", "Copied gesture,\nsimilar hand",
                    "Copied gesture,\njerky"]
    hand = {"Macro gesture only": [27, 0, 6, 30, 29],
            "+ hand anatomy": [27, 0, 6, 30, 29],
            "+ anatomy + kinematics": [27, 0, 6, 30, 0]}
    cols = [BLUE, ORANGE, AQUA, YELLOW]
    n = 30
    fig, axes = plt.subplots(2, 1, figsize=(FULL_W, 16.0 * CM), constrained_layout=True)
    for ax, cohorts, data, title in (
            (axes[0], multi_cohorts, multi, "(a) Multimodal benchmark (evaluate_multimodal_security.py)"),
            (axes[1], hand_cohorts, hand, "(b) Hand-only benchmark, no face (evaluate_biometric_security.py)")):
        m = len(data); bw = 0.8 / m
        xs = np.arange(len(cohorts))
        for k, (name, counts) in enumerate(data.items()):
            pos = xs - 0.4 + bw * (k + 0.5)
            rates = np.array(counts) / n
            ci = np.array([clopper_pearson(c, n) for c in counts])
            ax.bar(pos, rates * 100, width=bw * 0.92, color=cols[k], hatch=HATCHES[k],
                   edgecolor="white", lw=0, label=name)
            ax.errorbar(pos, rates * 100, yerr=[(rates - ci[:, 0]) * 100, (ci[:, 1] - rates) * 100],
                        fmt="none", ecolor=INK2, elinewidth=0.6, capsize=1.5)
            for p, r, hi in zip(pos, rates, ci[:, 1]):
                # zero bars: label above the CI whisker; others: label at the foot of the bar
                y = hi * 100 + 1.5 if r == 0 else 2.0
                ax.text(p, y, f"{r * 100:.0f}", ha="center", va="bottom", fontsize=6.6, color=INK,
                        bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.9))
        ax.axvline(0.5, color=INK2, lw=0.6, ls=":")
        ax.set_xticks(xs); ax.set_xticklabels(cohorts, fontsize=7.5)
        ax.set_ylim(0, 105); ax.set_ylabel("accepted (% of 30 trials)")
        ax.set_title(title + "\nSIMULATED, 30 trials per cohort; whiskers: 95% Clopper–Pearson interval",
                     loc="left", fontsize=8.5); hgrid(ax)
        ax.legend(frameon=False, ncol=m, loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=7.5)
    save(fig, "fig_cohort_acceptance.png")


# ================================================================ placeholders
PLACEHOLDERS = {
    "fig_screen_registration_PLACEHOLDER.png": "registration window with hand landmarks",
    "fig_screen_granted_PLACEHOLDER.png": "ACCESS GRANTED result screen",
    "fig_screen_denied_PLACEHOLDER.png": "ACCESS DENIED screen with failure reason",
    "fig_screen_face_alert_PLACEHOLDER.png": "face look-alike / impostor alert",
}


def placeholders():
    shots = os.path.join(OUT, "screenshots")
    if os.path.isdir(shots) and os.listdir(shots):
        print("screenshots/ contains files: use them as-is, no placeholders written")
        return
    for name, what in PLACEHOLDERS.items():
        fig, ax = canvas(12.0, 7.5)
        ax.add_patch(FancyBboxPatch((0.3, 0.3), 11.4, 6.9, boxstyle="round,pad=0,rounding_size=0.2",
                                    fc="#f4f3ef", ec=CRITICAL, lw=1.5, ls="--"))
        ax.text(6, 4.6, "PLACEHOLDER — NOT A SCREENSHOT", ha="center", fontsize=13, weight="bold", color=CRITICAL)
        ax.text(6, 3.5, f"Real screenshot required: {what}", ha="center", fontsize=10, color=INK)
        ax.text(6, 2.6, "Put it in report/figures/screenshots/ (see notes/todo_for_me.md).\n"
                        "Must be replaced before submission.", ha="center", fontsize=9, color=INK2)
        save(fig, name)


ALL = {
    "architecture": fig_architecture,
    "flowchart": fig_end_to_end_flowchart,
    "normalisation": fig_normalisation,
    "dtw": fig_dtw_alignment,
    "fingers": fig_finger_states,
    "face": fig_face_zones,
    "fusion": fig_fusion_weights,
    "velocity": fig_velocity_profile,
    "benchmark": fig_cohort_acceptance,
    "placeholders": placeholders,
}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(ALL)
    for w in wanted:
        ALL[w]()
