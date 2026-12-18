"""Figures for the joint final presentation (Max's sections), drawn to match Eshan's slides:
white background, DejaVu Sans, light horizontal grid, top/right spines off, legend below.
Usage: MPLBACKEND=Agg /home/user/CASS-VLA/.venv/bin/python make_joint_figures.py
Writes joint_*.png here (about 2000 px wide). Data: out/v4_eval/final_geom.json (open loop, seeds 1060-1159),
out/v6_closed/final/summary.json + closed_loop_analysis.json (closed loop, seeds 1260-1459). Rate CIs are the
seed bootstrap of make_f8_closed_loop.py (scripts/closed_loop_analysis.py), asserted equal to the summary rates."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D

R = "/home/user/CASS-VLA"
OUT = f"{R}/research/2026-11-19_learned_selector/deliverables/figures"
sys.path.insert(0, f"{R}/scripts")
import closed_loop_analysis as CA
J = lambda p: json.load(open(f"{R}/{p}"))
INK, INK2, GRID = "#1f2328", "#5f6670", "#e5e7ea"
BURG, DGREY, MGREY, LGREY = "#800020", "#5f6670", "#9aa0a6", "#c4c8ce"
GREY = DGREY
plt.rcParams.update({"font.size": 15, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,
    "ytick.labelsize": 14, "legend.fontsize": 14, "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.edgecolor": "#d0d4da", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.9, "axes.axisbelow": True,
    "font.family": "DejaVu Sans"})
LV = ["low", "mid", "high"]
W, DPI = 13.33, 150           # 2000 px wide
H3 = 4.28                     # same aspect as Eshan's three-panel figures (1432 x 460)

def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", dpi=DPI); plt.close(fig)

# ---------- method pipeline (Eshan's box style: pastel boxes, bold heading, short body, grey arrows)
def pipeline():
    fig = plt.figure(figsize=(13.62, 3.56)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 2043); ax.set_ylim(534, 0)
    boxes = [("Scene and\ncandidates", "up to 6 candidate\nmaneuvers for\nthe current\ndecision", "#f3f3f3"),
             ("Candidate\nfeatures", "who leads, its gap\nto the runner-up,\nsafety and\nocclusion cues", "#f3f3f3"),
             ("Small MLP", "predicts each\ntool's signed gain,\nwhich can be\nnegative", "#f3f3f3"),
             ("Call or abstain", "call the best tool,\nonly if its gain\nis above 0;\nelse no tool", "#f3f3f3"),
             ("Fixed ranker", "picks the maneuver\nfrom the tool's\nnoisy answer", "#f3f3f3")]
    w, gap, x0, y0, h = 320, 52, 106, 54, 380
    for i, (head, body, fill) in enumerate(boxes):
        x = x0 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0,rounding_size=6", fc=fill, ec=BURG if head == "Call or abstain" else "#d0d4da", lw=3.5 if head == "Call or abstain" else 2))
        ax.text(x + w / 2, y0 + 28, head, ha="center", va="top", fontsize=17, fontweight="bold", color=BURG if head == "Call or abstain" else INK, linespacing=1.25)
        ax.text(x + w / 2, y0 + 245, body, ha="center", va="center", fontsize=15, color=INK, linespacing=1.4)
        if i < 4:
            ax.add_patch(FancyArrowPatch((x + w + 10, y0 + h / 2), (x + w + gap - 10, y0 + h / 2), arrowstyle="-|>",
                                         mutation_scale=22, lw=3, color="#5f6670"))
    ax.text(1021, 490, "trained on oracle outcomes (best-tool gain from re-simulation)   ·   no threshold to tune   ·   3 tools: ROI, depth, collision check",
            ha="center", va="center", fontsize=14.5, color="#5f6670")
    save(fig, "joint_method")

# ---------- open loop: accuracy vs calls, three noise levels
G = J("out/v4_eval/final_geom.json")["results"]
X = [b / 20 for b in range(21)]
SER = [("signed", "signed (learned selector)", BURG, "-", 3.8), ("frozen", "frozen MLP", DGREY, "--", 2.2),
       ("signed_scene", "scene-only twin", MGREY, "-", 1.6), ("uncertainty_margin", "ranker margin", MGREY, "-.", 2.2)]
def curves(key, ao_key, ylabel, name, levels=LV, figsize=(W, H3)):
    fig, axs = plt.subplots(1, len(levels), figsize=figsize, sharey=True)
    axs = np.atleast_1d(axs)
    for ax, lv in zip(axs, levels):
        r = G[f"final/{lv}"]
        for m, lab, col, ls, lw in SER:
            ax.plot(X, r[m][key], color=col, ls=ls, lw=lw)
        ax.axhline(r["always_on"][ao_key], color=DGREY, ls=":", lw=2.2)
        ax.axvline(0.6, color="#d0d4da", lw=1.2, zorder=1); 
        ax.set_title(f"{lv} tool noise", color=INK); ax.set_xlim(-0.03, 1.03); ax.set_xticks([0, .2, .4, .6, .8, 1.0])
        ax.set_xlabel("Calls per decision"); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel(ylabel)
    hs = [Line2D([], [], color=c, ls=ls, lw=lw) for _, _, c, ls, lw in SER] + [Line2D([], [], color=DGREY, ls=":", lw=2.2)]
    ls_ = [s[1] for s in SER] + ["Always-on (3 calls)"]
    fig.legend(hs, ls_, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.005), fontsize=14, handlelength=2.6, columnspacing=1.6)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); save(fig, name)

# ---------- closed loop: collision rate per policy, per noise level
S = J("out/v6_closed/final/summary.json")
A = J("out/v6_closed/final/closed_loop_analysis.json")["levels"]
rate = {(r["policy"], r["level"]): r["collision"] for r in S["by_policy_level"]}
frate = {(r["family"], r["policy"], r["level"]): r["collision"] for r in S["by_family"]}
eps = CA.load(f"{R}/out/v6_closed/final")
def boot(policy, level, family=None):
    pairs = [(int(e["seed"]), float(e["collision"])) for e in eps
             if e["policy"] == policy and e["level"] == level and (family is None or e["family"] == family)]
    return CA.bootstrap(pairs)
POL = [("none", "no tools", LGREY), ("signed", "signed (0.2 of always-on's calls)", BURG), ("always_on", "always-on (3 calls)", DGREY)]
FAM = "lead_brake_cutin"
def closed():
    fig, axs = plt.subplots(1, 3, figsize=(W, H3), sharey=True)
    w = 0.26
    for ax, lv in zip(axs, LV):
        for g, fam in enumerate([None, FAM]):
            for j, (p, lab, col) in enumerate(POL):
                m = rate[(p, lv)] if fam is None else frate[(FAM, p, lv)]
                ci = boot(p, lv, fam); assert abs(ci["mean"] - m) < 1e-9, (p, lv, fam, ci["mean"], m)
                x = g + (j - 1) * w
                ax.bar(x, m, w * 0.92, color=col, zorder=3)
                ax.errorbar(x, m, yerr=[[m - ci["lo"]], [ci["hi"] - m]], color=INK, lw=1.6, capsize=3, zorder=4)
                ax.text(x, ci["hi"] + 0.02, f"{m:.2f}", ha="center", va="bottom", fontsize=11.5, color=INK, zorder=5)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["all six families", "lead_brake_cutin"], fontsize=13)
        ax.set_xlim(-0.55, 1.55); ax.set_ylim(0, 1.0); ax.set_title(f"{lv} tool noise", color=INK); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("Collision rate")
    hs = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in POL]
    fig.legend(hs, [l for _, l, _ in POL], loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.005), fontsize=14, columnspacing=2.0)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); save(fig, "joint_closed_loop")

# ---------- limitations: signed minus always-on by family, closed loop
def family_gap():
    FAMS = list(CA.FAMILIES)
    fig, axs = plt.subplots(1, 3, figsize=(W, 5.0), sharey=True, sharex=True)
    for ax, lv in zip(axs, LV):
        mk = {"low": "o", "mid": "s", "high": "^"}[lv]
        for i, f in enumerate(FAMS):
            d = A[lv]["d1_by_family"][f]
            hot = f == FAM
            ax.errorbar(d["mean"], i, xerr=[[d["mean"] - d["lo"]], [d["hi"] - d["mean"]]], fmt=mk, color=BURG if hot else MGREY,
                        ms=9 if hot else 7, lw=2.4 if hot else 1.8, capsize=4, zorder=4)
        ax.axvline(0, color=DGREY, lw=1.4)
        ax.set_title(f"{lv} tool noise", color=INK); ax.set_yticks(range(6)); ax.set_yticklabels(FAMS)
        ax.set_ylim(5.6, -0.6); ax.set_xlim(-0.08, 0.55); ax.set_xticks([0, 0.2, 0.4])
        ax.grid(axis="y", visible=False); ax.set_xlabel("collision rate difference")
    fig.tight_layout(); save(fig, "joint_family_gap")

# ---------- intro slide: three MetaDrive frames, hazard ringed (crop 513 x 360 px, same aspect as the slide frames)
def scenes():
    from matplotlib.patches import Ellipse
    from matplotlib import image as mpimg
    F = f"{R}/out/v2_frames"
    items = [("scene_pedestrian", f"{R}/docs/final/figures/vlm_pedestrian_frame.png", 127, (382, 152), (36, 46), (410, 118)),
             ("scene_light", f"{F}/ambiguous_light/411_5.5.png", 60, (327, 78), (250, 58), (327, 128)),
             ("scene_blockage", f"{F}/lane_blockage/403_4.0.png", 120, (350, 145), (210, 110), (255, 215))]
    for name, path, x0, (cx, cy), (ew, eh), (qx, qy) in items:
        im = mpimg.imread(path)[:, x0:x0 + 513]
        fig = plt.figure(figsize=(5.13, 3.6), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
        ax.imshow(im, extent=(0, 513, 360, 0)); ax.set_xlim(0, 513); ax.set_ylim(360, 0)
        ax.add_patch(Ellipse((cx - x0, cy), ew, eh, fill=False, ec=BURG, lw=3.2, ls=(0, (4, 2.5))))
        ax.text(qx - x0, qy, "?", color=BURG, fontsize=30, fontweight="bold", ha="center", va="center",
                path_effects=[__import__("matplotlib.patheffects", fromlist=["x"]).withStroke(linewidth=3, foreground="white")])
        save(fig, f"joint_{name}")

if __name__ == "__main__":
    if sys.argv[1:] == ["scenes"]:
        scenes(); sys.exit()
    pipeline()
    curves("curve", "mean_acc", "Top-1 accuracy", "joint_open_loop")
    closed()
    family_gap()
    # backup: accuracy and oracle unsafe-label rate at mid noise
    fig, axs = plt.subplots(1, 2, figsize=(W, H3), sharey=False)
    r = G["final/mid"]
    for ax, key, ao_key, yl in zip(axs, ["curve", "unsafe_curve"], ["mean_acc", "mean_unsafe"],
                                   ["Top-1 accuracy", "Unsafe-label rate (oracle)"]):
        for m, lab, col, ls, lw in SER:
            ax.plot(X, r[m][key], color=col, ls=ls, lw=lw)
        ax.axhline(r["always_on"][ao_key], color=DGREY, ls=":", lw=2.2); ax.axvline(0.6, color="#d0d4da", lw=1.2, zorder=1)
        ax.set_xlim(-0.03, 1.03); ax.set_xticks([0, .2, .4, .6, .8, 1.0]); ax.set_xlabel("Calls per decision"); ax.set_ylabel(yl)
        ax.grid(axis="x", visible=False)
    axs[0].set_title("accuracy, mid tool noise", color=INK); axs[1].set_title("unsafe label, mid tool noise", color=INK)
    hs = [Line2D([], [], color=c, ls=ls, lw=lw) for _, _, c, ls, lw in SER] + [Line2D([], [], color=DGREY, ls=":", lw=2.2)]
    fig.legend(hs, [s[1] for s in SER] + ["Always-on (3 calls)"], loc="lower center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, -0.005), fontsize=14, handlelength=2.6, columnspacing=1.6)
    fig.tight_layout(rect=(0, 0.1, 1, 1)); save(fig, "joint_unsafe_mid")
    print("ok")
    scenes()
