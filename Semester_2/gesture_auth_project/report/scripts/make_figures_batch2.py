"""
Report figures, batch 2 (Chapter 3 and Section 4.4 hand biometrics).

Run from gesture_auth_project/:  python report/scripts/make_figures_batch2.py [name ...]
Shares style, palette and helpers with make_figures.py (imported, not modified).
"""
import os
import sys

import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_figures as mf                                    # style + helpers
from make_figures import (CM, FULL_W, BLUE, ORANGE, AQUA, YELLOW, INK, INK2, MUTED, GRID,
                          GEST_C, HAND_C, draw_hand, hgrid, save, res_profile, HAND_EDGES)

LANDMARK_NAMES = {0: "wrist", 1: "thumb CMC", 2: "thumb MCP", 3: "thumb IP", 4: "thumb tip",
                  5: "index MCP", 6: "index PIP", 7: "index DIP", 8: "index tip",
                  9: "middle MCP", 12: "middle tip", 13: "ring MCP", 16: "ring tip",
                  17: "pinky MCP", 20: "pinky tip"}


def schematic_hand():
    """Idealised open hand from cohort_library (y flipped so fingers point up)."""
    from cohort_library import _build_hand_frame
    f = _build_hand_frame({k: True for k in ("thumb", "index", "middle", "ring", "pinky")})
    pts = f[:, :2].copy()
    pts[:, 1] *= -1
    return pts


# ---------------------------------------------------------------- landmark map
def fig_landmark_map():
    pts = schematic_hand()
    fig, ax = plt.subplots(figsize=(10.0 * CM, 9.0 * CM), constrained_layout=True)
    draw_hand(ax, pts, GEST_C, lw=1.4, ms=5)
    for i, (x, y) in enumerate(pts):
        ax.text(x + 0.025, y + 0.012, str(i), fontsize=7.5, color=INK, weight="bold")
    ax.text(pts[0, 0] + 0.08, pts[0, 1] - 0.02, "wrist", fontsize=7.5, color=INK2, va="center")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(pts[:, 0].min() - 0.15, pts[:, 0].max() + 0.2)
    save(fig, "fig_landmark_map.png")


# ---------------------------------------------------------------- synthetic cohort gestures
def fig_cohort_gestures():
    from cohort_library import generate_cohort_library
    from gesture_compare import extract_finger_state_sequence
    from matplotlib.colors import ListedColormap
    names = ["1. static open hand", "2. static fist", "3. all-finger wave",
             "4. sequential index→pinky", "5. sequential pinky→index", "6. random flutter"]
    lib = generate_cohort_library()
    fig, axes = plt.subplots(6, 1, figsize=(FULL_W, 11.5 * CM), sharex=True, constrained_layout=True)
    cmap = ListedColormap(["#f4f3ef", ORANGE])
    for ax, g, n in zip(axes, lib, names):
        st = extract_finger_state_sequence(g)
        ax.imshow(st.T, aspect="auto", cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
        ax.set_yticks(range(5)); ax.set_yticklabels(["thumb", "index", "middle", "ring", "pinky"], fontsize=6.5)
        ax.set_ylabel(n, rotation=0, ha="right", va="center", fontsize=7.5)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
    axes[-1].set_xlabel("frame (60 per synthetic gesture); orange = finger extended")
    save(fig, "fig_cohort_gestures.png")


# ---------------------------------------------------------------- wrist trajectories
def fig_wrist_trajectories():
    from utils.normalize import extract_wrist_trajectory
    prof = res_profile()
    aspect = float(prof["frame_aspect"])
    fig, ax = plt.subplots(figsize=(FULL_W, 7.0 * CM), constrained_layout=True)
    cols = [BLUE, ORANGE, AQUA, YELLOW, INK2]
    for k, raw in enumerate(prof["raw_templates"]):
        p = extract_wrist_trajectory(raw, aspect)
        ax.plot(p[:, 0], -p[:, 1], color=cols[k], lw=1.3, label=f"sample {k + 1}")
        ax.plot(p[0, 0], -p[0, 1], "o", color=cols[k], ms=3.5)
    ax.set_aspect("equal")
    ax.set_xlabel("x (palm lengths, aspect-corrected)"); ax.set_ylabel("y (palm lengths, up)")
    ax.legend(frameon=False, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.25), fontsize=7.5)
    hgrid(ax)
    save(fig, "fig_wrist_trajectories.png")


# ---------------------------------------------------------------- kinematic smoothing
def fig_kinematic_smoothing():
    from utils.normalize import normalize_spatial, normalize_temporal
    from utils.kinematics import prepare_kinematic_sequence, extract_velocity_profile
    prof = res_profile()
    raw = prof["raw_templates"][0]
    n = raw.shape[0]
    spatial = np.array([normalize_spatial(f) for f in raw])
    v_raw = extract_velocity_profile(spatial)                       # native frame rate, unsmoothed
    v_lin = extract_velocity_profile(normalize_temporal(spatial, 60))  # legacy: linear resampling
    v_smo = extract_velocity_profile(prepare_kinematic_sequence(raw, 60))
    fig, ax = plt.subplots(figsize=(FULL_W, 7.0 * CM), constrained_layout=True)
    ax.plot(np.linspace(0, 1, len(v_raw)), v_raw * (n - 1) / 59, color=MUTED, lw=0.9, marker="o", ms=2,
            label=f"raw landmarks, {n} frames (rescaled to per-60-frame speed)")
    ax.plot(np.linspace(0, 1, len(v_lin)), v_lin, color=ORANGE, lw=1.1, ls="--",
            label="linear resampling to 60 frames (legacy profiles)")
    ax.plot(np.linspace(0, 1, len(v_smo)), v_smo, color=BLUE, lw=1.6,
            label="Savitzky–Golay smoothing + cubic resampling (prepare_kinematic_sequence)")
    ax.set_xlabel("normalised time"); ax.set_ylabel("mean fingertip speed\n(normalised units / frame)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22), fontsize=7.3)
    hgrid(ax)
    save(fig, "fig_kinematic_smoothing.png")


# ---------------------------------------------------------------- hand ratios
def fig_hand_ratios():
    pts = schematic_hand()
    segs = [((17, 5), "$r_1$ palm width", BLUE), ((0, 5), "$r_2$ index diagonal", ORANGE),
            ((0, 17), "$r_3$ pinky diagonal", AQUA), ((5, 8), "$r_4$ index length", YELLOW),
            ((2, 5), "$r_5$ thumb–index span", INK2)]
    fig, ax = plt.subplots(figsize=(12.0 * CM, 9.0 * CM), constrained_layout=True)
    draw_hand(ax, pts, "#c3c2b7", lw=1.0, ms=3)
    ax.plot(*zip(pts[0], pts[9]), color=INK, lw=2.4, ls=":", label="$L$ palm length (wrist–middle MCP)")
    for (a, b), lab, col in segs:
        ax.plot(*zip(pts[a], pts[b]), color=col, lw=2.4, label=lab)
    for i in (0, 2, 5, 8, 9, 17):
        ax.text(pts[i, 0] + 0.02, pts[i, 1] + 0.015, str(i), fontsize=7.5, weight="bold", color=INK)
    ax.set_aspect("equal"); ax.axis("off")
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=7.5)
    save(fig, "fig_hand_ratios.png")


ALL = {"landmarks": fig_landmark_map, "cohort": fig_cohort_gestures, "trajectories": fig_wrist_trajectories,
       "smoothing": fig_kinematic_smoothing, "ratios": fig_hand_ratios}

if __name__ == "__main__":
    for w in (sys.argv[1:] or list(ALL)):
        ALL[w]()
