"""Collect and draw the images used by doc/slides/eshan_slides.pptx into doc/slides/visuals/.

Run from the repo root:  MPLBACKEND=Agg .venv/bin/python doc/slides/make_visuals.py
Needs pdftoppm (poppler) for the vector figures in paper/figures/.

- Max's pipeline figure is copied unchanged from research/2026-11-19_learned_selector/deliverables/figures/.
- The VoI accuracy curve is rendered at 200 dpi from paper/figures/voi_pareto_acc.pdf.
- Three new diagrams are drawn here: the landscape 2x2, the VoI flow and the VLM "sees it, then ignores it" panel.
  The VLM panel reads the model's replies from out/vlm_probe/report.json, so no reply is typed by hand.
"""
import json
import os
import re
import shutil
import subprocess

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "doc/slides/visuals")
MAXFIG = os.path.join(ROOT, "research/2026-11-19_learned_selector/deliverables/figures")

# Max's palette (figures/INDEX.md) and his pipeline box fills
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, GREY = "#1f2328", "#5f6670"
FILL_BLUE, FILL_PEACH, FILL_GREEN, PAPER = "#e8eef8", "#fbeee6", "#e6f4ef", "#f8f8f6"

COPY = {  # Max's figure, unchanged
    "c1_pipeline.png": "f0_pipeline.png",
}
RENDER = {  # Eshan's vector figure
    "c2_voi_pareto_acc.png": "voi_pareto_acc.pdf",
}
FRAME = os.path.join(ROOT, "out/frames_dev/occluded_pedestrian/100_2.0.png")


def box(ax, x, y, w, h, fill, title, body, title_color=INK, size=13):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04", fc=fill, ec="#c9ced6", lw=1.2))
    ax.text(x + w / 2, y + h - 0.12, title, ha="center", va="top", fontsize=size + 1, fontweight="bold", color=title_color, wrap=True)
    ax.text(x + w / 2, y + h / 2 - 0.12, body, ha="center", va="center", fontsize=size, color=INK, linespacing=1.35)


def landscape(path):
    """2x2: what the selector sees (scene only vs scene + candidates) against how it decides (learned vs reasoned)."""
    fig, ax = plt.subplots(figsize=(13.33, 6.2), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10), ax.set_ylim(0, 6.2), ax.axis("off")
    cells = {
        (0, 1): (PAPER, "Learned, scene only", "DriveAgent-R1 learns when to use tools\nfrom the image; our scene-only\nablation (signed_scene)", GREY),
        (1, 1): (FILL_BLUE, "Learned, sees the candidates", "Contribution 1: learned selector\n(Max): predicts each tool's gain\nfrom 39 scene + candidate features", BLUE),
        (0, 0): (PAPER, "Reasoned, scene only", "Ranker-margin uncertainty trigger\n(our main baseline): calls when\nthe top two scores are close", GREY),
        (1, 0): (FILL_PEACH, "Reasoned, sees the candidates", "Contribution 2: counterfactual VoI\n(Eshan): simulates what each tool\ncould reveal, no trained model", ORANGE),
    }
    for (cx, cy), (fill, title, body, col) in cells.items():
        box(ax, 1.9 + cx * 4.05, 0.35 + cy * 2.85, 3.85, 2.6, fill, title, body, title_color=col, size=13)
    ax.text(3.83, 6.12, "Sees the scene only", ha="center", va="top", fontsize=15, color=GREY, fontweight="bold")
    ax.text(7.88, 6.12, "Sees the scene + the planner's candidates", ha="center", va="top", fontsize=15, color=GREY, fontweight="bold")
    ax.text(1.55, 4.6, "Learned\nfrom outcomes", ha="right", va="center", fontsize=15, color=GREY, fontweight="bold")
    ax.text(1.55, 1.65, "Reasoned\n(no training)", ha="right", va="center", fontsize=15, color=GREY, fontweight="bold")
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def voi_flow(path):
    """The five VoI steps for one decision, in Max's pipeline style."""
    steps = [("What the car sees", "visible actors,\noccluders, the light\n(nothing privileged)", FILL_BLUE),
             ("Imagine worlds", "8 noise redraws,\nsome with one hidden\nevent: a pedestrian or\ncar behind an occluder,\nan unread light", FILL_BLUE),
             ("Simulate each tool", "what ROI, depth and\ncollision would report\nif that world were true", FILL_PEACH),
             ("Rerun the ranker", "on the belief after\neach simulated\nanswer", FILL_GREEN),
             ("Call or abstain", "call the tool with the\nlargest expected gain,\nonly if it is above 0", FILL_GREEN)]
    fig, ax = plt.subplots(figsize=(13.33, 3.6), dpi=200)
    ax.set_xlim(0, 13.33), ax.set_ylim(0, 3.6), ax.axis("off")
    w, gap = 2.3, 0.35
    for i, (t, b, f) in enumerate(steps):
        x = 0.2 + i * (w + gap)
        box(ax, x, 0.55, w, 2.75, f, t, b, size=10.5)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + w + gap - 0.04, 1.92), xytext=(x + w + 0.04, 1.92),
                        arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.6))
    ax.text(6.66, 0.2, "VoI(tool) = expected gain in the ranker's own utility from calling it   ·   no trained weights   ·   "
            "priors = event rates counted on training data", ha="center", va="center", fontsize=11.5, color=GREY)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def vlm_panel(path):
    """The pedestrian frame next to the 3B model's replies on that same frame (from out/vlm_probe/report.json)."""
    probe = json.load(open(os.path.join(ROOT, "out/vlm_probe/report.json")))["variants"]["occluded_pedestrian/100_2.0"]
    first = lambda s: re.sub(r"\s+", " ", s.strip()).split(". ")[0].strip("`*# ").rstrip(".") + "."
    describe = re.sub(r"^In the image, there", "There", first(probe["describe"]))
    orig = json.loads(probe["orig"])
    rows = [("Asked to list vehicles and pedestrians:", describe, AQUA),
            ("Asked “Is there a pedestrian?”:", first(probe["ped"]), ORANGE),
            ("Asked to choose a tool (JSON answer):", f"query: {orig['query']}, occlusion: {str(orig['occlusion']).lower()}", ORANGE)]
    fig = plt.figure(figsize=(13.33, 5.0), dpi=200)
    ax_img = fig.add_axes([0.0, 0.04, 0.47, 0.92])
    ax_img.imshow(plt.imread(FRAME))
    ax_img.axis("off")
    ax = fig.add_axes([0.5, 0.0, 0.5, 1.0])
    ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.axis("off")
    for i, (q, a, col) in enumerate(rows):
        y = 0.9 - i * 0.31
        ax.text(0.02, y, q, fontsize=15, fontweight="bold", color=INK, va="top")
        ax.text(0.02, y - 0.08, a, fontsize=15, color=col, va="top", wrap=True)
    ax.text(0.02, 0.02, "Qwen2.5-VL-3B, 4-bit, mlx on a MacBook · same frame, three prompts · replies from out/vlm_probe/report.json", fontsize=11, color=GREY)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    for dst, src in COPY.items():
        shutil.copyfile(os.path.join(MAXFIG, src), os.path.join(OUT, dst))
    for dst, src in RENDER.items():
        stem = os.path.join(OUT, dst[:-4])
        subprocess.run(["pdftoppm", "-png", "-r", "200", "-singlefile", os.path.join(ROOT, "paper/figures", src), stem], check=True)
    landscape(os.path.join(OUT, "bg_landscape_2x2.png"))
    voi_flow(os.path.join(OUT, "c2_voi_flow.png"))
    vlm_panel(os.path.join(OUT, "c2_vlm_sees_then_ignores.png"))
    print("\n".join(sorted(os.listdir(OUT))))


if __name__ == "__main__":
    main()
