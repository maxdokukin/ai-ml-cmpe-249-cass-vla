# Max's pre-registered hypotheses, both finals

Generic columns so the table can be merged with Eshan's V1-V4. All CIs are 95% paired seed bootstraps with 1,000 resamples. "Mean over budgets" means decision accuracy averaged over the 21 budgets 0 to 1. Levels are low / mid / high noise.

Final 1 = seeds 760-859 (4,903 decisions, `out/v3_final`, rules in `research/2026-11-19_learned_selector/PREREG.md` with its two amendments). Final 2 = seeds 1060-1159 (4,922 decisions, `out/v4_final`, rules in `research/2026-11-19_learned_selector/run2/PREREG2.md`). Training set for both: 34,718 rows.

| ID | Rule (one line) | Final seeds | Verdict | Key numbers (low / mid / high) | Source file and key |
|---|---|---|---|---|---|
| H1 | `plandiscrim` beats `uncertainty_margin` at all 3 levels, CI above 0 | 760-859 | pass | diff +0.0931 [0.0849, 0.1011] / +0.0795 [0.0713, 0.0882] / +0.0707 [0.0615, 0.0789] | `out/v3_eval/triggers_final.json`: `hypotheses.final.H1`; `results["final/<lv>"].comparisons.plandiscrim_vs_uncertainty_margin` |
| H2 | `plandiscrim` beats `scene_only` at all 3 levels, CI above 0 | 760-859 | pass | +0.0201 [0.0157, 0.0246] / +0.0214 [0.0181, 0.0250] / +0.0212 [0.0173, 0.0250] | same file: `hypotheses.final.H2`; `comparisons.plandiscrim_vs_scene_only` |
| H3 | Descriptive, no pass or fail: smallest budget where `plandiscrim` reaches always-on accuracy, and its unsafe rate there against always-on's | 760-859 | reached at all levels (descriptive) | budget 0.60 / 0.50 / 0.35; acc 0.5937 vs 0.5841, 0.4900 vs 0.4860, 0.3618 vs 0.3586; unsafe 0.3237 vs 0.3286, 0.4103 vs 0.4104, **0.5367 vs 0.4936 (higher by 0.043 at high noise)** | same file: `results["final/<lv>"].h3_always_on.plandiscrim` and `.always_on` |
| S1 | `plandiscrim_flip` beats `plandiscrim` at all 3 levels, CI above 0 (secondary) | 760-859 | fail (CI above 0 at mid only) | +0.0000 [-0.0022, 0.0020] / +0.0029 [0.0013, 0.0045] / +0.0011 [-0.0002, 0.0024] | same file: `hypotheses.final.S1` (false); `comparisons.plandiscrim_flip_vs_plandiscrim` |
| S4 | `signed_mse_abstain` beats `plandiscrim` at mid and high, CI above 0 (low reported only; added by Amendment 2) | 760-859 | pass | vs frozen `plandiscrim`: +0.0038 [0.0006, 0.0072] (not in hypothesis) / +0.0099 [0.0062, 0.0136] / +0.0175 [0.0141, 0.0211] | `out/v3_eval/final/s4_signed.json`: `results.signed_mse_abstain["final/<lv>/plandiscrim"].diff_vs_frozen`. The file stores no verdict; this one is read from the CIs |
| P1 | `signed` beats `frozen` at mid and high, CI above 0 (replicates S4) | 1060-1159 | pass | mid +0.0088 [0.0056, 0.0119]; high +0.0188 [0.0155, 0.0225] | `out/v4_eval/final_geom.json`: `hypotheses.final.P1` |
| P2 | `signed` beats `signed_scene` at all 3 levels, CI above 0 | 1060-1159 | pass | +0.0171 [0.0123, 0.0221] / +0.0230 [0.0186, 0.0271] / +0.0263 [0.0220, 0.0308] | same: `hypotheses.final.P2` |
| P3 | `signed` beats `uncertainty_margin` at all 3 levels, CI above 0 | 1060-1159 | pass | +0.1025 [0.0944, 0.1115] / +0.0964 [0.0884, 0.1051] / +0.0910 [0.0818, 0.1003] | same: `hypotheses.final.P3` |
| P4 | At budget 0.6 (0.6 calls per decision), `signed` minus always-on: accuracy CI lower bound above -0.01 and unsafe CI upper bound below +0.01, all 3 levels. The 0.6 budget was chosen post hoc on final 1 | 1060-1159 | pass | acc diff +0.0064 [-0.0016, 0.0158] / +0.0307 [0.0212, 0.0407] / +0.0656 [0.0547, 0.0770]; unsafe diff -0.0130 [-0.0211, -0.0051] / -0.0251 [-0.0351, -0.0153] / -0.0344 [-0.0466, -0.0234] | same: `hypotheses.final.P4.cells.<lv>` |
| Q1 | `signed_vlm` beats `signed` at all 3 levels, CI above 0 (secondary; 9B image features) | 1060-1159 | pass | +0.0163 [0.0129, 0.0196] / +0.0115 [0.0084, 0.0149] / +0.0099 [0.0073, 0.0125] | `out/v4_eval/final_vlm.json`: `hypotheses.final.Q1` |

Notes
- In `final_geom.json` the key `Q1` reads "not run" and in `final_vlm.json` P1-P4 read "not run"; that is because each file ran a different method set. Read each ID from the file named in the table.
- H3 at high noise: the budget at which `plandiscrim` first matches always-on accuracy is 0.35, and there its unsafe rate is above always-on's. The same-final P4 check at 0.6 does not show this, because 0.6 is a larger budget.
- The CIs for H3 were not computed (descriptive rule).
- Seeds 1060-1159 and 760-859 are seen; any later use is post hoc.
