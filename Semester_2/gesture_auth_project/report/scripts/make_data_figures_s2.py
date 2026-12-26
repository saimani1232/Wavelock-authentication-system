"""
Semester-2 report: data figures and the survey-topic map.

Run from gesture_auth_project/:  python report/scripts/make_data_figures_s2.py [name ...]
Output: report/figures_s2/*.png, 300 dpi, at most 15.8 cm wide.

Sources (nothing is retyped):
  trim_example    one real raw enrolment recording, read locally through
                  gesture_compare (only derived motion values are plotted);
                  the kept span comes from gesture_compare.trim_still_frames.
  loo_ablation    notes/results/semester2/real_eval_all_profiles_2026-10-22.json, variant current (MEASURED, 9 users)
  attack_bench    notes/results/journal/bench_summary.json (SIMULATED)
  survey_topics   the source keys used in report/chapters_s2/02_literature_survey.md
  copies          docs/journal/figures/fig_thumb_reach.png, fig_timing_shift.png,
                  fig_ui_liveness.png and report/figures/fig_architecture.png,
                  copied unchanged.
"""
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, PROJECT)

import make_figures_s2 as mf                                                 # noqa: E402
from make_figures_s2 import BLUE, ORANGE, AQUA, PURPLE, GREY, INK, INK2, CM, W, plt   # noqa: E402

RES = os.path.join(PROJECT, "notes", "results")
CONFIRMED = ["lib", "res", "saimani", "test", "umesh"]       # evaluate_real_recordings.CONFIRMED_DISTINCT


def axes_style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#b9b8b2")
    ax.tick_params(colors=INK2, labelsize=7.5, length=2.5)
    ax.grid(axis="x" if ax.get_ylabel() == "" else "y", color="#e6e5e0", lw=0.5, zorder=0)
    ax.set_axisbelow(True)


def save_plain(fig, name):
    os.makedirs(mf.OUT, exist_ok=True)
    path = os.path.join(mf.OUT, name)
    fig.savefig(path, dpi=mf.DPI, facecolor="white", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("wrote", os.path.normpath(path))


# ------------------------------------------------------------------ trim example (MEASURED)
def fig_trim_example():
    from gesture_compare import load_user_raw_templates, trim_still_frames, TRIM_KEEP_FROM, TRIM_KEEP_TO
    templates = os.path.join(PROJECT, "templates")
    best = None                                   # recording with the most frames removed by the trim
    for u in CONFIRMED:
        raws = load_user_raw_templates(u, 5, templates)
        for i, raw in enumerate(raws):
            raw = np.asarray(raw, dtype=np.float64)
            removed = raw.shape[0] - trim_still_frames(raw).shape[0]
            if best is None or removed > best[0]:
                best = (removed, u, i + 1, raw)
    removed, user, rec, raw = best
    n = raw.shape[0]
    step = np.linalg.norm(np.diff(raw[:, :, :2], axis=0), axis=2).sum(axis=1)
    cum = np.concatenate([[0.0], np.cumsum(step)]) / step.sum()
    kept = trim_still_frames(raw)
    # locate the kept span inside the recording (trim_still_frames returns a contiguous slice)
    a = next(k for k in range(n - kept.shape[0] + 1) if np.array_equal(raw[k:k + kept.shape[0]], kept))
    b = a + kept.shape[0]
    print(f"trim example: profile {user}, recording {rec}: {n} frames, kept {a}..{b - 1} ({b - a} frames)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(W * CM, 5.6 * CM), gridspec_kw=dict(wspace=0.32))
    frames = np.arange(n)
    for ax in (ax1, ax2):
        ax.axvspan(a - 0.5, b - 0.5, color=mf.tint(AQUA, 0.8), lw=0, zorder=0.5)
    ax1.plot(np.arange(1, n), step / step.max(), color=BLUE, lw=1.2, zorder=3)
    ax1.set_xlabel("Frame", fontsize=8, color=INK)
    ax1.set_ylabel("Landmark motion per frame\n(relative to the maximum)", fontsize=8, color=INK)
    ax1.set_title("(a) Motion between consecutive frames", fontsize=8, color=INK)
    ax2.plot(frames, cum, color=BLUE, lw=1.2, zorder=3)
    for q, txt in ((TRIM_KEEP_FROM, f"{TRIM_KEEP_FROM:.0%}"), (TRIM_KEEP_TO, f"{TRIM_KEEP_TO:.0%}")):
        ax2.axhline(q, color=ORANGE, lw=0.9, ls="--", zorder=2)
        ax2.text(n - 1, q + (0.03 if q < 0.5 else -0.03), txt, ha="right", va="bottom" if q < 0.5 else "top",
                 fontsize=7, color=INK2)
    ax2.set_xlabel("Frame", fontsize=8, color=INK)
    ax2.set_ylabel("Cumulative motion (fraction)", fontsize=8, color=INK)
    ax2.set_title("(b) Cumulative motion and the kept span", fontsize=8, color=INK)
    ax2.text(a + 1.5, 0.86, f"kept: frames {a}-{b - 1}\n({b - a} of {n})", ha="left", va="center",
             fontsize=7, color=INK)
    for ax in (ax1, ax2):
        ax.set_xlim(-0.5, n - 0.5)
        axes_style(ax)
    save_plain(fig, "fig_s2_trim_example.png")
    return user, rec, n, a, b


# ------------------------------------------------------------------ leave-one-out ablation (MEASURED)
def fig_loo_ablation():
    s = json.load(open(os.path.join(RES, "semester2", "real_eval_all_profiles_2026-10-22.json")))["current"]["summary"]
    rows = [("dtw_only", "DTW only (AirAuth-style)"), ("dtw_knn", "DTW-KNN, k = 3 (Shin et al.)"),
            ("macro", "Gesture gates"), ("macro+anthro", "Gesture gates + hand anatomy"),
            ("macro+kin", "Gesture gates + kinematics"), ("granted", "Full gesture decision (WaveLock)")]
    fig, ax = plt.subplots(figsize=(W * CM, 6.0 * CM))
    y = np.arange(len(rows))[::-1]
    for yi, (key, lab) in zip(y, rows):
        g = s["genuine"][key]; im = s["impostor"][key]
        col = ORANGE if key == "granted" else BLUE
        ax.barh(yi, g["pct"], height=0.5, color=col, zorder=3)
        ax.errorbar(g["pct"], yi, xerr=[[g["pct"] - g["ci95"][0]], [g["ci95"][1] - g["pct"]]],
                    fmt="none", ecolor=INK, elinewidth=0.8, capsize=2.5, zorder=4)
        ax.text(101.5, yi, f"genuine {g['k']}/{g['n']}   impostors {im['k']}/{im['n']}", va="center",
                fontsize=7.2, color=INK)
    ax.set_yticks(y, [lab for _, lab in rows], fontsize=7.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Genuine attempts accepted (%), with 95% Clopper-Pearson interval", fontsize=8, color=INK)
    axes_style(ax)
    ax.grid(axis="x", color="#e6e5e0", lw=0.5); ax.grid(axis="y", visible=False)
    save_plain(fig, "fig_s2_loo_ablation.png")


# ------------------------------------------------------------------ per-attack benchmark (SIMULATED)
def fig_attack_bench():
    d = json.load(open(os.path.join(RES, "journal", "bench_summary.json")))
    from scipy.stats import beta

    def cp(k, n):
        lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
        hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
        return 100 * lo, 100 * hi

    fig, axes = plt.subplots(1, 2, figsize=(W * CM, 6.4 * CM), gridspec_kw=dict(wspace=0.95, width_ratios=[1, 1]))
    for ax, mod, title in ((axes[0], "hand", "(a) Hand-only benchmark"), (axes[1], "multi", "(b) Multimodal benchmark")):
        items = list(d[mod].items())
        labels, first, last = [], [], []
        for name, v in items:
            labels.append(name.split(". ", 1)[1].replace("Perfect replay", "Replay").replace(" (Face + Gesture)", "")
                          .replace("Genuine User Variations", "Genuine").replace("Genuine User", "Genuine")
                          .replace("Zero-Effort Impostors", "Zero-effort").replace("Zero-Effort Impostor", "Zero-effort")
                          .replace("Photo + perfect replay", "Photo + replay")
                          .replace("Look-alike + perfect replay", "Look-alike + replay"))
            first.append((v["accepted"][0], v["n"]))
            last.append((v["accepted"][-1], v["n"]))
        y = np.arange(len(items))[::-1]
        h = 0.36
        for yi, (k0, n0), (k1, n1) in zip(y, first, last):
            ax.barh(yi + h / 2, 100 * k0 / n0, height=h, color=mf.tint(BLUE, 0.45), zorder=3)
            ax.barh(yi - h / 2, 100 * k1 / n1, height=h, color=BLUE, zorder=3)
            lo, hi = cp(k1, n1)
            ax.errorbar(100 * k1 / n1, yi - h / 2, xerr=[[100 * k1 / n1 - lo], [hi - 100 * k1 / n1]], fmt="none",
                        ecolor=INK, elinewidth=0.7, capsize=2, zorder=4)
            ax.text(102, yi - h / 2, f"{k1}/{n1}", va="center", fontsize=6.8, color=INK)
        ax.set_yticks(y, labels, fontsize=7.2)
        ax.set_xlim(0, 100)
        ax.set_title(title, fontsize=8, color=INK)
        ax.set_xlabel("Accepted (%)", fontsize=8, color=INK)
        axes_style(ax)
        ax.grid(axis="x", color="#e6e5e0", lw=0.5); ax.grid(axis="y", visible=False)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=mf.tint(BLUE, 0.45), label="gesture gates only"),
                        Patch(color=BLUE, label="full system (with 95% interval)")],
               loc="lower center", ncol=2, fontsize=7.2, frameon=False, bbox_to_anchor=(0.5, -0.1))
    save_plain(fig, "fig_s2_attack_bench.png")


# ------------------------------------------------------------------ survey topics (no data)
def fig_survey_topics():
    fig, ax = mf.canvas()
    top = mf.TOP - 0.2
    ax.text(0.1, top, "First semester (recap, Section 2.1.1)", fontsize=7.8, weight="bold", color=GREY, va="center")
    s1 = [("Attacks on secrets", "Tari 2006\nAviv 2010"),
          ("In-air gesture\nauthentication", "Aumi 2014, Chahar 2015\nShin 2022\nGuerra-Segura 2021\nGuo 2023, Behera 2021"),
          ("Gesture\nrecognition", "Plouffe 2016\nDevineau 2018\nOkano 2024"),
          ("Hand traits and\nfusion", "Sanchez-Reillo 2000\nFlash 1985\nKittler 1998"),
          ("Enabling\nmodels", "Zhang 2020\nWu 2023\nZhong 2021")]
    s2 = [("Face presentation\nattacks", "Ramachandra 2017\nChingovska 2012\nISO/IEC 30107-3"),
          ("Liveness by\nmotion / challenge", "Pan 2007\nKollreider 2007"),
          ("Performance testing\nand reporting", "Mansfield 2002\nISO/IEC 19795-1\nClopper 1934"),
          ("Adaptive template\nupdate", "Uludag 2004\nRattani 2009"),
          ("Template\nprotection", "Jain 2008\nISO/IEC 24745\nMicrosoft DPAPI"),
          ("End-point\ndetection", "Rabiner 1975")]

    def row(items, y0, color):
        n = len(items); gap = 0.18; w = (W - 0.2 - gap * (n - 1)) / n
        lh = mf.FS * mf.LH
        nt = max(t.count("\n") + 1 for t, _ in items)
        nb = max(b.count("\n") + 1 for _, b in items)
        hh = (nt + nb) * lh + 0.25 + mf.PAD
        for i, (title, body) in enumerate(items):
            x = 0.1 + i * (w + gap)
            mf.box(ax, x, y0, w, "", color, h=hh)
            ax.text(x + w / 2, y0 - 0.2 - nt * lh / 2, title, ha="center", va="center", fontsize=mf.FS,
                    weight="bold", color=INK, linespacing=1.1, zorder=3)
            ax.text(x + w / 2, y0 - 0.2 - nt * lh - 0.25, body, ha="center", va="top", fontsize=mf.FS,
                    color=INK, linespacing=1.15, zorder=3)
        return y0 - hh

    y = row(s1, top - 0.35, GREY)
    ax.text(0.1, y - 0.45, "Second semester (new, Sections 2.1.2-2.1.8)", fontsize=7.8, weight="bold", color=BLUE,
            va="center")
    row(s2, y - 0.8, BLUE)
    mf.save(fig, "fig_s2_survey_topics.png")


def copies():
    pairs = [(os.path.join(PROJECT, "docs", "journal", "figures", f), f)
             for f in ("fig_thumb_reach.png", "fig_timing_shift.png", "fig_ui_liveness.png")]
    pairs.append((os.path.join(PROJECT, "report", "figures", "fig_architecture.png"), "fig_s1_architecture.png"))
    for src, dst in pairs:
        shutil.copy2(src, os.path.join(mf.OUT, dst))
        print("copied", dst)


def _grid(paths, labels, cols, out, width_px=3600, gap=24):
    """Screenshots side by side with (a), (b), ... labels below; saved at 300 dpi."""
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(p).convert("RGB") for p in paths]
    cw = (width_px - gap * (cols - 1)) // cols
    ims = [im.resize((cw, int(im.height * cw / im.width))) for im in ims]
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    lab_h = 70
    heights = [max(im.height for im in r) + lab_h for r in rows]
    sheet = Image.new("RGB", (width_px, sum(heights) + gap * (len(rows) - 1)), "white")
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/times.ttf", 46)
    except OSError:
        font = ImageFont.load_default()
    draw = ImageDraw.Draw(sheet)
    y, k = 0, 0
    for r, h in zip(rows, heights):
        for c, im in enumerate(r):
            x = c * (cw + gap)
            sheet.paste(im, (x, y))
            draw.rectangle([x, y, x + cw - 1, y + im.height - 1], outline="#b9b8b2", width=2)
            draw.text((x + cw / 2, y + im.height + 12), labels[k], fill="black", font=font, anchor="ma")
            k += 1
        y += h + gap
    sheet.save(os.path.join(mf.OUT, out), dpi=(300, 300))
    print("wrote", out, sheet.size)


SHOTS = os.environ.get("WL_SHOTS", "")       # folder with the browser-test screenshots


def fig_web_pages():
    names = ["normal_20_dashboard_light", "normal_06_register_review", "normal_10_signin_granted",
             "normal_11_signin_denied"]
    labels = ["(a) Dashboard", "(b) Register: review", "(c) Sign in: granted", "(d) Sign in: denied"]
    _grid([os.path.join(SHOTS, "web", n + ".png") for n in names], labels, 2, "fig_s2_web_pages.png")


def fig_mobile_pages():
    names = ["mobile_02_register_done", "mobile_03_liveness_passed", "mobile_04_granted", "mobile_05_denied"]
    labels = ["(a) Registered", "(b) Liveness passed", "(c) Granted", "(d) Denied"]
    _grid([os.path.join(SHOTS, "mobile", n + ".png") for n in names], labels, 4, "fig_s2_mobile_pages.png")


FIGURES = {"web_pages": fig_web_pages, "mobile_pages": fig_mobile_pages, "trim_example": fig_trim_example, "loo_ablation": fig_loo_ablation, "attack_bench": fig_attack_bench,
           "survey_topics": fig_survey_topics, "copies": copies}

if __name__ == "__main__":
    default = [n for n in FIGURES if SHOTS or n not in ("web_pages", "mobile_pages")]
    for name in (sys.argv[1:] or default):
        FIGURES[name]()
