"""
Semester-2 report figures: the system diagrams redrawn with matplotlib (clean
text, same style as the semester-1 figures). They replace the hand-drawn
Excalidraw diagrams in diagrams/ wherever the report needs a figure.

Run from gesture_auth_project/:  python report/scripts/make_figures_s2.py [name ...]
Output: report/figures_s2/*.png, 300 dpi, at most 15.8 cm wide (limit 16 cm).

Every rule and number was checked against the code on branch mobile-pwa
(2026-10-21); the file or function is named next to the value where useful.
No project module is imported and no template data is read.
"""
import io
import os
import sys

import matplotlib
from PIL import Image, ImageOps
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                          # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures_s2")
CM = 1 / 2.54
DPI = 300
W = 15.8

# Palette shared with report/scripts/make_figures.py
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
GOOD, CRITICAL = "#0ca30c", "#d03b3b"
INK, INK2 = "#0b0b0b", "#52514e"
PURPLE = "#7a5cc7"
GREY = "#6f6e69"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "savefig.dpi": DPI,
    "figure.dpi": DPI,
})

FS = 6.9                       # body font size (pt) in boxes
LH = 1.2 / 72 * 2.54           # line height in cm per pt of font size
PAD = 0.4                      # vertical padding inside a box (cm, total)
TOP = 40.0                     # drawing starts here and goes down; output is cropped


def tint(hex_color, amount=0.85):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: int(round(c + (255 - c) * amount))
    return "#{:02x}{:02x}{:02x}".format(mix(r), mix(g), mix(b))


def canvas():
    fig = plt.figure(figsize=(W * CM, TOP * CM))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, TOP)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    buf = io.BytesIO()
    fig.savefig(buf, dpi=DPI, facecolor="white", format="png")
    plt.close(fig)
    # Crop the unused canvas (drawing starts at TOP and goes down); keep a small white margin.
    im = Image.open(buf).convert("RGB")
    left, upper, right, lower = ImageOps.invert(im).getbbox()
    m = 12
    im = im.crop((max(0, left - m), max(0, upper - m), min(im.width, right + m), min(im.height, lower + m)))
    im.save(path, dpi=(DPI, DPI))
    print("wrote", os.path.normpath(path))


def lines_of(body, title):
    return ([title] if title else []) + (body.split("\n") if body else [])


def fit(body="", title=None, fs=FS):
    """Height of a box that just holds its text."""
    return len(lines_of(body, title)) * fs * LH + PAD


def box(ax, x, top, w, body="", color=GREY, title=None, fs=FS, h=None, dashed=False):
    """Rounded box hanging from `top`; returns its bottom y. Height fits the text unless given."""
    h = fit(body, title, fs) if h is None else h
    y = top - h
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.14",
                                fc=tint(color), ec=color, lw=0.8, ls="--" if dashed else "-",
                                zorder=2))
    lines = lines_of(body, title)
    lh = fs * LH
    first = y + h / 2 + (len(lines) - 1) * lh / 2
    for i, line in enumerate(lines):
        ax.text(x + w / 2, first - i * lh, line, ha="center", va="center", fontsize=fs, color=INK,
                weight="bold" if (title and i == 0) else "normal", zorder=3)
    return y


def diamond(ax, cx, top, w, h, text, fs=FS):
    """Decision diamond hanging from `top`; returns (centre y, bottom y)."""
    cy = top - h / 2
    ax.add_patch(Polygon([(cx, top), (cx + w / 2, cy), (cx, top - h), (cx - w / 2, cy)],
                         closed=True, fc=tint(YELLOW), ec=YELLOW, lw=0.8, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color=INK, linespacing=1.15, zorder=3)
    return cy, top - h


def panel(ax, x, y, w, h, label, color, side=False):
    """Background group; label on top (default) or rotated on the left side."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.22",
                                fc=tint(color, 0.95), ec=tint(color, 0.45), lw=0.7, zorder=0.5))
    if side:
        ax.text(x + 0.27, y + h / 2, label, ha="center", va="center", rotation=90, fontsize=7.6,
                weight="bold", color=color, zorder=3)
    else:
        ax.text(x + 0.2, y + h - 0.3, label, ha="left", va="center", fontsize=7.8, weight="bold",
                color=color, zorder=3)


def arrow(ax, p, q, text=None, dashed=False, toff=(0.1, 0.0), fs=6.6, ha="left", rot=0):
    ax.annotate("", xy=q, xytext=p, zorder=4,
                arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.8, mutation_scale=7,
                                linestyle="--" if dashed else "-", shrinkA=0, shrinkB=0))
    if text:
        ax.text((p[0] + q[0]) / 2 + toff[0], (p[1] + q[1]) / 2 + toff[1], text, fontsize=fs, color=INK2,
                ha=ha, va="center", style="italic", rotation=rot, zorder=4)


def path(ax, pts, dashed=False):
    """Polyline whose last segment carries the arrow head."""
    for p, q in zip(pts[:-2], pts[1:-1]):
        ax.plot([p[0], q[0]], [p[1], q[1]], color=INK2, lw=0.8, ls="--" if dashed else "-", zorder=4)
    arrow(ax, pts[-2], pts[-1], dashed=dashed)


def label(ax, x, y, text, fs=6.6, ha="left", color=INK2, rot=0):
    ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va="center", style="italic", rotation=rot, zorder=4)


# ============================================================ 1. system overview

def fig_system_overview():
    fig, ax = canvas()
    L, R = 0.75, 15.55                     # content area (left side holds the panel labels)
    G = 0.45                               # gap between panels

    # 1. Front ends
    t = TOP - 0.2
    fe = [("Desktop programs (OpenCV windows)",
           "gesture_capture.py: registration\ngesture_auth.py: sign-in\nenroll_face.py: add or replace a face"),
          ("Local web application",
           "web_app.py → web_backend/\n(server, camera, service); 127.0.0.1 only\n"
           "pages: Dashboard, Sign in, Register,\nUsers, Security, Settings"),
          ("Mobile web application",
           "mobile/: runs entirely on the phone;\nunchanged Python modules in Pyodide;\n"
           "profiles in the browser (IndexedDB)")]
    bw = (R - L - 0.4) / 3
    h1 = max(fit(b, ti) for ti, b in fe)
    xs = [L + i * (bw + 0.2) for i in range(3)]
    for x, (ti, b) in zip(xs, fe):
        box(ax, x, t, bw, b, BLUE, title=ti, h=h1)
    p1_bot = t - h1 - 0.2
    panel(ax, 0.1, p1_bot, 15.6, TOP - p1_bot, "Front ends", BLUE, side=True)

    # 2. Sensing
    t = p1_bot - G - 0.2
    mp_b = box(ax, 4.35, t, 5.85, "21 landmarks (x, y, z) per frame;\n3 s recording per sample or attempt",
               PURPLE, title="MediaPipe hand landmarker")
    fa_b = box(ax, 4.35, mp_b - 0.25, 5.85, "face box and 128-D embedding\n(ONNX models in models/)",
               PURPLE, title="YuNet face detector + SFace recogniser")
    box(ax, 10.6, t, R - 10.6, "MediaPipe Tasks Vision 0.10.35 (web\nhand landmarker) and the same YuNet\n"
        "and SFace models in ONNX Runtime\nWeb 1.29.0", YELLOW, title="On the phone", h=t - fa_b, dashed=True)
    cam_h = fit("640 × 480 requested\non the desktop", "Camera frame")
    cam_top = (t + fa_b) / 2 + cam_h / 2
    cam_b = box(ax, L, cam_top, 3.1, "640 × 480 requested\non the desktop", GREY, title="Camera frame")
    p2_bot = fa_b - 0.2
    panel(ax, 0.1, p2_bot, 15.6, p1_bot - G - p2_bot, "Sensing", PURPLE, side=True)
    arrow(ax, (L + 3.1, cam_top - 0.35), (4.35, (t + mp_b) / 2))
    arrow(ax, (L + 3.1, cam_b + 0.35), (4.35, (mp_b - 0.25 + fa_b) / 2))
    arrow(ax, (xs[0] + bw / 2, t + 0.2 + G + 0.2), (L + 1.55, cam_top))
    arrow(ax, (xs[1] + bw / 2, t + 0.2 + G + 0.2), (7.3, t))
    arrow(ax, (xs[2] + bw / 2, t + 0.2 + G + 0.2), (xs[2] + bw / 2, t), dashed=True)

    # 3. Shared Python core
    t = p2_bot - G - 0.2
    mods = [("utils/normalize.py", "pose normalisation (60 frames)"),
            ("utils/kinematics.py", "fingertip speed rhythm, jerk, pause"),
            ("utils/anthropometrics.py", "5 bone-length ratios"),
            ("utils/face_auth.py", "face decision over sampled frames"),
            ("utils/liveness.py", "random challenge before sign-in"),
            ("utils/attempt_limit.py", "lockout and owner check"),
            ("utils/secure_store.py", "DPAPI encryption (on by default)"),
            ("cohort_library.py", "common gestures (uniqueness warning)"),
            ("migrate_profiles.py", "upgrade, trim or encrypt profiles"),
            ("evaluate_*.py, test_*.py", "evaluation and automated tests")]
    mh = fit("x", "y", 6.7)
    for i, (ti, b) in enumerate(mods):
        col, row = divmod(i, 5)
        x, w = (L, 4.65) if col == 0 else (10.0, R - 10.0)
        box(ax, x, t - row * (mh + 0.15), w, b, AQUA, title=ti, fs=6.7, h=mh)
    core_h = 5 * mh + 4 * 0.15
    box(ax, 5.6, t, 4.2, "gesture gates G1–G4, wrist path\nfused gesture score\n"
        "per-user threshold calibration\ntemporal trim, check level\nprofile save and load\n"
        "template aging, drift anchor",
        GOOD, title="gesture_compare.py", h=core_h)
    p3_bot = t - core_h - 0.2
    panel(ax, 0.1, p3_bot, 15.6, p2_bot - G - p3_bot, "Shared Python core", AQUA, side=True)
    arrow(ax, (7.7, fa_b), (7.7, t), text="landmarks + embeddings", toff=(0.12, 0.0))

    # 4. Stored data
    t = p3_bot - G - 0.2
    sb = box(ax, L, t, 9.3, "one folder per profile: templates, raw recordings, face embedding, config.json",
             GREY, title="templates/<user>/  (desktop and web; git-ignored)")
    box(ax, 10.25, t, R - 10.25, "/data/templates in the browser's IndexedDB", GREY,
        title="Mobile application")
    panel(ax, 0.1, sb - 0.2, 15.6, p3_bot - G - sb + 0.2, "Data", GREY, side=True)
    arrow(ax, (7.7, t + 0.2 + G + 0.2), (7.7, t), text="reads and writes", toff=(0.12, 0.0))
    save(fig, "fig_s2_system_overview.png")


# ============================================================ 2. registration

def fig_registration_flow():
    fig, ax = canvas()
    X, BW = 0.95, 8.15
    CX = X + BW / 2
    SX, SW = 9.85, 5.8
    LOOP = 0.45
    A = 0.45                               # arrow length between steps

    t = TOP - 0.2
    b = box(ax, X, t, BW, "Standard = all checks; Relaxed = kinematic check left out\nof the decision "
            "(gesture_compare.py:check_level_of)", BLUE, title="1. Choose a username and a check level")
    arrow(ax, (CX, b), (CX, b - A))
    cy, b = diamond(ax, CX, b - A, 3.2, 1.5, "Profile\nalready exists?")
    ob = box(ax, SX, cy + 0.65, SW, "re-registration needs a granted sign-in in the\nlast 600 s (10 min); "
             "otherwise it is refused\n(utils/attempt_limit.py:verified_recently)", ORANGE, title="Owner check")
    arrow(ax, (CX + 1.6, cy), (SX, cy), text="yes", toff=(-0.15, 0.14))
    arrow(ax, (CX, b), (CX, b - A), text="no", toff=(0.1, 0.0))
    t = b - A
    fb = box(ax, X, t, BW, "5 frames at least 0.35 s apart; refused unless every pair has\n"
             "cosine ≥ 0.50 (same person); skipped = gesture-only profile",
             PURPLE, title="2. Face enrolment (optional)")
    path(ax, [(SX + SW / 2, ob), (SX + SW / 2, (t + fb) / 2), (X + BW, (t + fb) / 2)])
    label(ax, SX + SW / 2 - 0.1, (t + fb) / 2 + 0.14, "owner verified", ha="right")
    arrow(ax, (CX, fb), (CX, fb - A))
    t = fb - A
    rb = box(ax, X, t, BW, "3 s, started by the user", BLUE, title="3. Record one gesture sample")
    rec_mid = (t + rb) / 2
    box(ax, SX, rec_mid + fit("a\nb") / 2, SW, "fewer than 10 hand frames:\nrecording discarded, record again",
        CRITICAL)
    arrow(ax, (X + BW, rec_mid), (SX, rec_mid))
    arrow(ax, (CX, rb), (CX, rb - A))
    tb = box(ax, X, rb - A, BW, "keep 3–97 % of the cumulative landmark motion and at least\n60 % of the "
             "frames; resample to 60 frames; normalise the pose", BLUE,
             title="4. Trim still frames at the start and end")
    arrow(ax, (CX, tb), (CX, tb - A))
    cy, b = diamond(ax, CX, tb - A, 3.9, 1.7, "5. Quality gate\n(from the 3rd sample)")
    oh = fit("a\nb\nc\nd", "Outlier")
    box(ax, SX, cy + oh / 2, SW, "mean DTW to the accepted samples > 1.4 × their\nmedian: retry the sample "
        "(up to 3 times), then\nrecord the whole set again (at most 2 restarts),\nthen stop and keep any old profile",
        CRITICAL, title="Outlier")
    arrow(ax, (CX + 1.95, cy), (SX, cy), text="outlier", toff=(-0.3, 0.14))
    arrow(ax, (CX, b), (CX, b - A), text="accepted", toff=(0.1, 0.0))
    cy, b = diamond(ax, CX, b - A, 3.4, 1.5, "5 samples\naccepted?")
    path(ax, [(CX - 1.7, cy), (LOOP, cy), (LOOP, rec_mid), (X, rec_mid)])
    label(ax, LOOP + 0.12, cy + 0.32, "no: next sample")
    arrow(ax, (CX, b), (CX, b - A), text="yes", toff=(0.1, 0.0))
    cb = box(ax, X, b - A, BW,
             "DTW threshold θ = max(2.0, min(max(r, p), 1.25 · max)), with\n"
             "r = m + 2.5 · 1.4826 · MAD and p = 1.15 · P90 of the 10 pairwise\n"
             "distances (median m, 90th percentile P90);\n"
             "finger-state, transition-order and segment gates; wrist path\n"
             "(never below 3.0); hand-shape ratios; kinematic profile",
             GOOD, title="6. Calibrate this user's thresholds", fs=6.7)
    arrow(ax, (CX, cb), (CX, cb - A))
    t = cb - A
    ub = box(ax, X, t, BW, "a warning if a common gesture comes closer than 1.5 ×\nthe user's own spread "
             "(cohort_library.py:validate_gesture_uniqueness)", ORANGE, title="7. Uniqueness check")
    mid = (t + ub) / 2
    box(ax, SX, mid + fit("a\nb") / 2, SW, "the warning does not block saving; the\nuser decides whether to keep "
        "the gesture", YELLOW, dashed=True)
    arrow(ax, (SX, mid), (X + BW, mid), dashed=True)
    arrow(ax, (CX, ub), (CX, ub - A))
    sb = box(ax, X, ub - A, BW, "templates/<user>/, recording the pose method, trim method\nand check level "
             "(gesture_compare.py:save_registration)", GOOD, title="8. Save the profile in one atomic step")
    label(ax, X, sb - 0.35, "gesture_capture.py (desktop) and the Register page (web and mobile) follow the "
          "same steps.")
    save(fig, "fig_s2_registration_flow.png")


# ============================================================ 3. sign-in

def fig_sign_in_flow():
    fig, ax = canvas()
    X, BW = 0.3, 8.6
    CX = X + BW / 2
    SX, SW = 9.8, 5.75
    A = 0.42

    def side(mid, body, color, title=None, dashed=False):
        h = fit(body, title)
        box(ax, SX, mid + h / 2, SW, body, color, title=title, dashed=dashed)

    t = TOP - 0.2
    b = box(ax, X, t, BW, "", BLUE, title="1. Choose the profile")
    arrow(ax, (CX, b), (CX, b - A))
    cy, b = diamond(ax, CX, b - A, 3.0, 1.35, "Locked out?")
    side(cy, "30 s after 5 failures in a row, doubling with each\nlockout, at most 900 s (15 min)",
         CRITICAL, "Wait")
    arrow(ax, (CX + 1.5, cy), (SX, cy), text="yes", toff=(-0.15, 0.14))
    arrow(ax, (CX, b), (CX, b - A), text="no", toff=(0.1, 0.0))
    t = b - A
    lb = box(ax, X, t, BW, "a) show N fingers (N drawn from 1–4), held for 0.6 s; the thumb counts,\n"
             "so five fingers never pass a request for four\nb) face enrolled: turn the head left or right\n"
             "    no face enrolled: a second, different finger count", PURPLE,
             title="2. Liveness challenge (random, within 12 s)")
    mid = (t + lb) / 2
    side(mid, "--no-liveness (desktop, web_app.py)\nor the toggle in the mobile Settings", YELLOW,
         "Can be switched off", dashed=True)
    arrow(ax, (SX, mid), (X + BW, mid), dashed=True)
    arrow(ax, (CX, lb), (CX, lb - A))
    cy, b = diamond(ax, CX, lb - A, 4.6, 1.9, "Passed in time, and the\nface is the enrolled face?\n"
                    "(most frontal frame)")
    side(cy, "counts as a failed attempt (lockout counter),\ne.g. reason liveness_face_mismatch", CRITICAL,
         "Liveness failed")
    arrow(ax, (CX + 2.3, cy), (SX, cy), text="no", toff=(-0.15, 0.14))
    arrow(ax, (CX, b), (CX, b - A), text="yes", toff=(0.1, 0.0))
    t = b - A
    rb = box(ax, X, t, BW, "the user starts the recording (R or Start) within 20 s", BLUE,
             title="3. Ready to record")
    mid = (t + rb) / 2
    side(mid, "no start within 20 s: the challenge expires;\nnot counted as a failure", GREY)
    arrow(ax, (X + BW, mid), (SX, mid))
    arrow(ax, (CX, rb), (CX, rb - A))
    b = box(ax, X, rb - A, BW, "", BLUE, title="4. Record the gesture for 3 s")
    arrow(ax, (CX, b), (CX, b - A))
    cy, b = diamond(ax, CX, b - A, 3.4, 1.35, "At least 10\nhand frames?")
    side(cy, "not evaluated and not counted:\nrecord again", GREY)
    arrow(ax, (CX + 1.7, cy), (SX, cy), text="no", toff=(-0.15, 0.14))
    arrow(ax, (CX, b), (CX, b - A), text="yes", toff=(0.1, 0.0))
    b = box(ax, X, b - A, BW, "the same still-frame trim as the profile; resample to 60 frames;\nnormalise the pose",
            BLUE, title="5. Prepare the recording")
    arrow(ax, (CX, b), (CX, b - A))
    b = box(ax, X, b - A, BW, "6 frames spread over the recording: a face in most of them,\n"
            "median SFace cosine ≥ 0.530, most frames matching on their own", PURPLE,
            title="6. Face check (when a face is enrolled)")
    arrow(ax, (CX, b), (CX, b - A))
    t = b - A
    gb = box(ax, X, t, BW, "gesture_compare.py:authenticate_with_details (decision-rule figure)",
             GOOD, title="7. Gesture gates and hand identity checks")
    mid = (t + gb) / 2
    side(mid, "scores and reasons are shown only in\ndeveloper mode (--debug)", YELLOW, dashed=True)
    arrow(ax, (SX, mid), (X + BW, mid), dashed=True)
    arrow(ax, (CX, gb), (CX, gb - A))
    cy, b = diamond(ax, CX, gb - A, 2.8, 1.25, "Granted?")
    bt = b - 0.5
    box(ax, X, bt, 6.4, "failure counter reset; the 600 s owner window\nopens; template aging may update "
        "the profile", GOOD, title="GRANTED")
    box(ax, 9.15, bt, 6.4, "failure counter + 1; 5 in a row → lockout\n(step 1); the templates never change",
        CRITICAL, title="DENIED")
    arrow(ax, (CX, b), (CX, bt), text="yes", toff=(0.1, 0.0))
    path(ax, [(CX + 1.4, cy), (12.35, cy), (12.35, bt)])
    label(ax, 12.23, cy + 0.15, "no", ha="right")
    label(ax, X, bt - fit("a\nb", "c") - 0.35, "gesture_auth.py (desktop) and the Sign in page (web and mobile) "
          "follow the same order and rules.")
    save(fig, "fig_s2_sign_in_flow.png")


# ============================================================ 4. decision rule

def fig_decision_logic():
    fig, ax = canvas()
    LX, LW = 0.35, 7.25
    CX = LX + LW / 2
    RX, RW = 8.3, 7.2
    t = TOP - 0.75
    steps = [
        (None, "Live attempt: 60 frames × 21 landmarks × 3", GREY),
        ("G3 transition order ≤ $\\tau_3$ (hard gate)",
         "order in which the fingers extend and fold\n(index to little finger; thumb excluded)", BLUE),
        ("G1 DTW distance ≤ $\\theta$ (hard gate)",
         "whole-hand pose over time (dynamic time warping);\n$\\theta$ is never below 2.0", BLUE),
        ("G2 OR G4 (finger states)",
         "finger-state mismatch ≤ $\\tau_2$, or the worst of\n6 segments ≤ $\\tau_4$; one of the two may fail", BLUE),
        ("Wrist-path DTW ≤ $\\theta_w$",
         "$\\theta_w$ is never below 3.0; only when the profile\nhas raw recordings", BLUE),
        ("Fused gesture score S ≥ 0.55",
         "S = 0.45 (1 − DTW/$\\theta$) + 0.30 (1 − finger mismatch)\n+ 0.25 (1 − segment mismatch)", PURPLE),
        ("Gesture OK",
         "when at least one of the 5 templates passes all of\nthe above; otherwise DENIED, and the reason\n"
         "lists the failed gates", GOOD),
    ]
    prev = None
    for i, (ti, body, col) in enumerate(steps):
        if prev is not None:
            arrow(ax, (CX, prev), (CX, t), text=None if i == 1 else "and", toff=(0.1, 0.0))
        prev = box(ax, LX, t, LW, body, col, title=ti)
        t = prev - (0.4 if i == 0 else 0.5)
    ok_mid = (prev + fit(steps[-1][1], "x") / 2)
    a_bot = prev

    t = TOP - 0.75
    b = box(ax, RX, t, RW, "mean relative deviation of the 5 bone-length ratios ≤ $\\tau_A$\n"
            "($\\tau_A$ from 0.12 to 0.25) and at least 4 of the 5 ratios\nwithin 2.2 $\\tau_A$ "
            "(utils/anthropometrics.py)", PURPLE, title="Hand shape")
    b = box(ax, RX, b - 0.3, RW, "fingertip speed rhythm ≤ $\\tau_K$, jerk ratio ≤ 1.75, peak-phase\n"
            "shift ≤ 0.40, mid-gesture pause within the allowance\n(utils/kinematics.py); left out of the "
            "decision for Relaxed profiles", PURPLE, title="Movement")
    b = box(ax, RX, b - 0.3, RW, "a failed hand-shape check is overridden when the movement\ncheck passes, "
            "hand-shape confidence ≥ 0.35, the face\nmatches with raw cosine ≥ 0.70, and\n"
            "0.60 · shape conf. + 0.40 · movement conf. ≥ 0.50", YELLOW,
            title="Soft consensus (documented exception)")
    b = box(ax, RX, b - 0.3, RW, "a face in most sampled frames, median SFace cosine ≥ 0.530\n"
            "and most frames matching; with no face enrolled the face\nstep counts as passed "
            "(gesture-only profile)", PURPLE, title="Face (when enrolled)")
    b_bot = b - 0.2
    panel(ax, 8.05, b_bot, 7.65, TOP - 0.2 - b_bot, "B. Is it the right person?", PURPLE)

    t = b_bot - 0.3 - 0.75
    db = box(ax, RX, t, RW, "GRANTED = gesture OK AND face OK AND hand shape OK\n(or soft consensus) "
             "AND movement OK (Standard profiles);\notherwise DENIED, with a reason string such as\n"
             "distance_and_transition_order", GOOD, h=t - a_bot)
    bottom = min(db, a_bot) - 0.2
    panel(ax, 8.05, bottom, 7.65, b_bot - 0.3 - bottom, "C. Decision", GOOD)
    panel(ax, 0.1, bottom, 7.75, TOP - 0.2 - bottom, "A. Does the gesture match? (each stored template)", BLUE)
    path(ax, [(LX + LW, ok_mid), (7.95, ok_mid), (7.95, (t + db) / 2), (RX, (t + db) / 2)])
    arrow(ax, (RX + RW / 2, b), (RX + RW / 2, t))
    save(fig, "fig_s2_decision_logic.png")


# ============================================================ 5. after the decision

def fig_after_decision():
    fig, ax = canvas()
    LX, LW = 0.35, 6.8
    t = TOP - 0.75
    b = box(ax, LX, t, LW, "with time and reason (templates/.attempts/)", GREY, title="Every attempt is logged")
    cw = (LW - 0.3) / 2
    gx, fx = LX, LX + cw + 0.3
    t2 = b - 0.5
    arrow(ax, (gx + cw / 2, b), (gx + cw / 2, t2))
    arrow(ax, (fx + cw / 2, b), (fx + cw / 2, t2))
    fail_body = "including a failed liveness\nchallenge: failures + 1"
    hh = fit(fail_body, "Failed")
    gb = box(ax, gx, t2, cw, "failure counter reset", GOOD, title="Granted", h=hh)
    fb = box(ax, fx, t2, cw, fail_body, CRITICAL, title="Failed")
    arrow(ax, (gx + cw / 2, gb), (gx + cw / 2, gb - 0.5))
    ow = box(ax, gx, gb - 0.5, cw, "for 600 s (10 min) the profile\nmay be re-registered or its\nface replaced; "
             "a failed\nattempt closes the window", ORANGE, title="Owner window")
    arrow(ax, (fx + cw / 2, fb), (fx + cw / 2, fb - 0.4))
    cy, db = diamond(ax, fx + cw / 2, fb - 0.4, 2.8, 1.4, "5 failures\nin a row?")
    arrow(ax, (fx + cw / 2, db), (fx + cw / 2, db - 0.45), text="yes", toff=(0.1, 0.0))
    lk = box(ax, fx, db - 0.45, cw, "30 s, 60 s, 120 s, ... at most\n900 s; then the counter\nrestarts; "
             "kept across restarts", CRITICAL, title="Locked")
    nb = box(ax, LX, min(lk, ow) - 0.5, LW, "fewer than 10 hand frames, or no start within\n20 s after the "
             "liveness challenge", GREY, title="Not counted")
    label(ax, LX, nb - 0.35, "utils/attempt_limit.py: record_attempt(), verified_recently()")
    a_bot = nb - 0.7

    RX, RW = 7.85, 7.6
    CX = RX + RW / 2
    t = TOP - 0.75
    b = box(ax, RX, t, RW, "face: none enrolled, or a match with confidence ≥ 0.70\n"
            "hand shape matches with confidence ≥ 0.85\nmovement matches with confidence ≥ 0.65\n"
            "best DTW ≤ 0.70 × $\\theta$; at least 2 stored templates\n"
            "the live raw recording is available (profiles with raw files)", GOOD, title="All must hold")
    arrow(ax, (CX, b), (CX, b - 0.45))
    b = box(ax, RX, b - 0.45, RW, "the template with the largest mean DTW to the others;\nreplaced only if the "
            "live gesture is closer to the others", GOOD, title="Choose the template to replace")
    arrow(ax, (CX, b), (CX, b - 0.4))
    cy, b = diamond(ax, CX, b - 0.4, 5.8, 1.9, "Drift anchor: minimum DTW to\nthe original templates "
                    "≤ 1.0 ×\ntheir threshold?")
    arrow(ax, (CX, b), (CX, b - 0.45), text="yes", toff=(0.1, 0.0))
    b = box(ax, RX, b - 0.45, RW, "pose template and raw recording together; thresholds\nrecalibrated; "
            "files written atomically", GOOD, title="Replace and recalibrate")
    arrow(ax, (CX, b), (CX, b - 0.45))
    b = box(ax, RX, b - 0.45, RW, "config.json aging_log keeps the last 20 events,\nincluding refusals "
            "by the anchor", AQUA, title="Log the event")
    b = box(ax, RX, b - 0.45, RW, "anchor_N.npy = the templates as they were before the first\nupdate; "
            "any failed condition leaves the profile unchanged\n(gesture_compare.py: "
            "update_templates_if_high_confidence,\n_aging_anchor)", YELLOW, dashed=True)
    bottom = min(a_bot, b - 0.2)
    panel(ax, 0.1, bottom, 7.3, TOP - 0.2 - bottom, "A. Attempt limit (every evaluated attempt)", CRITICAL)
    panel(ax, 7.6, bottom, 8.1, TOP - 0.2 - bottom, "B. Template aging (only after GRANTED)", GOOD)
    save(fig, "fig_s2_after_decision.png")


# ============================================================ 6. profile storage

def fig_profile_storage():
    fig, ax = canvas()
    files = [
        ("gesture_1.npy ... gesture_5.npy", "pose templates: 60 frames × 21 landmarks × 3", BLUE),
        ("gesture_1_raw.npy ... gesture_5_raw.npy", "raw landmarks, N × 21 × 3, stored untrimmed\n"
         "(wrist path, kinematics, re-trimming)", BLUE),
        ("face_embedding.npy", "128-D SFace embedding (only when a face is enrolled)", PURPLE),
        ("config.json", "every gate threshold, hand-shape and kinematic profiles,\npose_method, temporal_trim, "
         "check_level, face_enrolled,\naging_anchor, aging_log", YELLOW),
        ("anchor_1.npy ... anchor_5.npy", "the templates as they were before the first aging\nupdate "
         "(written at that update)", AQUA),
    ]
    t = TOP - 0.75 - 0.6
    for ti, b, c in files:
        t = box(ax, 0.6, t, 7.75, b, c, title=ti) - 0.22
    user_bot = t - 0.1
    ax.add_patch(FancyBboxPatch((0.35, user_bot), 8.25, TOP - 0.75 - user_bot,
                                boxstyle="round,pad=0,rounding_size=0.2", fc=tint(BLUE, 0.94),
                                ec=tint(BLUE, 0.5), lw=0.7, zorder=1))
    ax.text(0.55, TOP - 1.05, "<user>/   one folder per profile", fontsize=7.6, weight="bold", color=BLUE,
            va="center", zorder=3)
    t = user_bot - 0.3
    hb = fit("failure counters and\nattempt log per user", ".attempts/")
    b1 = box(ax, 0.35, t, 4.0, "failure counters and\nattempt log per user", CRITICAL, title=".attempts/")
    box(ax, 4.6, t, 4.0, "copies made before\nmigrate_profiles.py changes", GREY,
        title=".backup_<user>_<timestamp>/", h=hb)
    left_bot = b1 - 0.25

    RX, RW = 9.15, 6.45
    t = TOP - 0.2
    b = box(ax, RX, t, RW, "new .npy files are encrypted with Windows DPAPI\nwhenever it is available "
            "(utils/secure_store.py);\nexisting plain profiles are converted with\nmigrate_profiles.py --encrypt; "
            "the existing real\nprofiles are still plain", ORANGE, title="Encryption at rest (on by default)")
    b = box(ax, RX, b - 0.35, RW, "the same folder layout in the phone browser's\nIndexedDB (/data/templates); "
            "not encrypted", PURPLE, title="Mobile application")
    b = box(ax, RX, b - 0.35, RW, "the .npy files and the face embedding are biometric\ndata: never printed, "
            "uploaded or committed", CRITICAL, title="Biometric data")
    b = box(ax, RX, b - 0.35, RW, "a sign-in only reads the profile; only template aging\nwrites to it "
            "(gesture_compare.py: save_registration,\nload_user_profile, update_templates_if_high_confidence)",
            GOOD, title="Reads and writes")
    bottom = min(left_bot, b)
    panel(ax, 0.1, bottom, 8.75, TOP - 0.2 - bottom, "templates/  (git-ignored; stays on this computer)", AQUA)
    save(fig, "fig_s2_profile_storage.png")


# ============================================================ 7. mobile app

def fig_mobile_app():
    fig, ax = canvas()
    L, R = 0.75, 15.55
    t = TOP - 0.2
    hb = fit("a\nb", "c")
    b = box(ax, L, t, 9.9, "HTML and JavaScript, Pyodide, the Python sources, the hand and face models;\n"
            "no server code; nothing biometric is uploaded", GREY, title="wavelock-mobile.vercel.app")
    box(ax, 11.15, t, R - 11.15, "the first start downloads\nabout 70 MB", GREY, title="Service-worker cache", h=hb)
    arrow(ax, (L + 9.9, t - hb / 2), (11.15, t - hb / 2))
    p1 = b - 0.2
    panel(ax, 0.1, p1, 15.6, TOP - p1, "Hosting", GREY, side=True)

    LX, LW = 1.05, 6.45
    RX = 8.6
    RW = R - RX
    t = p1 - 0.45 - 0.2
    pg = box(ax, LX, t, LW, "the web application's pages reused, plus\nmobile Settings and Security pages;\n"
             "api.js → LocalService (src/js/local/service.js)", BLUE, title="Pages")
    cs_t = pg - 0.55
    cs = box(ax, LX, cs_t, LW, "front or back camera; frame loop with\nrequestAnimationFrame "
             "(camera_service.js)", BLUE, title="CameraService")
    mp_t = cs - 0.55
    mp = box(ax, LX, mp_t, LW, "web hand landmarker, one hand,\ndetection 0.7, tracking 0.5", PURPLE,
             title="MediaPipe Tasks Vision 0.10.35")
    fw_t = mp - 0.45
    fw = box(ax, LX, fw_t, LW, "YuNet detection and SFace embedding\n(the desktop's ONNX models)", PURPLE,
             title="Face worker: ONNX Runtime Web 1.29.0")
    arrow(ax, (LX + LW / 2, pg), (LX + LW / 2, cs_t), text="start / record", toff=(0.1, 0.0))
    arrow(ax, (LX + LW / 2, cs), (LX + LW / 2, mp_t), text="frames", toff=(0.1, 0.0))
    path(ax, [(LX, (cs_t + cs) / 2), (LX - 0.22, (cs_t + cs) / 2), (LX - 0.22, (fw_t + fw) / 2),
              (LX, (fw_t + fw) / 2)])
    mp_mid = (mp_t + mp) / 2
    lm_y = pg + 0.35
    path(ax, [(LX + LW, mp_mid), (8.0, mp_mid), (8.0, lm_y), (LX + LW, lm_y)])
    label(ax, 8.12, (mp_mid + lm_y) / 2, "landmarks", rot=90, ha="center")

    py = box(ax, RX, t, RW, "the desktop .py modules, unchanged (gesture_compare.py,\nutils/, ...), in a web "
             "worker; stand-ins: placeholders for\ncv2 and mediapipe, a NumPy DTW identical to dtaidistance\n"
             "(py/mobile_core.py, py/shims/)", GOOD, title="Python worker: Pyodide 0.29.5")
    y1, y2 = t - 0.45, t - 0.85
    arrow(ax, (LX + LW, y1), (RX, y1))
    arrow(ax, (RX, y2), (LX + LW, y2))
    label(ax, (LX + LW + RX) / 2, y1 + 0.17, "calls", ha="center", fs=6.2)
    label(ax, (LX + LW + RX) / 2, y2 - 0.17, "results", ha="center", fs=6.2)
    idb_t = py - 0.55
    idb = box(ax, RX, idb_t, RW, "profiles in /data/templates (not encrypted)", AQUA,
              title="IndexedDB (mounted at /data)")
    arrow(ax, (RX + RW / 2 - 0.2, py), (RX + RW / 2 - 0.2, idb_t))
    arrow(ax, (RX + RW / 2 + 0.2, idb_t), (RX + RW / 2 + 0.2, py))
    box(ax, RX, idb - 0.45, RW, "Python results identical within 1e-9; DTW distances\nidentical (0.0 difference); "
        "face embeddings with cosine\n≥ 0.99994 to OpenCV; end-to-end test in headless Chrome\n"
        "(mobile/README.md, 2026-10-20)", YELLOW, title="Checked against the desktop", dashed=True)
    lt = fw - 0.35
    lb = box(ax, LX, lt, R - LX, "phone profiles are separate from desktop profiles; not measured with real users "
             "or real attacks on\nphones; whoever holds the unlocked phone can switch on developer mode or switch "
             "off the liveness check", CRITICAL, title="Limits")
    p2 = lb - 0.2
    panel(ax, 0.1, p2, 15.6, p1 - 0.45 - p2, "The phone's browser", BLUE, side=True)
    save(fig, "fig_s2_mobile_app.png")


# ============================================================ 8. evidence map

def fig_evidence_map():
    fig, ax = canvas()
    cols = [
        (GOOD, "MEASURED (real people)",
         "evaluate_real_recordings.py: stored\nenrolment recordings of real users,\nsingle session, leave-one-out,\n"
         "zero-effort impostors only\n5 confirmed users: genuine 22/25,\nimpostors 0/100 (notes/results/semester2/)"),
        (ORANGE, "SIMULATED (synthetic)",
         "evaluate_biometric_security.py and\nevaluate_multimodal_security.py:\nsynthetic impostors and face embeddings;\n"
         "time-shifted and mirrored copies of real\nrecordings; per-attack rates with 95 %\n"
         "intervals (no pooled FAR)"),
        (CRITICAL, "NOT TESTED",
         "real users over several sessions\nreal photo, video and imitator attacks\nface masks\n"
         "phones with real users\n(a real-user study was not possible\nin semester 2)"),
    ]
    t = TOP - 0.2
    h = max(fit(b, ti) for _, ti, b in cols)
    for i, (c, ti, b) in enumerate(cols):
        box(ax, 0.2 + i * 5.2, t, 5.0, b, c, title=ti, h=h)
    t = t - h - 0.4
    tests = [("test_wavelock.py", "core matcher, liveness, trim, aging,\nlockout: 35 tests"),
             ("test_web_backend.py", "web server and service over real\nHTTP, simulated camera: 15 tests"),
             ("test_web_ui_e2e.py", "optional headless-browser run of\nevery web workflow")]
    th = max(fit(b, ti) for ti, b in tests)
    for i, (ti, b) in enumerate(tests):
        box(ax, 0.35 + i * 5.13, t - 0.65, 4.95, b, BLUE, title=ti, h=th)
    mb = box(ax, 0.35, t - 0.65 - th - 0.25, 15.21, "test_mobile_core.py and pyodide_core.mjs (mobile Python side "
             "against the desktop), face_parity.mjs (face pipeline against\nOpenCV), e2e_mobile.py (headless Chrome "
             "at phone size, synthetic hand input; can also target the deployed site)", BLUE,
             title="mobile/tests/")
    panel(ax, 0.1, mb - 0.2, 15.6, t - mb + 0.2, "Automated tests", BLUE)
    box(ax, 0.2, mb - 0.6, 15.5, "synthetic benchmarks; single-session recordings; few real users; thumb excluded "
        "from Gate 3;\nsoft-consensus exception in authenticate_with_details(); masks untested", CRITICAL,
        title="Limitations stated throughout the report", dashed=True)
    save(fig, "fig_s2_evidence_map.png")


FIGURES = {
    "system_overview": fig_system_overview,
    "registration_flow": fig_registration_flow,
    "sign_in_flow": fig_sign_in_flow,
    "decision_logic": fig_decision_logic,
    "after_decision": fig_after_decision,
    "profile_storage": fig_profile_storage,
    "mobile_app": fig_mobile_app,
    "evidence_map": fig_evidence_map,
}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(FIGURES):
        FIGURES[n]()
