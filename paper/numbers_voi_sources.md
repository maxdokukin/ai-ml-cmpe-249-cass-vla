# Contribution 2 numbers in the paper

Written by `paper/gen_voi.py`. Each macro `\num<name>` in `paper/tables/numbers_voi.tex` and the file and key it comes from.

| macro | value | source |
|---|---|---|
| `\numVNfinal` | 4{,}557 | `out/voi_eval/final.json: n_test.final` |
| `\numVNtrain` | 34{,}718 | `out/voi_eval/final.json: n_train` |
| `\numVoneRange` | $-$0.098 to $-$0.076 | `out/voi_eval/final.json: hypotheses.final.V1.cells.*.mean_diff (min, max)` |
| `\numVoneAbsRange` | 0.076 to 0.098 | `out/voi_eval/final.json: |V1 mean_diff| (min, max)` |
| `\numVoneLow` | $-$0.098 | `out/voi_eval/final.json: hypotheses.final.V1.cells.low.mean_diff` |
| `\numVoneCILow` | [$-$0.107, $-$0.088] | `out/voi_eval/final.json: hypotheses.final.V1.cells.low.ci95` |
| `\numVtwoLow` | $-$0.003 | `out/voi_eval/final.json: hypotheses.final.V2.cells.low.mean_diff` |
| `\numVtwoCILow` | [$-$0.014, +0.009] | `out/voi_eval/final.json: hypotheses.final.V2.cells.low.ci95` |
| `\numVthreeRateLow` | 0.85 | `out/voi_eval/final.json: hypotheses.final.V3.cells.low.call_rate` |
| `\numVthreeAccLow` | $-$0.067 | `out/voi_eval/final.json: hypotheses.final.V3.cells.low.acc_diff` |
| `\numVthreeUnsafeLow` | +0.053 | `out/voi_eval/final.json: hypotheses.final.V3.cells.low.unsafe_diff` |
| `\numVfourLow` | $-$0.006 | `out/voi_eval/final_v4_addendum.json: comparisons.final/low.voi_vlm_minus_voi.mean_diff` |
| `\numVfourCILow` | [$-$0.010, $-$0.002] | `out/voi_eval/final_v4_addendum.json: comparisons.final/low.voi_vlm_minus_voi.ci95` |
| `\numHarmVoiLow` | 7.7\% | `out/voi_eval/final.json: results.final/low.voi.harm['0.3']` |
| `\numHarmSignedLow` | 1.1\% | `out/voi_eval/final.json: results.final/low.signed.harm['0.3']` |
| `\numAurocVoiLow` | 0.59 | `out/voi_eval/diagnosis.json: levels.low.auroc_maxvoi_any_gain` |
| `\numAurocMarginLow` | 0.56 | `out/voi_eval/diagnosis.json: levels.low.auroc_neg_margin_any_gain` |
| `\numVoneMid` | $-$0.090 | `out/voi_eval/final.json: hypotheses.final.V1.cells.mid.mean_diff` |
| `\numVoneCIMid` | [$-$0.099, $-$0.081] | `out/voi_eval/final.json: hypotheses.final.V1.cells.mid.ci95` |
| `\numVtwoMid` | 0.000 | `out/voi_eval/final.json: hypotheses.final.V2.cells.mid.mean_diff` |
| `\numVtwoCIMid` | [$-$0.010, +0.010] | `out/voi_eval/final.json: hypotheses.final.V2.cells.mid.ci95` |
| `\numVthreeRateMid` | 0.81 | `out/voi_eval/final.json: hypotheses.final.V3.cells.mid.call_rate` |
| `\numVthreeAccMid` | $-$0.056 | `out/voi_eval/final.json: hypotheses.final.V3.cells.mid.acc_diff` |
| `\numVthreeUnsafeMid` | +0.047 | `out/voi_eval/final.json: hypotheses.final.V3.cells.mid.unsafe_diff` |
| `\numVfourMid` | $-$0.007 | `out/voi_eval/final_v4_addendum.json: comparisons.final/mid.voi_vlm_minus_voi.mean_diff` |
| `\numVfourCIMid` | [$-$0.011, $-$0.004] | `out/voi_eval/final_v4_addendum.json: comparisons.final/mid.voi_vlm_minus_voi.ci95` |
| `\numHarmVoiMid` | 12.2\% | `out/voi_eval/final.json: results.final/mid.voi.harm['0.3']` |
| `\numHarmSignedMid` | 2.4\% | `out/voi_eval/final.json: results.final/mid.signed.harm['0.3']` |
| `\numAurocVoiMid` | 0.61 | `out/voi_eval/diagnosis.json: levels.mid.auroc_maxvoi_any_gain` |
| `\numAurocMarginMid` | 0.56 | `out/voi_eval/diagnosis.json: levels.mid.auroc_neg_margin_any_gain` |
| `\numVoneHigh` | $-$0.076 | `out/voi_eval/final.json: hypotheses.final.V1.cells.high.mean_diff` |
| `\numVoneCIHigh` | [$-$0.085, $-$0.066] | `out/voi_eval/final.json: hypotheses.final.V1.cells.high.ci95` |
| `\numVtwoHigh` | +0.008 | `out/voi_eval/final.json: hypotheses.final.V2.cells.high.mean_diff` |
| `\numVtwoCIHigh` | [$-$0.003, +0.018] | `out/voi_eval/final.json: hypotheses.final.V2.cells.high.ci95` |
| `\numVthreeRateHigh` | 0.75 | `out/voi_eval/final.json: hypotheses.final.V3.cells.high.call_rate` |
| `\numVthreeAccHigh` | $-$0.027 | `out/voi_eval/final.json: hypotheses.final.V3.cells.high.acc_diff` |
| `\numVthreeUnsafeHigh` | +0.043 | `out/voi_eval/final.json: hypotheses.final.V3.cells.high.unsafe_diff` |
| `\numVfourHigh` | +0.001 | `out/voi_eval/final_v4_addendum.json: comparisons.final/high.voi_vlm_minus_voi.mean_diff` |
| `\numVfourCIHigh` | [$-$0.003, +0.005] | `out/voi_eval/final_v4_addendum.json: comparisons.final/high.voi_vlm_minus_voi.ci95` |
| `\numHarmVoiHigh` | 13.6\% | `out/voi_eval/final.json: results.final/high.voi.harm['0.3']` |
| `\numHarmSignedHigh` | 3.9\% | `out/voi_eval/final.json: results.final/high.signed.harm['0.3']` |
| `\numAurocVoiHigh` | 0.61 | `out/voi_eval/diagnosis.json: levels.high.auroc_maxvoi_any_gain` |
| `\numAurocMarginHigh` | 0.57 | `out/voi_eval/diagnosis.json: levels.high.auroc_neg_margin_any_gain` |
| `\numVoiMidTenth` | 0.259 | `out/voi_eval/final.json: results.final/mid.voi.curve[budget 0.1]` |
| `\numMarginMidTenth` | 0.225 | `out/voi_eval/final.json: results.final/mid.uncertainty_margin.curve[budget 0.1]` |
| `\numVoiMidOne` | 0.415 | `out/voi_eval/final.json: results.final/mid.voi.curve[budget 1.0]` |
| `\numMarginMidOne` | 0.454 | `out/voi_eval/final.json: results.final/mid.uncertainty_margin.curve[budget 1.0]` |
| `\numValVoiMid` | 0.351 | `out/voi_eval/valtest.json: results.val/mid.voi.mean_acc` |
| `\numValSignedMid` | 0.449 | `out/voi_eval/valtest.json: results.val/mid.signed.mean_acc` |
| `\numValMarginMid` | 0.359 | `out/voi_eval/valtest.json: results.val/mid.uncertainty_margin.mean_acc` |
| `\numValAlwaysMid` | 0.483 | `out/voi_eval/valtest.json: results.val/mid.always_on.mean_acc` |
| `\numValUniformMid` | 0.345 | `out/voi_eval/valtest.json: results.val/mid.voi_uniform.mean_acc` |
| `\numValUniformGapRange` | 0.006 to 0.018 | `out/voi_eval/valtest.json: val/*.voi.mean_acc - voi_uniform.mean_acc (min, max)` |
| `\numBaseCorrect` | 24.1\% | `out/voi_eval/diagnosis.json: levels.mid.base_correct_rate (same at every level)` |
| `\numSpearmanRange` | 0.08 to 0.22 | `out/voi_eval/diagnosis.json: levels.*.spearman_per_tool (min, max)` |
| `\numToolOptVoiMid` | 38.1\% | `out/voi_eval/diagnosis.json: levels.mid.tool_optimal_when_gain` |
| `\numToolOptSignedMid` | 50.1\% | `out/voi_eval/valtest.json: results.val/mid.signed.tool_optimal` |
| `\numPriorVeh` | 0.014 | `out/voi_eval/final.json: voi_configs.voi.priors.occl_static` |
| `\numPriorPed` | 0.102 | `out/voi_eval/final.json: voi_configs.voi.priors.occl_ped` |
| `\numPriorLight` | 0.415 | `out/voi_eval/final.json: voi_configs.voi.priors.light` |
| `\numPriorRear` | 0.000 | `out/voi_eval/final.json: voi_configs.voi.priors.rear` |
| `\numShareRed` | 0.14 | `out/voi_eval/final.json: priors.light / (null + occl_static + occl_ped + light) / 2 (red half of the light worlds)` |
| `\numAucRedVal` | 0.999 | `out/vlm_yesno/eval_val.json: questions['red_light vs red_light'].auroc` |
| `\numAucRedFam` | 0.97 | `out/vlm_yesno/eval_val.json: ...red_light.by_family.ambiguous_light` |
| `\numAucPedVal` | 0.89 | `out/vlm_yesno/eval_val.json: questions['pedestrian vs pedestrian'].auroc` |
| `\numAucHidVal` | 0.58 | `out/vlm_yesno/eval_val.json: questions['hidden vs hidden'].auroc` |
| `\numAucHidValCI` | [0.53, 0.62] | `out/vlm_yesno/eval_val.json: ...hidden.ci95` |
| `\numAucHidFinal` | 0.51 | `out/vlm_yesno/eval_final.json: questions['hidden vs hidden'].auroc` |
| `\numAucRedFinal` | 0.999 | `out/vlm_yesno/eval_final.json: questions['red_light vs red_light'].auroc` |
| `\numAucPedFinal` | 0.86 | `out/vlm_yesno/eval_final.json: questions['pedestrian vs pedestrian'].auroc` |
| `\numYesNoN` | 2{,}222 | `out/vlm_yesno/eval_val.json: n` |
| `\numProbeN` | 1{,}018 | `out/vlm_probe/report.json: replies.n` |
| `\numProbeDistinct` | 5 | `out/vlm_probe/report.json: replies.distinct_replies` |
| `\numProbeTemplate` | 4 | `out/vlm_probe/report.json: replies.template_copies` |
| `\numProbeLightAcc` | 92.5\% | `out/vlm_probe/report.json: light.accuracy` |
| `\numProbeNoLight` | 737 | `out/vlm_probe/report.json: light.no_light_families.n (all answered green)` |
| `\numVlmMemHalf` | 3.8 | `out/vlm_dev/profile.json: peak_memory_gb (float16 vision tower)` |
| `\numNanFrames` | 11 | `out/vlm_probe/report_fp16.json: nan_embeddings.n` |
| `\numVlmEmbed` | 0.40 | `out/vlm_dev_fp32/profile.json: embed.mean_s` |
| `\numVlmAsk` | 1.66 | `out/vlm_dev_fp32/profile.json: ask.mean_s` |
| `\numVlmMem` | 5.7 | `out/vlm_dev_fp32/profile.json: peak_memory_gb` |
| `\numLatVoi` | 0.07 | `out/voi_eval/diagnosis.json: latency_s['VoI selector (per decision, per noise level)']` |
| `\numLatMlp` | $1.8\times 10^{-6}$ | `out/voi_eval/diagnosis.json: latency_s['Learned selector (MLP forward pass)']` |
