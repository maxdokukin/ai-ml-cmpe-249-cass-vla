# Contributions

The project has two contributions. Each section below says who built what.

## Max Dokukin

Contribution 1 is the learned tool selector, with its test setup and its closed-loop check.

- **Simulation and labels.** The six MetaDrive scenario families, the candidate maneuvers, the three simulated tools, the oracle that labels every decision, and the sweeps and datasets built from them (`cassvla/`, `scripts/run_sweep.py`, `scripts/build_dataset.py`).
- **The selector.** The frozen-MLP version (`plandiscrim`), the signed-gain version with an abstain rule (`signed`), and the scene-only, margin and simple-trigger baselines (`scripts/eval_triggers.py`, `research/2026-11-19_learned_selector/`).
- **Pre-registered tests.** Three final tests on fresh seeds (760-859, 1060-1159 and, for the closed-loop run, 1260-1459), with the rules written before the results existed ([PREREG.md](research/2026-11-19_learned_selector/PREREG.md), [PREREG2.md](research/2026-11-19_learned_selector/run2/PREREG2.md), [PREREG4.md](research/2026-11-27_wrapup/PREREG4.md)). The hypothesis table is in `research/2026-11-27_wrapup/HYPOTHESES_MAX.md`.
- **VLM image features.** The cached Qwen3.5-9B features and the Q1 test, plus the shuffle and family controls on the signed selector (`research/2026-11-27_wrapup/VLM_CONTROLS.md`).
- **Wrap-up analyses.** Same-budget unsafe rates with paired bootstrap intervals (`MATCHED_UNSAFE.md`), and the limitations paragraph on the second data build (`LIMITATIONS_BUILD2.md`).
- **Closed-loop harness.** `scripts/closed_loop.py`, with a frozen selector, a calibrated call threshold and a smoke test (`HARNESS.md`). The primary test H1 passed: the signed selector collides less than no tools by 0.24, 0.20 and 0.18 at low, mid and high noise. Against always-on it collides more by 0.07, 0.08 and 0.05 while using about 0.2 of the tool calls, and most of that cost is in `lead_brake_cutin`. The pre-registered non-inferiority test S1 therefore fails ([CLOSED_LOOP.md](research/2026-11-27_wrapup/CLOSED_LOOP.md)).
- **Deliverables.** Max's report and deck (`research/2026-11-19_learned_selector/deliverables/`), the figures, and Max's sections of the IEEE paper in `paper/`.

## Eshan Chawla

Contribution 2 is the counterfactual value-of-information (VoI) selector, with its pre-registered test, and the on-device VLM study.

- **Proposal and survey.** The original proposal, the literature survey and the novelty and feasibility audit (`docs/proposal.md`, `docs/literature_survey.md`, `docs/novelty_feasibility_audit.md`).
- **VLM pipeline.** The front-camera frame renderer (`cassvla/perception/frames.py`, `scripts/render_frames.py`, `scripts/hpc/`), the offline VLM cache with mlx-vlm (`cassvla/perception/vlm.py`, `scripts/cache_vlm.py`), VLM selectors and call cost in the evaluation, the PlanDiscrim ablation runner (`scripts/ablations.py`) and the vector figure pipeline (`scripts/make_figures.py`).
- **Data rebuild.** The sweeps, datasets and expected-gain labels regenerated on an Apple Silicon Mac from the same code, with split sizes checked against Max's records and the 0.010-0.016 reproduction gap written down ([DATA.md](research/2026-11-20_voi_selector/DATA.md)).
- **The VoI selector.** World hypotheses built from the base observation only, tool answers simulated in each world, and the value of each tool measured in the ranker's own utility, with no learned model (`cassvla/planning/hypotheses.py`, `cassvla/planning/voi.py`, `scripts/voi_priors.py`, `scripts/voi_scores.py`, `scripts/eval_voi.py`).
- **Pre-registered test.** Settings frozen on validation (`FROZEN.json`), then one run on fresh seeds 1160-1259 ([PREREG3.md](research/2026-11-20_voi_selector/PREREG3.md), [FINAL.md](research/2026-11-20_voi_selector/FINAL.md)). V1-V3 failed: VoI was 0.076 to 0.098 below the learned selector and level with the ranker margin. V4 (VoI with a VLM prior) was not run in the test, and a later exploratory run found no gain ([V4_STATUS.md](research/2026-11-20_voi_selector/V4_STATUS.md)).
- **Ablations and diagnosis.** Validation ablations of the priors, world classes, number of draws and the first design ([VAL_ABLATIONS.md](research/2026-11-20_voi_selector/VAL_ABLATIONS.md)), and why VoI falls short: the ranker it reasons with agrees with the oracle on 24.1% of decisions (`scripts/voi_diagnosis.py`, [docs/voi_selector.md](docs/voi_selector.md)).
- **On-device VLM study.** Qwen2.5-VL-3B (4-bit, MLX) on the Mac: the prompted-selector probe and its four failure causes, the float16 vision-tower overflow fix, and yes/no detectors scored by AUROC (`scripts/vlm_probe.py`, `scripts/eval_vlm_yesno.py`, [docs/vlm_failure_analysis.md](docs/vlm_failure_analysis.md)).
- **Deliverables.** The progress report (`docs/progress_feedback.md`), the joint deck and report builds (`docs/final/`), the talk slides and speaker notes (`doc/slides/`), and Eshan's sections of the IEEE paper, with their tables and figures generated from the result files (`paper/gen_voi.py`).
