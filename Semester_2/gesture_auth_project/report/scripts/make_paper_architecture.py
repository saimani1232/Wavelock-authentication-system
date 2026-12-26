"""Paper version of the WaveLock architecture figure (IEEE two-column width, paper notation).
Reuses the drawing helpers of report/scripts/make_figures.py (imported, not modified).
Content follows gesture_compare.py:authenticate_with_details and utils/face_auth.py."""
import os
import sys

PROJECT = r"C:\Users\asus\Downloads\WaveLock\WaveLock\gesture_auth_project"
sys.path.insert(0, os.path.join(PROJECT, "report", "scripts"))
import make_figures as mf                      # noqa: E402
import matplotlib.pyplot as plt                # noqa: E402
from matplotlib.patches import Patch           # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJECT, "docs", "fig_architecture.png")
box, arrow, poly_arrow, tint = mf.box, mf.arrow, mf.poly_arrow, mf.tint
F, G, H = mf.FACE_C, mf.GEST_C, mf.HAND_C
N = "#f4f3ef"

W, Hh = 18.2, 7.4
fig, ax = mf.canvas(W, Hh)
fs = 7.4

# column 1: sensors
box(ax, 0.1, 6.15, 3.1, 0.95, "RGB webcam\n640 × 480 requested", N, fs=fs)
box(ax, 0.1, 4.25, 3.1, 1.2, "MediaPipe Hands\n21 landmarks $(x, y, z)$\nper frame, $N$ frames", tint(G), G, fs=fs)
box(ax, 0.1, 1.05, 3.1, 1.2, "YuNet detector +\nSFace recogniser\n128-D embedding", tint(F), F, fs=fs)
arrow(ax, (1.0, 6.15), (1.0, 5.45))
poly_arrow(ax, [(2.6, 6.15), (2.6, 5.75), (3.45, 5.75), (3.45, 1.65), (3.2, 1.65)])

# column 2: preprocessing
box(ax, 3.8, 5.3, 3.3, 1.2, "Pose normalisation\nwrist origin, unit sphere,\n$T = 60$: $\\mathbf{X}_{norm}$", tint(G), G, fs=fs)
box(ax, 3.8, 3.75, 3.3, 1.2, "Wrist path\nmean-centred, in palm\nlengths, $T = 60$", tint(G), G, fs=fs)
box(ax, 3.8, 2.2, 3.3, 1.2, "Kinematic sequence\nSavitzky–Golay +\ncubic resampling", tint(H), H, fs=fs)
arrow(ax, (3.2, 5.1), (3.8, 5.9))
arrow(ax, (3.2, 4.85), (3.8, 4.35))
arrow(ax, (3.2, 4.6), (3.8, 2.8))

# column 3: matchers (per layer)
box(ax, 7.6, 5.0, 4.7, 2.1,
    "Layers 1–2: gesture gates (per template)\n$d_{DTW} \\leq \\tau_{DTW}$,  $D_{trans} \\leq \\tau_{trans}$\n"
    "$M_{avg} \\leq \\tau_{finger}$  or  $M_{seg} \\leq \\tau_{seg}$\n$d_{path} \\leq \\tau_{path}$,  $S_{fused} \\geq 0.55$",
    tint(G), G, fs=fs)
box(ax, 7.6, 2.55, 4.7, 2.0,
    "Layer 3: hand biometrics\nAnthroOK: $\\bar\\delta \\leq \\tau_A$, ≥ 4 of 5 within $2.2\\,\\tau_A$\n"
    "KinOK: $d_{rhythm} \\leq \\tau_K$, JerkRatio ≤ 1.75,\npeak phase ≤ 0.40, dwell limit", tint(H), H, fs=fs)
box(ax, 7.6, 0.35, 4.7, 1.75,
    "Layer 4: face anchor\nFaceOK: median cosine ≥ 0.530 and\nmajority of ≤ 6 sampled frames\n(look-alike band 0.400–0.530)", tint(F), F, fs=fs)
arrow(ax, (7.1, 5.9), (7.6, 6.05))
arrow(ax, (7.1, 4.35), (7.6, 5.4))
arrow(ax, (7.1, 5.6), (7.6, 3.9))
arrow(ax, (7.1, 2.8), (7.6, 3.2))
arrow(ax, (3.2, 1.25), (7.6, 1.25))

# column 4: decision
box(ax, 12.8, 2.35, 2.75, 3.0,
    "Decision rule\nGRANTED iff\n≥ 1 template passes\nall gesture gates\n$\\wedge$ FaceOK $\\wedge$ AnthroOK\n$\\wedge$ KinOK\n(soft consensus may\nwaive AnthroOK)",
    N, mf.INK2, fs=fs)
for y0, y1 in ((6.05, 4.9), (3.55, 3.85), (1.25, 2.8)):
    arrow(ax, (12.3, y0), (12.8, y1))

# column 5: outcome and aging
box(ax, 16.0, 4.6, 2.1, 1.05, "GRANTED /\nDENIED +\nreasons", "white", mf.INK, bold=True, fs=fs)
box(ax, 16.0, 2.35, 2.1, 1.7, "Guarded\ntemplate aging\n(after a grant)", N, fs=fs)
arrow(ax, (15.55, 4.4), (16.0, 5.1))
arrow(ax, (17.05, 4.6), (17.05, 4.05))

# enrolled profile
box(ax, 12.8, 0.35, 5.3, 1.45,
    "Enrolled profile: templates $\\mathbf{T}_1..\\mathbf{T}_5$, raw recordings,\n"
    "thresholds $\\tau_{DTW}, \\tau_{finger}, \\tau_{trans}, \\tau_{seg}, \\tau_{path}$,\n"
    "$\\mathbf{r}_{base}, \\tau_A$, kinematic baseline, $\\tau_K$, face embedding", "white", mf.INK2, fs=6.9)
arrow(ax, (14.2, 1.8), (14.2, 2.35), dashed=True)
arrow(ax, (17.05, 2.35), (17.05, 1.8), dashed=True)

handles = [Patch(fc=tint(F), ec=F, label="face"), Patch(fc=tint(G), ec=G, label="gesture"),
           Patch(fc=tint(H), ec=H, label="hand biometrics"),
           plt.Line2D([], [], color=mf.INK2, ls="--", lw=0.8, label="profile read / write")]
ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.998, 0.995), ncol=2,
          frameon=False, fontsize=6.8, handlelength=1.4, columnspacing=0.9)
fig.savefig(OUT, dpi=300, facecolor="white")
print("wrote", OUT)
