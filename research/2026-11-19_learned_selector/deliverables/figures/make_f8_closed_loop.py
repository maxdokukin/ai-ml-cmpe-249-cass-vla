"""f8_closed_loop and f8b_closed_family: closed-loop final run (PREREG4), seeds 1260-1459.
Usage: MPLBACKEND=Agg /home/user/CASS-VLA/.venv/bin/python make_f8_closed_loop.py [--pdf]
Writes PNG and SVG here; with --pdf also vector PDFs to paper/figures/. Same palette and style as make_figures.py.
Rates come from out/v6_closed/final/summary.json; CIs of the rates are a seed-clustered percentile bootstrap (10,000
resamples, same function and rng seed as scripts/closed_loop_analysis.py) over the episode rows (*.jsonl), asserted equal to the summary rates.
Differences and their CIs come from closed_loop_analysis.json."""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = "/home/user/CASS-VLA"
OUT = f"{R}/research/2026-11-19_learned_selector/deliverables/figures"
sys.path.insert(0, f"{R}/scripts")
import closed_loop_analysis as CA
J = lambda p: json.load(open(f"{R}/{p}"))
BG, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
MK = ["o", "s", "^", "D"]
plt.rcParams.update({"font.size": 18, "axes.titlesize": 20, "axes.labelsize": 18, "xtick.labelsize": 17,
    "ytick.labelsize": 17, "legend.fontsize": 17, "figure.facecolor": BG, "axes.facecolor": BG,
    "savefig.facecolor": BG, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.edgecolor": "#b9b8b3", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "svg.fonttype": "none", "pdf.fonttype": 42, "font.family": "DejaVu Sans"})
PDF = "--pdf" in sys.argv

def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=200)
    if PDF:
        fig.savefig(f"{R}/paper/figures/{name}.pdf")
    plt.close(fig)

S = J("out/v6_closed/final/summary.json")
A = J("out/v6_closed/final/closed_loop_analysis.json")["levels"]
LV = ["low", "mid", "high"]
POL = [("none", "no tools", C[1]), ("signed", "signed", C[0]), ("always_on", "always_on (3 calls)", INK)]
rate = {(r["policy"], r["level"]): r["collision"] for r in S["by_policy_level"]}
frate = {(r["family"], r["policy"], r["level"]): r["collision"] for r in S["by_family"]}
eps = CA.load(f"{R}/out/v6_closed/final")

def boot(policy, level, family=None):
    pairs = [(int(e["seed"]), float(e["collision"])) for e in eps
             if e["policy"] == policy and e["level"] == level and (family is None or e["family"] == family)]
    return CA.bootstrap(pairs)

def bars(ax, getrate, getci, ylim, label_fmt="{:.2f}"):
    w = 0.26
    for j, (p, lab, col) in enumerate(POL):
        for i, lv in enumerate(LV):
            x = i + (j - 1) * w
            m = getrate(p, lv); ci = getci(p, lv)
            assert abs(ci["mean"] - m) < 1e-9, (p, lv, ci["mean"], m)
            ax.bar(x, m, w * 0.92, color=col, label=lab if i == 0 else None, zorder=3)
            ax.errorbar(x, m, yerr=[[m - ci["lo"]], [ci["hi"] - m]], color=INK2 if p != "always_on" else "#8a8984", lw=2, capsize=4, zorder=4)
            ax.text(x, ci["hi"] + ylim * 0.015, label_fmt.format(m), ha="center", va="bottom", fontsize=15, color=INK, zorder=5)
    ax.set_xticks(range(3)); ax.set_ylim(0, ylim); ax.grid(axis="x", visible=False)

# f8: collision rate per policy and noise level, and lead_brake_cutin alone
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.33, 6.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
bars(a1, lambda p, l: rate[(p, l)], lambda p, l: boot(p, l), 0.42)
ratio = {lv: A[lv]["signed_calls_per_decision"] for lv in LV}
a1.set_xticklabels([f"{lv} noise\nsigned {ratio[lv]:.2f} calls\n= {ratio[lv] / 3:.2f} of always_on" for lv in LV], fontsize=12.5)
a1.set_ylabel("collision rate (episodes with a collision)")
a1.set_title("All six families (1,200 episodes per bar)", loc="left", fontsize=16)
FAM = "lead_brake_cutin"
bars(a2, lambda p, l: frate[(FAM, p, l)], lambda p, l: boot(p, l, FAM), 1.08)
a2.set_xticklabels([f"{lv} noise" for lv in LV]); a2.set_ylim(0, 1.08); a2.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
a2.set_title("lead_brake_cutin only (200 episodes per bar)", loc="left", fontsize=16)
h, l = a1.get_legend_handles_labels()
fig.legend(h, l, loc="upper left", ncol=3, frameon=False, fontsize=16, bbox_to_anchor=(0.005, 0.995))
fig.tight_layout(rect=(0, 0, 1, 0.92)); save(fig, "f8_closed_loop")

# f8b: signed minus always_on by family
FAMS = list(CA.FAMILIES)
fig, ax = plt.subplots(figsize=(13.33, 7.0))
col = [C[0], C[2], C[3]]; off = [-0.22, 0, 0.22]
for j, lv in enumerate(LV):
    for i, f in enumerate(FAMS):
        d = A[lv]["d1_by_family"][f]
        ax.errorbar(d["mean"], i + off[j], xerr=[[d["mean"] - d["lo"]], [d["hi"] - d["mean"]]], fmt=MK[j], color=col[j], ms=10, lw=2.2,
                    capsize=4, label=f"{lv} noise" if i == 0 else None, mec=BG, zorder=4)
ax.axvline(0, color=INK, lw=1.5)
ax.set_yticks(range(6)); ax.set_yticklabels(FAMS); ax.set_ylim(5.6, -0.6); ax.grid(axis="y", visible=False)
ax.set_xlabel("collision rate, signed minus always_on (95% CI, not corrected)")
ax.set_title("Where signed collides more than always_on: mostly lead_brake_cutin", loc="left")
ax.legend(frameon=False, loc="lower right")
fig.tight_layout(); save(fig, "f8b_closed_family")
print("ok", {k: round(v, 4) for k, v in ratio.items()})
