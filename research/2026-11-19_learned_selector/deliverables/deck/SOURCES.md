# Deck sources

Each slide lists where its numbers come from. Paths are relative to `research/2026-11-19_learned_selector/` unless they start with `out/`, `docs/` or `deliverables/`.
Numbers on the second-final test, headline and failure-analysis slides and the second-final backups are read from `out/v4_eval/final_geom.json` by `slides.py` when the deck is built. Other numbers are copied from the cited reports.

Q1 (signed plus VLM on the second final test) passes at all three levels. Source: `out/v4_eval/final_vlm.json`, `hypotheses.final.Q1.cells.<level>` (mean_diff, ci95); signed_vlm mean accuracy 0.5163 / 0.4589 / 0.3851 is in `results.final/<level>.signed_vlm.mean_acc`.

## Slide 1: Title

Title text: docs/refined_proposal.md (team, tracks).

## Slide 2: The question: can a planner call only the one perception tool that matters?

Question and motivation text: docs/refined_proposal.md, sections 0 and 1 (Research question; Domain problem). Setup framing (own budgeted-query task over simulated tools, not an industry pipeline): professor feedback item 2, docs/progress_feedback.md.

## Slide 3: Setup: three noisy tools, up to six candidate maneuvers, a call budget

Families, K, tools, noise (K up to 6 maneuvers over a 5 s horizon: cassvla/planning/features.py CANDIDATE_NAMES, docs/oracle.md): docs/refined_proposal.md (three tools; budget a=one query or none), docs/baseline_results.md (tool noise low/mid/high), REPORT.md section 3 (budget definition, always-on 3 calls). Where each part runs: professor feedback item 3, docs/progress_feedback.md; Qwen3.5-9B features on an A100 (docs/phase5_vlm.md); Qwen2.5-VL-3B study (docs/vlm_failure_analysis.md). Full version: backup "setup in detail".

## Slide 4: Method: the signed selector picks a tool from how the candidates differ

Model description: research/2026-11-19_learned_selector/run2/PREREG2.md (Methods: signed, frozen; 32 hidden units, MSE on unclipped expected gain, linear output, call only if largest predicted gain above 0), REPORT.md section 3 (Learner variants). Expected-gain labels: docs/baseline_results.md (8 extra noise draws per tool). Figure: deliverables/figures/f0_pipeline.png (no data; INDEX.md). Full version: backup "method in detail"; baselines: backup "baselines".

## Slide 5: At 0.6 calls per decision, signed is within the accuracy margin of always-on

out/v4_eval/final_geom.json hypotheses.final.P4.cells.<level> (acc_diff, acc_diff_ci95, unsafe_diff, unsafe_diff_ci95); results.final/<level>.signed.at_budget_0.6 {acc, unsafe} and results.final/<level>.always_on {mean_acc, mean_unsafe}. Figure: deliverables/figures/f1_pareto_mid.png (see figures/INDEX.md; source out/v4_eval/final_geom.json results.final/mid.<method>.curve and always_on.mean_acc). 0.6 budget: run2/PREREG2.md (P4, chosen post hoc from first final, fresh seeds here). Per-level cards: backup "at 0.6 calls, signed against always-on".

## Slide 6: Open loop: signed beats the baselines, and all four pre-registered hypotheses pass

out/v4_eval/final_geom.json hypotheses.final.P1/P2/P3 cells (mean_diff, ci95), P4 status; Q1: out/v4_eval/final_vlm.json hypotheses.final.Q1.cells.<level> (mean_diff, ci95). Figure: deliverables/figures/f4_hypotheses.png (sources in figures/INDEX.md). Table with all cells: backup "second final test, hypothesis table".

## Slide 7: Closed loop: tools cut collisions sharply, but signed collides more than always-on

out/v6_closed/final/closed_loop_analysis.json levels.<level>.signed_minus_none_collision / signed_minus_always_on_collision (mean, lo, hi), signed_calls_per_decision, d1_by_family.lead_brake_cutin; hypotheses.L1..L5 (script labels; PREREG4 S1, H1, S2, S3, S4). Rates: out/v6_closed/final/summary.json by_policy_level.collision, by_family.collision. Figure: deliverables/figures/f8_closed_loop.png (figures/INDEX.md; CIs of the rates are a seed bootstrap over the episode rows, same method as closed_loop_analysis.py). Pre-registration: research/2026-11-27_wrapup/PREREG4.md; results: research/2026-11-27_wrapup/CLOSED_LOOP.md. All tests: backup "closed loop, all pre-registered tests".

## Slide 8: Limits: part of the VLM gain is family identity, and lead_brake_cutin is the next fix

out/v6_closed/final/closed_loop_analysis.json levels.<level>.d1_by_family (mean, lo, hi; per-family intervals uncorrected). VLM controls: out/v6_wrapup/vlm_controls_signed.json results.final/<level>.{real,shuffle,shuffle_family,family}.diff_vs_signed, ci95; research/2026-11-27_wrapup/VLM_CONTROLS.md (exploratory, seeds 1060-1159, no CI for real minus family). Figure: deliverables/figures/f8b_closed_family.png (figures/INDEX.md). REPORT.md section 4 (Limits), section 5 (Next steps); run2/PREREG2.md (0.6 budget chosen post hoc; multiple comparisons). Full list: backup "limits in full".

## Backup B1: Backup: baselines, what the selector has to beat

Policies: PREREG.md (Methods), PREREG2.md (Methods). KnowNo 99.76% to 100%: REPORT.md section 2 (Mean accuracy table note, knowno.<alpha>.call_rate). Simple triggers vs random: REPORT.md section 2 (same note).

## Backup B2: Backup: second final test, hypothesis table

out/v4_eval/final_geom.json hypotheses.final.P1/P2/P3 cells (mean_diff, ci95); P4 status. Q1 row: out/v4_eval/final_vlm.json hypotheses.final.Q1.cells.<level> (mean_diff, ci95), status pass; n_train 34,718, n_test 4,922.

## Backup B3: Backup: at 0.6 calls, signed against always-on

out/v4_eval/final_geom.json hypotheses.final.P4.cells.<level> (acc_diff, acc_diff_ci95, unsafe_diff, unsafe_diff_ci95); absolute values: results.final/<level>.signed.at_budget_0.6 {acc, unsafe} and results.final/<level>.always_on {mean_acc, mean_unsafe}. 0.6 budget: run2/PREREG2.md (P4, chosen post hoc from first final, fresh seeds here).

## Backup B4: Backup: closed loop, all pre-registered tests

out/v6_closed/final/closed_loop_analysis.json levels.<level>.signed_minus_none_collision / signed_minus_always_on_collision (mean, lo, hi), signed_calls_per_decision, d1_by_family.lead_brake_cutin.mean, signed_minus_always_on_odometer_m.lo, hypotheses.L1..L5 (script labels; PREREG4 S1, H1, S2, S3, S4). Collision rates: out/v6_closed/final/summary.json by_policy_level.collision. 95% paired bootstrap over seeds, 10,000 resamples. Pre-registration: research/2026-11-27_wrapup/PREREG4.md; results: research/2026-11-27_wrapup/CLOSED_LOOP.md.

## Backup B5: Backup: limits in full

REPORT.md section 4 (Limits); run2/PREREG2.md (P4 note on 0.6 budget; multiple comparisons paragraph); run2/experiments/EXPERIMENTS2.md (header: about a dozen variants, multiple-comparisons caveat). Nine variants in run 1: REPORT.md section 3 (Learner variants).

## Backup B6: Backup: setup in detail

Families, K, tools, noise (K up to 6 maneuvers over a 5 s horizon: cassvla/planning/features.py CANDIDATE_NAMES, docs/oracle.md): docs/refined_proposal.md (three tools; budget a=one query or none), docs/baseline_results.md (tool noise low/mid/high), REPORT.md section 3 (budget definition, always-on 3 calls), run2/PREREG2.md (metric). Family names: out/v4_eval/final_geom.json results.final/<level>.signed.by_family keys. Where each part runs (strip): professor feedback item 3, docs/progress_feedback.md; Qwen3.5-9B features on an A100 (docs/phase5_vlm.md) and the Qwen2.5-VL-3B study (docs/vlm_failure_analysis.md).

## Backup B7: Backup: method in detail

Model description: research/2026-11-19_learned_selector/run2/PREREG2.md (Methods: signed, frozen; 32 hidden units, MSE on unclipped expected gain, linear output, call only if largest predicted gain above 0), REPORT.md section 3 (Learner variants). Expected-gain labels: docs/baseline_results.md (8 extra noise draws per tool).

## Backup B8: Backup: how we tested

First final: REPORT.md section 2 (seeds 760-859, 4,903 decisions, 34,718 training rows). Second final: out/v4_eval/final_geom.json (n_train, n_test, seeds); run2/PREREG2.md (seeds 1060-1159, written before evaluation, no correction). Pre-registration meaning: PREREG.md and PREREG2.md headers.

## Backup B9: Backup: first final test, selector beats both rivals

REPORT.md section 2, Verdicts table (source keys: results.final/<level>.comparisons in out/v3_eval/triggers_final.json; S4 from diff_vs_frozen in out/v3_eval/final/s4_signed.json). Values rounded to 3 decimals from the 4-decimal table.

## Backup B10: Backup: accuracy against calls at mid noise

Figure: deliverables/figures/f1_pareto_mid.png (see figures/INDEX.md; source out/v4_eval/final_geom.json results.final/mid.<method>.curve and always_on.mean_acc). First-reach budgets 0.60/0.50/0.35: computed from out/v4_eval/final_geom.json results.final/<level>.signed.curve (21 points, step 0.05) against always_on.mean_acc, first index at or above (post hoc, descriptive). Frozen peak/drop: results.final/<level>.frozen.drop_after_0.65.

## Backup B11: Backup: unsafe rate against calls

Figures: deliverables/figures/f2_unsafe_mid.png and f2_unsafe_high.png (see figures/INDEX.md; source out/v4_eval/final_geom.json results.final/<level>.<method>.unsafe_curve and always_on.mean_unsafe; first-match budgets 0.55/0.50/0.45 (low/mid/high) computed from signed.unsafe_curve, 0.05 grid, first index at or below always_on.mean_unsafe; post hoc, descriptive).

## Backup B12: Backup: what drives it

REPORT.md section 3 (Which features carry the lead: candidate_only vs scene_only 0.011-0.026; permutation drops 0.056/0.046, 0.045/0.036, 0.027/0.020 from analysis2/FAILURES.md section 3, 0.019/0.014 divergence). P2 values: out/v4_eval/final_geom.json hypotheses.final.P2. Family gains: REPORT.md section 2 (S3, lane_blockage +0.052 to +0.058, occluded_pedestrian +0.040 to +0.048; first final).

## Backup B13: Backup: where it goes wrong

Harm and drop: out/v4_eval/final_geom.json results.final/<level>.{signed,frozen,uncertainty_margin}.harm["0.1"] and .drop_after_0.65. Late calls, wrong decision vs wrong tool, depth collapse: REPORT.md section 3 (Failure modes), analysis2/FAILURES.md.

## Backup B14: Backup: VLM features, a small gain

Frozen-MLP gain: REPORT.md section 3 (VLM features), docs/phase5_vlm.md Controls (shuffle at or below geometry in 5 of 6 cells; family recovers 20% to 77%, 49% overall). Signed + VLM +0.008 to +0.015: run2/experiments/EXPERIMENTS2.md section B table (cells +0.0084 to +0.0149). Q1 box: out/v4_eval/final_vlm.json hypotheses.final.Q1.cells.<level> (mean_diff, ci95), status pass.

## Backup B15: Backup: next steps

REPORT.md section 5 (next steps 1, 2, 3, 4, 6, 7). Offsets and thresholds null: run2/experiments/EXPERIMENTS2.md sections A and D. Real tools / second simulator: our addition from the limits (no file source).

## Backup B16: Backup: summary

Backup "first final test, selector beats both rivals" (H1 range +0.071 to +0.093) and main slide "Open loop: signed beats the baselines" (P3 +0.091 to +0.103), see their sources; P4 unsafe differences: out/v4_eval/final_geom.json hypotheses.final.P4.cells.<level>.unsafe_diff.

## Backup B17: Backup: first final test, mean accuracy by policy

REPORT.md section 2, "Mean accuracy over budgets" table (results.final/<level>.<policy>.mean_acc in out/v3_eval/triggers_final.json; signed_mse_abstain from s4_signed.json).

## Backup B18: Backup: second final test, all methods

out/v4_eval/final_geom.json results.final/<level>.<method>.mean_acc and mean_unsafe; always_on.mean_acc and mean_unsafe.

## Backup B19: Backup: second final test, harm rate and benefit captured

out/v4_eval/final_geom.json results.final/<level>.<method>.harm and .benefit (keys "0.1", "0.2", "0.3", "0.5").

## Backup B20: Backup: second final test, accuracy by scenario family

out/v4_eval/final_geom.json results.final/<level>.{signed,signed_scene}.by_family.<family>.

## Backup B21: Backup: first final test, post hoc unsafe rate against always-on

run2/analysis4/H3_POSTHOC.md sections 1 and 2 (values rounded to 3 decimals; data in run2/analysis4/h3_posthoc.json).

## Backup B22: Backup: signed plus VLM features, val and test (exploratory)

run2/experiments/EXPERIMENTS2.md results table, rows B and C (CIs in the same table).

## Backup B23: Backup: accuracy against calls at low and high noise

Figures: figures/f1_pareto_low.png, f1_pareto_high.png (source out/v4_eval/final_geom.json results.final/<level>.<method>.curve).

## Backup B24: Backup: the 0.6-call test against its pass margins

Figure: figures/f3_p4.png (source out/v4_eval/final_geom.json hypotheses.final.P4.cells).

## Backup B25: Backup: every pre-registered difference, both final tests

Figure: figures/f4_hypotheses.png (sources in figures/INDEX.md: triggers_final.json comparisons, s4_signed.json diff_vs_frozen, out/v4_eval/final_geom.json hypotheses).

## Backup B26: Backup: harm rate by budget at mid noise

Figure: figures/f5_harm.png (source out/v4_eval/final_geom.json results.final/mid.<method>.harm).

## Backup B27: Backup: wrong decision against wrong tool

Figure: figures/f6_gap_split.png (source analysis2/results.json cells.<split>/<level>.q2.plandiscrim; table T4 of analysis2/FAILURES.md).

## Backup B28: Backup: VLM controls

Figure: figures/f7_vlm_controls.png (source out/v2_eval/vlm_extra_train.json and vlm_control_*.json; table in docs/phase5_vlm.md Controls).
