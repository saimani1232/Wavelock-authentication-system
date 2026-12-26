"""
Report figures, batch 3: diagrams for Chapters 1, 2 and Sections 4.1-4.2.
Run from gesture_auth_project/:  python report/scripts/make_figures_batch3.py [name ...]
Existing-method figures are drawn only from the descriptions in the cited papers
(notes/papers_index.md); nothing is added that the papers do not describe.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt                                         # noqa: E402
from matplotlib.patches import Patch                                    # noqa: E402
from make_figures import (box, arrow, poly_arrow, canvas, tint, save, INK, INK2,  # noqa: E402
                          FACE_C, GEST_C, HAND_C)

NEUTRAL = "#f4f3ef"


def fig_wavelock_concept():
    W, H = 15.8, 7.2
    fig, ax = canvas(W, H)
    box(ax, 0.3, 2.9, 2.6, 1.4, "One RGB webcam\n3 s recording", NEUTRAL)
    rows = [(5.2, "Who is in front of the camera?", "Face anchor\nYuNet + SFace, cosine ≥ 0.530", FACE_C),
            (3.1, "What is performed?  (secret)", "Gesture gates\nDTW, finger states, finger order,\nsegments, wrist path", GEST_C),
            (1.0, "Whose hand, moving how?", "Hand biometrics\n5 bone ratios + kinematics\n(jerk, rhythm, pauses)", HAND_C)]
    for y, q, t, c in rows:
        box(ax, 4.0, y, 5.0, 1.45, t, tint(c), c, fs=7.6)
        ax.text(6.5, y + 1.6, q, ha="center", fontsize=7.6, style="italic", color=INK2)
        arrow(ax, (2.9, 3.6), (4.0, y + 0.72))
        arrow(ax, (9.0, y + 0.72), (10.3, 3.6))
    box(ax, 10.3, 2.85, 2.6, 1.5, "Logical AND of all\nchecks (one\ndocumented override)", NEUTRAL)
    box(ax, 13.4, 2.95, 2.1, 1.3, "ACCESS\nGRANTED /\nDENIED + reason", "white", INK, bold=True, fs=7.4)
    arrow(ax, (12.9, 3.6), (13.4, 3.6))
    save(fig, "fig_wavelock_concept.png")


def fig_survey_taxonomy():
    W, H = 15.8, 9.6
    fig, ax = canvas(W, H)
    box(ax, 5.4, 8.4, 5.0, 0.9, "Literature surveyed for WaveLock", NEUTRAL, INK, bold=True)
    groups = [
        (0.2, "Attacks on\nknowledge-based login", ["Shoulder surfing\n[Tari 2006]", "Smudge attacks\n[Aviv 2010]"]),
        (3.35, "In-air gesture\nauthentication", ["AirAuth, depth + DTW\n[Aumi 2014]", "Leap Password\n[Chahar 2015]",
                                                 "DTW-KNN, Leap Motion\n[Shin 2022]", "In-air signature\n[Guerra-Segura 2021]",
                                                 "IMU dominant hand\n[Guo 2023]", "Finger motion + EEG\n[Behera 2021]"]),
        (6.5, "Skeleton-based\ngesture recognition", ["DTW on depth data\n[Plouffe 2016]", "CNN on skeletons\n[Devineau 2018]", "MediaPipe + ST-GCN\n[Okano 2024]"]),
        (9.65, "Physiological and\nbehavioural traits", ["Hand geometry\n[Sanchez-Reillo 2000]", "Minimum-jerk motion\n[Flash 1985]"]),
        (12.8, "Fusion and enabling\ntechnology", ["Classifier fusion\n[Kittler 1998]", "MediaPipe Hands\n[Zhang 2020]", "YuNet / SFace\n[Wu 2023; Zhong 2021]"]),
    ]
    for x, title, items in groups:
        box(ax, x, 6.6, 2.9, 1.15, title, tint(GEST_C, 0.88), GEST_C, bold=True, fs=7.0)
        poly_arrow(ax, [(7.9, 8.4), (7.9, 8.05), (x + 1.45, 8.05), (x + 1.45, 7.75)])
        y = 6.2
        for it in items:
            box(ax, x + 0.1, y - 0.95, 2.7, 0.85, it, "white", INK2, fs=6.6)
            y -= 1.05
    save(fig, "fig_survey_taxonomy.png")


def fig_existing_airauth():
    """AirAuth pipeline as described by Aumi and Kratz (CHI 2014, Fig. 4 and text)."""
    W, H = 15.8, 7.4
    fig, ax = canvas(W, H)
    top = 6.0
    row = [(0.2, "In-air hand\ngesture"), (4.1, "Short-range depth\ncamera (Senz3D)"),
           (8.0, "Six 3-D points: 5 finger-\ntips + hand centre"), (11.9, "Normalise and\nmean-shift points")]
    for x, t in row:
        box(ax, x, top, 3.6, 1.0, t, NEUTRAL)
    for x in (3.8, 7.7, 11.6):
        arrow(ax, (x, top + 0.5), (x + 0.3, top + 0.5))
    poly_arrow(ax, [(13.7, top), (13.7, 5.55), (2.1, 5.55), (2.1, 4.85)])
    arrow(ax, (6.9, 5.55), (6.9, 4.85))
    box(ax, 0.2, 3.65, 3.8, 1.2, "Enrolment: gesture entered\nthree times → user template", "white", INK2)
    box(ax, 4.9, 3.65, 4.0, 1.2, "Authentication: DTW distance\nbetween gesture and template", "white", INK2)
    arrow(ax, (4.0, 4.25), (4.9, 4.25), dashed=True)
    box(ax, 9.7, 3.65, 2.5, 1.2, "Distance < ε ?", NEUTRAL)
    arrow(ax, (8.9, 4.25), (9.7, 4.25))
    box(ax, 13.0, 4.45, 2.6, 0.85, "User authenticated", tint("#0ca30c", 0.75), "#0ca30c", bold=True, fs=7.2)
    box(ax, 13.0, 3.2, 2.6, 0.85, "User rejected", tint("#d03b3b", 0.8), "#d03b3b", bold=True, fs=7.2)
    arrow(ax, (12.2, 4.5), (13.0, 4.85)); arrow(ax, (12.2, 4.0), (13.0, 3.65))
    ax.text(12.3, 4.95, "yes", fontsize=6.8, style="italic", color=INK2)
    ax.text(12.3, 3.45, "no", fontsize=6.8, style="italic", color=INK2)
    poly_arrow(ax, [(15.6, 4.45), (15.75, 4.45), (15.75, 2.75), (2.1, 2.75), (2.1, 3.65)], dashed=True)
    ax.text(4.3, 2.45, "template update after authentication (as drawn in the paper)", fontsize=6.8, style="italic", color=INK2)
    ax.text(0.2, 1.2, "Reported: 15 participants; per-gesture accuracy about 0.95-1.00, 100% for user-defined gestures.",
            fontsize=7.4, color=INK2)
    save(fig, "fig_existing_method_1.png")


def fig_existing_leap_password():
    """aLPhabet pipeline of Leap Password as described by Chahar et al. (BTAS 2015, Fig. 2 and Sec. 2)."""
    W, H = 15.8, 10.0
    fig, ax = canvas(W, H)
    box(ax, 5.4, 8.7, 5.0, 1.0, "Leap Motion sensor (120 fps)\nsix finger-tap gestures", NEUTRAL)
    feats = [(0.6, "Geometry: 10 finger lengths\n+ 2 palm widths", HAND_C),
             (5.95, "Timing: 5 intervals\nbetween gestures", HAND_C),
             (11.3, "Password: Levenshtein distance\nto the enrolled gesture string", GEST_C)]
    for x, t, c in feats:
        box(ax, x, 6.7, 3.9, 1.2, t, tint(c), c, fs=7.4)
        arrow(ax, (7.9, 8.7), (x + 1.95, 7.9))
        arrow(ax, (x + 1.95, 6.7), (7.9, 5.95))
    box(ax, 5.9, 4.85, 4.0, 1.1, "CMIM feature selection", NEUTRAL)
    for x in (1.6, 5.9, 10.2):
        box(ax, x, 2.7, 4.0, 1.0, {1.6: "Naive Bayes", 5.9: "Neural network", 10.2: "Random decision forest"}[x], "white", INK2)
        arrow(ax, (7.9, 4.85), (x + 2.0, 3.7))
        arrow(ax, (x + 2.0, 2.7), (7.9, 1.95))
    box(ax, 5.4, 0.85, 5.0, 1.1, "Weighted match-score fusion\n→ verification decision", NEUTRAL, INK)
    ax.text(0.3, 0.2, "Reported: 150 subjects; 81.17% GAR at 1% FAR; 8% of shoulder-surfing spoof attempts accepted.",
            fontsize=7.4, color=INK2)
    save(fig, "fig_existing_method_2.png")


ALL = {"concept": fig_wavelock_concept, "taxonomy": fig_survey_taxonomy,
       "airauth": fig_existing_airauth, "leap": fig_existing_leap_password}

if __name__ == "__main__":
    for w in (sys.argv[1:] or list(ALL)):
        ALL[w]()
