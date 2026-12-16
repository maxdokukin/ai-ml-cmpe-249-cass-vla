# Figures for the IEEE paper (S8, 2026-11-27)

All files are in `paper/figures/`. Eshan's five PDFs (latency, vlm_yesno_auroc, voi_ablations, voi_pareto_acc, voi_pareto_unsafe) were not touched.

## Max's figures f0-f7 (11 PDFs)

Source: `research/2026-11-19_learned_selector/deliverables/figures/make_figures.py`, run unchanged except that `save()` writes a PDF
to `paper/figures/` instead of PNG+SVG (and `pdf.fonttype=42`, so fonts are embedded TrueType, not Type 3). Data, sizes and styling are the original ones.
The wrapper `research/2026-11-27_wrapup/make_figures_pdf.py` patches the script text in memory; the original file is not edited.

Rebuild:
```
export PATH=$HOME/.local/bin:$PATH OMP_NUM_THREADS=1
cd /home/user/CASS-VLA && .venv/bin/python research/2026-11-27_wrapup/make_figures_pdf.py
```
(reads `out/v2_eval`, `out/v3_eval`, `out/v4_eval` and `deliverables/analysis2/results.json`, as in INDEX.md; PNG/SVG in the deliverables folder are not rewritten.)

| PDF | page size (in) | intended width | raster check (PyMuPDF `get_images()`) |
|---|---|---|---|
| f0_pipeline.pdf | 13.33 x 5.50 | not for the paper: superseded by `architecture.tex` | 0 images, text present |
| f1_pareto_low / _mid / _high.pdf | 13.33 x 7.50 | two-column (7.2 in) | 0 images, text present |
| f2_unsafe_mid / _high.pdf | 13.33 x 7.50 | two-column | 0 images, text present |
| f3_p4.pdf | 13.33 x 7.00 | two-column | 0 images, text present |
| f4_hypotheses.pdf | 13.33 x 11.00 | two-column (becomes 7.2 x 5.9 in) | 0 images, text present |
| f5_harm.pdf | 13.33 x 7.50 | two-column | 0 images, text present |
| f6_gap_split.pdf | 13.33 x 8.50 | two-column | 0 images, text present |
| f7_vlm_controls.pdf | 13.33 x 8.00 | two-column | 0 images, text present |

Width note: every figure was designed at 13.33 in with 14-18 pt text. Scaled to 7.2 in the text is about 8-9 pt (readable). None can go to one column
(3.5 in would shrink the text to about 4 pt); for a one-column slot a figure must be re-laid-out in `make_figures.py` (figure size and font size), which was not done here.
Every PDF has one page, embedded DejaVu Sans, and was rendered to PNG and looked at (f0, f1_mid, f4 viewed at full; the rest are the same code path). All 11 converted cleanly.

## Figure 1, architecture (TikZ)

- `paper/figures/architecture.tex`: bare `tikzpicture` (loads `arrows.meta` itself; the parent needs `\usepackage{tikz}`), no `\documentclass`. Natural size 6.4 x 4.1 in, set in `\footnotesize`; use in a `figure*` at natural size (about 16 cm, text about 8 pt) or `\resizebox{\textwidth}{!}{...}`.
- `paper/figures/architecture_preview.tex`: `standalone` wrapper.
- Content: scene -> base observation -> candidate generator -> selector (learned `signed` or VoI) -> one tool call (or none; simulated ROI / depth / collision, 3 noise levels) -> merged belief -> ranker -> chosen maneuver.
  Boundary "IN THE DECISION LOOP" around base observation, candidate generator, selector, tool, merge, ranker; only the scene (simulator) is outside, as input. Outside: "OFFLINE" Qwen3.5-9B image features (cached once on an A100, dashed input to the +VLM variant, offline evaluation only), "OFFLINE" re-simulation oracle and expected-gain labels (training labels to the selector, scoring of the maneuver), and a "SEPARATE" box "standalone study (not in the loop): on-device Qwen2.5-VL-3B".
- Check: compiled with tectonic, 0 raster images, rendered to PNG and inspected: no overlaps, text legible.
- Build the preview: `export PATH=$HOME/.local/bin:$PATH; cd paper/figures && tectonic -o /some/outdir architecture_preview.tex` (first run downloads packages).
- Judgement call: "+VLM" is drawn as the 9B-feature input to one selector variant, not as a third selector.
