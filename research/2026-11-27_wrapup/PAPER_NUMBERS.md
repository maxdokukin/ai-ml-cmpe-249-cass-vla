# Numbers in the paper (for the auditor)

Written by `paper/gen_tables.py`. Part A: numbers generated from JSON (macros `\num...` in `paper/tables/numbers.tex`, and the tables). Part B: numbers typed in the LaTeX prose, each with the source that holds it (`report.md` = `research/2026-11-19_learned_selector/deliverables/report/report.md`). Rebuild: `.venv/bin/python paper/gen_tables.py`.

## A. Generated from JSON

| macro | value | used in | source file: key |
|---|---|---|---|
| `\numPfourAccLow` | +0.006 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.low.acc_diff` |
| `\numPfourUnsafeLow` | $-$0.013 | abstract.tex, intro.tex, experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.low.unsafe_diff` |
| `\numPfourUnsafeAbsLow` | 0.013 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.low.unsafe_diff (absolute value)` |
| `\numPfourAccCILow` | [$-$0.002, +0.016] | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.low.acc_diff_ci95` |
| `\numQoneDiffLow` | +0.016 | experiments.tex | `out/v4_eval/final_vlm.json: hypotheses.final.Q1.cells.low.mean_diff` |
| `\numPtwoLow` | +0.017 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P2.cells.low.mean_diff` |
| `\numPthreeLow` | +0.103 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P3.cells.low.mean_diff` |
| `\numPfourAccMid` | +0.031 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.mid.acc_diff` |
| `\numPfourUnsafeMid` | $-$0.025 | intro.tex, experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.mid.unsafe_diff` |
| `\numPfourUnsafeAbsMid` | 0.025 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.mid.unsafe_diff (absolute value)` |
| `\numPfourAccCIMid` | [+0.021, +0.041] | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.mid.acc_diff_ci95` |
| `\numQoneDiffMid` | +0.012 | experiments.tex | `out/v4_eval/final_vlm.json: hypotheses.final.Q1.cells.mid.mean_diff` |
| `\numPtwoMid` | +0.023 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P2.cells.mid.mean_diff` |
| `\numPthreeMid` | +0.096 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P3.cells.mid.mean_diff` |
| `\numPfourAccHigh` | +0.066 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.high.acc_diff` |
| `\numPfourUnsafeHigh` | $-$0.034 | abstract.tex, intro.tex, experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.high.unsafe_diff` |
| `\numPfourUnsafeAbsHigh` | 0.034 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.high.unsafe_diff (absolute value)` |
| `\numPfourAccCIHigh` | [+0.055, +0.077] | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P4.cells.high.acc_diff_ci95` |
| `\numQoneDiffHigh` | +0.010 | experiments.tex | `out/v4_eval/final_vlm.json: hypotheses.final.Q1.cells.high.mean_diff` |
| `\numPtwoHigh` | +0.026 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P2.cells.high.mean_diff` |
| `\numPthreeHigh` | +0.091 | (unused) | `out/v4_eval/final_geom.json: hypotheses.final.P3.cells.high.mean_diff` |
| `\numPoneMid` | +0.009 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P1.cells.mid.mean_diff` |
| `\numPoneHigh` | +0.019 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P1.cells.high.mean_diff` |
| `\numPtwoRange` | +0.017 to +0.026 | experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P2.cells.*.mean_diff (min, max)` |
| `\numPthreeRange` | +0.091 to +0.103 | abstract.tex, experiments.tex | `out/v4_eval/final_geom.json: hypotheses.final.P3.cells.*.mean_diff (min, max)` |
| `\numQoneRange` | +0.010 to +0.016 | (unused) | `out/v4_eval/final_vlm.json: hypotheses.final.Q1.cells.*.mean_diff (min, max)` |
| `\numNfinalTwo` | 4{,}922 | experiments.tex | `out/v4_eval/final_geom.json: n_test.final` |
| `\numNtrainRows` | 34{,}718 | experiments.tex | `out/v4_eval/final_geom.json: n_train` |
| `\numAlwaysOnCalls` | 3 | intro.tex, method.tex, experiments.tex | `out/v4_eval/final_geom.json: results.final/mid.always_on.calls_per_decision` |
| `\numDropFrozenLow` | 0.027 | experiments.tex | `out/v4_eval/final_geom.json: results.final/low.frozen.drop_after_peak` |
| `\numDropSignedLow` | 0.001 | (unused) | `out/v4_eval/final_geom.json: results.final/low.signed.drop_after_peak` |
| `\numDropFrozenMid` | 0.043 | experiments.tex | `out/v4_eval/final_geom.json: results.final/mid.frozen.drop_after_peak` |
| `\numDropSignedMid` | 0.001 | (unused) | `out/v4_eval/final_geom.json: results.final/mid.signed.drop_after_peak` |
| `\numDropFrozenHigh` | 0.058 | experiments.tex | `out/v4_eval/final_geom.json: results.final/high.frozen.drop_after_peak` |
| `\numDropSignedHigh` | 0.000 | (unused) | `out/v4_eval/final_geom.json: results.final/high.signed.drop_after_peak` |
| `\numDropSignedMax` | 0.001 | experiments.tex | `out/v4_eval/final_geom.json: max over levels of signed.drop_after_peak` |
| `\numFrozenShareDepth` | 0.66 | discussion.tex | `out/v4_eval/final_geom.json: results.final/mid.frozen.tool_share[1] (order roi, depth, collision)` |
| `\numSignedShareDepth` | 0.66 | discussion.tex | `out/v4_eval/final_geom.json: results.final/mid.signed.tool_share[1] (order roi, depth, collision)` |
| `\numHthreeBudgetLow` | 0.60 | (unused) | `out/v3_eval/triggers_final.json: results.final/low.h3_always_on.plandiscrim.budget` |
| `\numHthreeBudgetMid` | 0.50 | (unused) | `out/v3_eval/triggers_final.json: results.final/mid.h3_always_on.plandiscrim.budget` |
| `\numHthreeBudgetHigh` | 0.35 | experiments.tex | `out/v3_eval/triggers_final.json: results.final/high.h3_always_on.plandiscrim.budget` |
| `\numHthreeHighUnsafeGap` | +0.043 | experiments.tex | `out/v3_eval/triggers_final.json: results.final/high.h3_always_on.plandiscrim.unsafe minus .always_on_unsafe` |
| `\numHoneRange` | +0.071 to +0.093 | experiments.tex | `out/v3_eval/triggers_final.json: results.final/*.comparisons.plandiscrim_vs_uncertainty_margin.mean_diff` |
| `\numSfourMid` | +0.010 | experiments.tex | `out/v3_eval/final/s4_signed.json: results.signed_mse_abstain.final/mid/plandiscrim.diff_vs_frozen.mean` |
| `\numSfourHigh` | +0.018 | experiments.tex | `out/v3_eval/final/s4_signed.json: results.signed_mse_abstain.final/high/plandiscrim.diff_vs_frozen.mean` |
| `\numNfinalOne` | 4{,}903 | experiments.tex | `report.md section 6.1 (4,903 decisions); not stored in out/v3_eval/triggers_final.json` |
| `\numMbMarginRange` | $-$0.057 to $-$0.134 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: levels.*.same_budget.signed-uncertainty_margin.*.unsafe_diff (smallest to largest gap over 12 cells)` |
| `\numMbMarginN` | 12 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: count of 12 cells with CI upper bound below 0` |
| `\numMbSceneLeN` | 11 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: count of 12 signed-signed_scene cells with unsafe_diff <= 0` |
| `\numMbSceneGapSix` | $-$0.028 to $-$0.031 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: signed-signed_scene.0.6.unsafe_diff over levels (smallest to largest gap)` |
| `\numMbSceneHighTenth` | +0.012 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: levels.high.same_budget.signed-signed_scene.0.1.unsafe_diff` |
| `\numMbFrozenHighTenth` | +0.009 | experiments.tex | `out/v6_wrapup/matched_unsafe.json: levels.high.same_budget.signed-frozen.0.1.unsafe_diff` |
| `\numCtlFamilyLow` | +0.009 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/low.family.diff_vs_signed` |
| `\numCtlShuffleFamLow` | +0.007 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/low.shuffle_family.diff_vs_signed` |
| `\numCtlFamilyMid` | +0.005 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/mid.family.diff_vs_signed` |
| `\numCtlShuffleFamMid` | +0.004 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/mid.shuffle_family.diff_vs_signed` |
| `\numCtlFamilyHigh` | +0.006 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/high.family.diff_vs_signed` |
| `\numCtlShuffleFamHigh` | +0.004 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: results.final/high.shuffle_family.diff_vs_signed` |
| `\numCtlShuffleMax` | 0.003 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: max over levels of |shuffle.diff_vs_signed| (all CIs include 0)` |
| `\numCtlFamilyRange` | +0.005 to +0.009 | (unused) | `out/v6_wrapup/vlm_controls_signed.json: family.diff_vs_signed over levels` |
| `\numCtlShareRange` | 0.46 to 0.58 | experiments.tex | `out/v6_wrapup/vlm_controls_signed.json: family.diff_vs_signed / real.diff_vs_signed over levels` |
| `\numClNoneLow` | 0.330 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level none/low.collision` |
| `\numClAlwaysLow` | 0.021 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level always_on/low.collision` |
| `\numClSignedLow` | 0.093 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level signed/low.collision` |
| `\numClLeadLow` | $+0.395$ | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.low.d1_by_family.lead_brake_cutin.mean` |
| `\numClMergeLow` | $+0.020$ | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.low.d1_by_family.merge_closing_speed.mean` |
| `\numClNoneMid` | 0.330 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level none/mid.collision` |
| `\numClAlwaysMid` | 0.048 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level always_on/mid.collision` |
| `\numClSignedMid` | 0.129 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level signed/mid.collision` |
| `\numClLeadMid` | $+0.385$ | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.mid.d1_by_family.lead_brake_cutin.mean` |
| `\numClMergeMid` | $+0.045$ | (unused) | `out/v6_closed/final/closed_loop_analysis.json: levels.mid.d1_by_family.merge_closing_speed.mean` |
| `\numClNoneHigh` | 0.330 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level none/high.collision` |
| `\numClAlwaysHigh` | 0.102 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level always_on/high.collision` |
| `\numClSignedHigh` | 0.150 | experiments.tex | `out/v6_closed/final/summary.json: by_policy_level signed/high.collision` |
| `\numClLeadHigh` | $+0.155$ | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.high.d1_by_family.lead_brake_cutin.mean` |
| `\numClMergeHigh` | $+0.065$ | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.high.d1_by_family.merge_closing_speed.mean` |
| `\numClCallRatioRange` | 0.20 to 0.21 | abstract.tex, experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.*.signed_calls_per_decision / 3 (always-on makes 3 calls per decision)` |
| `\numClSeeds` | 200 | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: exclusions.n_seeds_analysed` |
| `\numClEpisodes` | 1{,}200 | experiments.tex | `out/v6_closed/final/closed_loop_analysis.json: levels.low.signed_minus_none_collision.n_episodes (per policy and level)` |

Tables: `paper/tables/c1_main.tex` (mean_acc, mean_unsafe per method and level; `final_geom.json` results.final/<lv>.<method>, and `final_vlm.json` for signed_vlm), `c1_p4.tex` (curve[12] and unsafe_curve[12], i.e. budget 0.6, plus hypotheses.final.P4.cells), `hypotheses_max.tex` (verdicts computed from the `hypotheses` blocks of `final_geom.json`, `final_vlm.json`, `out/v3_eval/triggers_final.json` and CIs in `out/v3_eval/final/s4_signed.json`).

## B. Typed in the prose

| number | sentence (short) | section | source file and key |
|---|---|---|---|
| 34% to 54% | escalations that change the loss make it worse (DEEP) | I | report.md section 2 |
| 9.9% | tool calls change right to wrong (ToolGate) | I | report.md section 2 |
| 561 papers | literature scan size | II | report.md section 2 |
| up to six candidates; three tools; three noise levels; five comparisons | task scope | I, III | report.md sections 1, 3 |
| 20% (0.6 of 3 calls) | budget 0.6 is 20% of always-on's calls | I, III, IV-B | report.md section 3 'Accuracy and budget'; arithmetic 0.6/3 |
| six families; 5 s horizon; up to six maneuvers | scenarios and candidates | III-A | report.md section 3 (Scenarios, Candidates) |
| 0.5 m, 1.0 s | oracle safe: clearance and TTC thresholds | III-A | report.md section 3 'Oracle and labels'; docs/oracle.md |
| 15%, 2 m/s, 20 m | base observation noise and light range | III-B | cassvla/planning/tools.py BASE_NOISE; report.md section 3 (20 m) |
| 50 m | collision tool range | III-B | report.md section 3 'Tools and noise' |
| 2%/0.2 m/s/2%; 5%/0.5 m/s/10%; 10%/1.0 m/s/25% | Table noise levels | III-B | report.md section 3; cassvla/planning/tools.py LEVELS |
| 8 noise draws; 21 budgets, step 0.05 | expected-gain label, budget grid | III-B | report.md section 3 |
| 39, 11, 28 features; 32 ReLU units; 300 steps; lr 0.01; L2 1e-3; three init seeds | selector | III-C | report.md section 4 'Features', 'Frozen learned selector' |
| 100 fresh seeds, 1060-1159 | second final | IV-B | report.md abstract and section 6.2 |
| 760-859 | first final seeds | IV-B, Table II | report.md section 6.1 |
| margin -0.01 / +0.01 (P4) | non-inferiority margin | IV-B | report.md section 6.2 (P4); out/v4_eval/final_geom.json hypotheses.final.P4.rule |
| 0.65 peak; 0.483 to 0.445 | frozen model curve peak and fall at test, mid | V-B | report.md section 6.4 'Failure modes' |
| 26% to 46%; 4% to 10%; -0.07 to +0.01 | late calls harmful; share of gain; mean gain | V-B | report.md section 6.4 |
| 55% to 76% | share of gap to ceiling from wrong decisions | V-B | report.md section 6.4 |
| 1,514 of 2,222; 130; 272 | depth collapse counts | V-B | report.md section 6.4 |
| 0.011 to 0.026 | candidate-only vs scene-only | IV-D | report.md section 6.4 'Which features matter' |
| 0.056, 0.046; 0.045, 0.036; 0.019, 0.014 | permutation importance | IV-D | report.md section 6.4 |
| -0.0004 to +0.0029 | flip features on val/test | IV-D | report.md section 6.4 'Counterfactual flip features' |
| nine variants; +0.004 to +0.005 | learner variants, pairwise | IV-D | report.md section 6.4 'Learner variants' |
| 20% to 77%; 49% | family one-hot recovery of VLM gain | IV-D | report.md section 6.4 'VLM features' |
| 32 PCA components; 71 inputs against 39 | Q1 features | IV-B | report.md section 6.2 Q1 |
| 2 points | candidate gain over scene-only | V-D | report.md section 7 |
| 1,000 resamples (in IV-A TODO) | bootstrap | IV-A | report.md section 5 |
| 0.010 to 0.016 | second build retrained selector lower on validation | V-D | docs/voi_selector.md and research/2026-11-20_voi_selector/DATA.md via research/2026-11-27_wrapup/LIMITATIONS_BUILD2.md (not in report.md or out/ JSON; auditor: check the two docs) |
| 0.076 to 0.098 | VoI vs retrained selector gap, final split seeds 1160-1259 | V-D | docs/voi_selector.md final-split paired differences (out/voi_eval not on this machine); via LIMITATIONS_BUILD2.md |
