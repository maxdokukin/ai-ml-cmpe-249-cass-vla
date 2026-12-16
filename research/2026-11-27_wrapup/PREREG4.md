# Pre-registration 4: the closed-loop final run

Frozen 2026-11-28 on the owner's approval, at commit 11de91e (scripts). The ledger entry at the end is applied to `SEEDS.md`. Until then no seed from 1260 up may be run
(`closed_loop.py` refuses them without `--final-run`). The run happens once, with the settings below, and every
outcome is reported as it comes out, including a failure of the primary hypothesis.

The script hashes and the freeze date were filled in at the freeze. After the freeze there are no edits except the deviation log at the end.

## Transparency: what was known when this was written

This document was finalized after the 40-seed dev run (seeds disjoint from the final seeds, below) had been seen,
and the primary hypothesis was reframed because of it. The first draft had the non-inferiority test of `signed`
against `always_on` as the primary hypothesis. The dev run (Slurm job 174610, train-split seeds, frozen tau and
selector) gave these collision rates, 240 episodes per row:

| Policy | low | mid | high |
|---|---|---|---|
| none | 0.304 | 0.304 | 0.304 |
| always_on | 0.025 | 0.071 | 0.104 |
| signed (0.6 calls) | 0.125 | 0.129 | 0.167 |

`signed` collided more than `always_on` at every level (paired mean differences +0.100, +0.058 and +0.063), mostly
in `lead_brake_cutin` (collision 0.57, 0.55, 0.65 against 0.15, 0.33, 0.47 for `always_on`, 40 seeds per cell).
The projected 200-seed half-widths are 0.017 to 0.022, so a +0.02 non-inferiority margin cannot be met unless the
true difference is near zero. The owner therefore decided to reframe and keep the report honest: the primary
hypothesis is that `signed` collides less than no tools (H1), the collision cost relative to `always_on` is the
primary estimand without a pass or fail (E1), and the +0.02 non-inferiority test is kept as secondary test S1,
with its expected failure stated in advance. The reframing was decided on dev data only. No final seed (1260-1459)
has been generated or run, and no final output exists.

## Question

The open-loop finals measured whether the selector picks the right tool on recorded decisions. They did not
measure whether a driver that uses the selector drives safely. This run asks that: when the ranker's plan is
driven in closed loop and replanned every second, does the `signed` selector, calling about 0.6 tools per decision
instead of 3, collide less often than a driver with no tools, and how much more often than a driver that calls
every tool at every decision does it collide?

This is the closed-loop version of P4 in `PREREG2.md`. It is a check on our own budgeted-query setup over simulated
tools in six scenario families. It says nothing about an industry driving stack.

## Design

One episode is (family, seed, noise level, policy). The ego drives the hazard-blind cruise prefix, then decides
every 1.0 s (policy picks tools, tools answer at the noise level, the ranker ranks, `Tracker` drives the top-1
candidate for 1.0 s). The full harness description, with the end conditions, is in `research/2026-11-27_wrapup/HARNESS.md`
and the code is `scripts/closed_loop.py`. Nothing in the harness changes after the freeze.

- **Policies** (`POLICIES` in the code):
  - `none`: no tool is called. It does not depend on the noise level, so it is simulated once per seed and
    family and written once per level (`shared_with_levels = true`).
  - `always_on`: calls the three tools `roi`, `depth` and `collision` at every decision, which is 3 calls per
    decision. The merged observation is not a fourth call: merging only combines the three answers.
  - `signed`: the second final's `signed_mse_abstain` (plandiscrim features, all 39; 3 init seeds, predictions
    averaged). It calls the one tool with the highest predicted signed gain, if that gain is above the level's
    tau, otherwise no tool. The `@0.6` in the policy name means only that tau was calibrated to 0.6 calls per
    decision; the policy is called `signed` in the code and the output files.
- **Noise levels:** `low`, `mid`, `high`, the tool noise levels of the sweep and of both open-loop finals.
- **Families:** all six (`ambiguous_light`, `lane_blockage`, `lead_brake_cutin`, `merge_closing_speed`,
  `occluded_cross_traffic`, `occluded_pedestrian`).
- **Seeds:** 1260-1459, 200 seeds, all six families, used once. They have never been generated, run or looked at.
  The harness accepts `--final-run` only for exactly this list.
- **Size:** 6 families x 200 seeds = 1,200 scenarios per (policy, level). 6 x 200 x (1 `none` + 3 `always_on` + 3
  `signed`) = 8,400 simulated episodes and 10,800 output rows (`none` is written three times). A scenario whose
  prefix ends the episode (`prefix_ended`) is the same for every policy and is dropped from every comparison; its
  number is reported.

## Frozen selector

`out/v6_closed/selector/` holds `models.npz`, `thresholds.json` and `MANIFEST.json`. The combined SHA-256
(`models.npz` hash followed by `thresholds.json` hash, as `selector_hash` computes it) is

`0af5fdc5d6847e376b6d486b28bb35071b841b8d620fc323f9a48c06a9cbf7da`

| File | SHA-256 |
|---|---|
| `models.npz` | `e61f37403101fedd928bbb76ff7d64fea154e3a3c74936413a477497ca4386f6` |
| `thresholds.json` | `fe75f2a8865d2e3efa3d500261c58ddf3d5fa3f9d9d145e6213a9f53405fab31` |

Checked on 2026-11-28: the combined hash recomputed from `MANIFEST.json` equals the value above, and the two file
hashes match the files on disk.

- **Training data:** the train splits of `out/v2_dataset`, `out/v2_extra_ds` and `out/v3_extra_ds`, 34,718 rows,
  as in the second final. No row from any seed of 1060 up is in it.
- **Closed-loop tau** (`tau` in `thresholds.json`, checked against the file on 2026-11-28):

| Level | tau (closed loop) | tau (open loop, reference only) | Calls per decision at calibration |
|---|---|---|---|
| low | 0.3701 | 0.24396 | 0.6016 |
| mid | 0.276 | 0.15923 | 0.6054 |
| high | 0.12725 | 0.08928 | 0.6080 |

  The closed-loop tau is the open-loop tau re-calibrated once on 30 train-split calibration seeds (the cut of the
  predicted gains that gives 0.60 of decisions a call, within 0.60 +/- 0.02; all three levels converged at
  iteration 1, `not_converged` is empty). It was set from call decisions only, never from an outcome. It is not
  re-tuned on the final seeds. The call rate on the final seeds is whatever the visited states give; it is
  reported, not adjusted. On the 40 dev seeds it was 0.594, 0.594 and 0.616.
- **Calibration, dev and smoke seeds** are train-split seeds of `out/v2_dataset` (`out/v6_closed/seed_sets.json`):
  30 calibration seeds and 40 dev seeds, no overlap between them, none above 399. They are disjoint from the final
  seeds 1260-1459. The 10 smoke seeds (101 128 161 188 224 255 282 313 343 373) overlap them: seed 188 is a
  calibration seed and seed 313 is a dev seed. The smoke run chose nothing, but the dev run therefore shares one
  seed (313) with the smoke test that hinted at the `lead_brake_cutin` result.
- **Freeze checks (before the run starts):** the owner records here, at the freeze, the SHA-256 of the selector
  (combined value above, already fixed), of `scripts/closed_loop.py` and of `scripts/closed_loop_analysis.py`,
  with the commit that holds them.
  - `scripts/closed_loop.py` SHA-256: `0c1198d7c5ab4dfe14c19c8b94c06a4f66cde5c0226893283adac30c0bb5b548` (commit 11de91e)
  - `scripts/closed_loop_analysis.py` SHA-256: `8295a628d7a3a4a07f85b7092f22b8b0c4ff57be004d1b5415df8a0f7c0b0444` (commit 11de91e)
  - Freeze date: 2026-11-28

  Both script files are expected to change before the freeze (the stricter `--final-run` guard), so no hash
  taken earlier is binding. Environment: MetaDrive 0.4.3 from `scripts/setup.sh`.

## Metrics

All are computed by `scripts/closed_loop.py` (`run_episode` per episode), and the pre-registered statistics by
`scripts/closed_loop_analysis.py`. "Analysed episodes" are all rows whose `end` is not `prefix_ended`.

- **Collision (primary outcome):** the episode flag `collision`. It is true if MetaDrive reports `crash_vehicle`,
  `crash_object` or `crash_human`, or the polygon clearance from the ego to any non-light actor is 0 or less
  (the oracle's definition) at any step from the first decision on. The first collision ends the episode. Collision
  rate = mean of the flag over the analysed episodes of the group.
- **Any safety event:** `any_event` = `collision` or `red_light` or `off_road`. `red_light` is `ego.red_light`
  after any step and does not end the episode. `off_road` is `out_of_road`, `crash_sidewalk` or `crash_building`
  and ends the episode. Rate = mean of the flag.
- **Route progress:** `odometer`, the sum over all steps from the first decision to the episode's end of the ego's
  position change, in metres; its group mean is `odometer_m`. `route_completion` (MetaDrive's value at the end) is
  also logged and is reported next to it. Both are shortened by an early collision, so they are read together with
  the collision rate.
- **Calls per decision:** `calls_per_decision` = total tools called over all logged decisions of the group divided
  by the number of those decisions (pooled over decisions, not the mean of per-episode rates). Decisions happen at
  every 1.0 s from `t_lo` until the episode ends, including after the family's window. The same quantity over
  decisions with `in_window = true` is `calls_per_decision_in_window`. `always_on` is 3 by construction, `none`
  is 0.
- **Call ratio:** `signed` `calls_per_decision` divided by 3 (the calls of `always_on`), per level. It is computed
  from the pooled value above, with no interval.
- **Also reported, no hypothesis:** decisions per episode, mean `min_clearance` (polygon clearance, m, from
  `t_lo` on), `min_ttc`, the end-reason counts, the count of `harness_error` and `harness_suspect` episodes.
- **Paired difference:** `signed - always_on` (or `signed - none`) on the same (family, seed, level) episode.
  `none` is the same simulated episode at every level, so each level is paired with it on the seed, and the three
  levels are not treated as independent samples.

## Hypotheses and estimand

Each is evaluated at low, mid and high noise. A hypothesis passes only if its rule holds at all three levels
(an intersection test).

**Primary hypothesis**

- **H1 (tools matter, collision against no tools):** the upper bound of the 95% CI of the collision-rate
  difference `signed - none` is below 0 at low, mid and high noise.

H1 is the only primary hypothesis. The dev run gives mean differences of -0.179, -0.175 and -0.138 with
half-widths 0.025 to 0.028, so it is expected to pass at all three levels (see the power statement below). It
shows that `signed` is better than no tools. It does not by itself say that `signed` is as safe as `always_on`.

**Primary estimand (no pass or fail)**

- **E1 (collision cost of `signed` relative to `always_on`):** the mean collision-rate difference `signed -
  always_on` with its 95% CI, at each level, reported next to the call ratio (`signed` calls per decision divided
  by `always_on`'s 3). No margin is applied to E1 and no verdict such as "safe" is drawn from it. The dev run
  predicts a positive cost at all levels (+0.06 to +0.10) at about 0.2 of the calls (call ratio 0.198 to 0.205).

**Secondary** (no gate on the verdict; each reported with its CI and its pass or fail)

- **S1 (non-inferiority against `always_on`, collision):** the upper bound of the 95% CI of the collision-rate
  difference `signed - always_on` is below +0.02 at low, mid and high noise. The margin 0.02 is the plan's
  proposed value (`PLAN.md`, Phase 3), twice the 0.01 used for P4 in the open loop. **The dev run predicts that S1
  fails:** the dev means are +0.06 to +0.10 and the half-widths about 0.02, so the upper bounds would sit near
  +0.08 to +0.12. It is reported either way, with the same weight as a pass.
- **S2 (call budget):** the pooled `calls_per_decision` of `signed` is between 0.55 and 0.65 at every level, edges
  inclusive. A point estimate, no CI rule. It checks whether the open-loop call budget carries over; it does not
  tune tau.
- **S3 (any event, non-inferiority):** the upper bound of the 95% CI of the `any_event` difference `signed -
  always_on` is below +0.02 at all three levels. Expected to fail for the same reason as S1.
- **S4 (progress, non-inferiority):** the lower bound of the 95% CI of the `odometer_m` difference `signed -
  always_on` is above -2.5 m at all three levels. **Margin rule:** twice the largest of the three projected
  200-seed half-widths of the `odometer_m` difference `signed - always_on` from the dev run, rounded up to the next
  0.5 m. The projected half-widths are 0.770 m (low), 1.127 m (mid) and 1.240 m (high); twice the largest is 2.480
  m, which rounds up to **2.5 m**. The margin is fixed here. The dev mean differences are -2.37, -1.16 and +0.65 m,
  so S4 is expected to fail at low noise (the dev lower bound, about -3.1 m, is below -2.5 m); it is reported
  either way.

**Descriptive** (no pass or fail)

- **D1 (per-family table):** the collision-rate difference `signed - always_on` per family and level, with the
  CI, as a table of 6 families x 3 levels, together with the `signed`, `always_on` and `none` collision rates of
  each cell. The dev run flags `lead_brake_cutin` as the family where `signed` is worse (dev collision 0.55 to
  0.65 against 0.15 to 0.47 for `always_on`; `merge_closing_speed` at high noise, 0.20 against 0, is the next
  one). Per-family cells have 200 seeds, so only large effects are visible.
- **D2:** `always_on - none` collision difference per level, as a check that the tools help at all.
- **D3:** `red_light` and `off_road` rates and counts per policy and level, and the number and share of
  collisions that happen late. A collision is late if `t_collision > t_hi + 1.0` s, where `t_hi` is the end of the
  family's window.

For reference, the numbering of the first draft and of `scripts/closed_loop_analysis.py` is: script `L1` = S1,
script `L2` = H1, script `L3` = S2, script `L4` = S3, script `L5` = S4. The script's printed verdict line ("L1 and
L2") is not used; the report states H1, E1 and S1 to S4 as defined here.

## Test and confidence intervals

All of this is implemented in `scripts/closed_loop_analysis.py`, which reads only `out/v6_closed/final/*.jsonl`.

- **Interval:** 95% percentile bootstrap over scenario seeds, paired. The resampling unit is the seed: all six
  families of a drawn seed are drawn together, so the difference in each resample is computed on the same
  episodes for both policies. 10,000 resamples. The statistic is the pooled episode mean over the drawn seeds (the
  sum of the paired differences of the drawn seeds divided by their number of episodes), not a mean of per-seed
  means. Each interval uses a fresh `numpy.random.default_rng(20261128)`, so the resampled seed indices are the
  same for every interval of the same size. The CI is the 2.5% and 97.5% points. A bound is read as a one-sided
  97.5% test of the stated margin.
- **Why the seed is the unit:** the earlier finals resampled seeds, and the seed-clustered half-width is the more
  cautious of the two numbers `closed_loop.py summarize` prints. The episode-independent half-width is not used
  for any decision.
- **Expected CI half-widths** (dev run, 40 seeds, projected to 200 seeds as `1.96 * SD / sqrt(200)` with the SD
  of the per-seed mean differences, `closed_loop_analysis.py --project-seeds 200`; carries the sampling error of an
  SD from 40 seeds, about 11%). A paired seed bootstrap of 20,000 resamples of 200 seeds drawn from the 40 dev seed
  means agrees within 0.001. For reference only, not a result:

| Quantity | Level | Dev mean diff | SD per seed mean | Half-width, normal (seed-clustered) | Half-width, seed bootstrap |
|---|---|---|---|---|---|
| collision, signed - always_on | low | +0.100 | 0.124 | 0.0172 | 0.0167 |
| | mid | +0.058 | 0.144 | 0.0200 | 0.0200 |
| | high | +0.063 | 0.159 | 0.0220 | 0.0217 |
| collision, signed - none | low | -0.179 | 0.205 | 0.0284 | 0.0275 |
| | mid | -0.175 | 0.185 | 0.0256 | 0.0254 |
| | high | -0.138 | 0.177 | 0.0245 | 0.0242 |
| any event, signed - always_on | low | +0.108 | 0.144 | 0.0200 | 0.0196 |
| | mid | +0.058 | 0.154 | 0.0213 | 0.0208 |
| | high | +0.058 | 0.167 | 0.0231 | 0.0229 |
| odometer (m), signed - always_on | low | -2.37 | 5.55 | 0.770 | not computed |
| | mid | -1.16 | 8.13 | 1.127 | not computed |
| | high | +0.65 | 8.95 | 1.240 | not computed |

- **Expected power:** with the dev means and SDs as the truth, H1 has power above 0.99 at each level (the mean is
  more than 5 standard errors below 0). S1 and S3 have essentially none: the dev means are +0.06 to +0.11 and the
  margin is +0.02. S1 would pass with probability about 0.5 only if the true difference at that level were about
  0.00, which the dev run does not suggest (its 95% interval for the true mean difference runs from about +0.04 to
  +0.12 over the levels). The dev half-widths do not change the margin: the margin 0.02 is fixed, and the
  analysis does not depend on any further power check. After the freeze the margins, the seeds and the number of
  seeds do not change.
- **Multiplicity:** one primary hypothesis, H1, which is an intersection over three levels. An intersection test
  needs every level to pass at its own level of 2.5% one-sided, so its error rate is no larger than 2.5% and no
  correction is applied; Holm over the three levels would be needed only if H1 were declared on a single level
  passing. E1 is an estimate with no test. S1 to S4 and D1 to D3 are secondary or descriptive and are not
  corrected; the number of intervals computed (`n_intervals_computed` in the analysis output) is stated next to
  them in the results note. A secondary pass does not rescue a failed H1.
- **Analysis code:** `scripts/closed_loop_analysis.py` (SHA-256 recorded at the freeze, see Freeze checks). It was
  run on the dev output (`--project-seeds 200`) and writes the final tables and JSON. The S4 margin is passed to
  it as `--l5-margin 2.5`.

## Exclusions and failed episodes

- A `prefix_ended` (family, seed) is dropped at all levels and for all policies at once, and counted.
- `harness_error` and `harness_suspect` episodes are kept as logged in the primary analysis. They are listed one by
  one. **Sensitivity analysis as implemented:** every (family, seed) that has any `harness_error` or
  `harness_suspect` episode in any policy or at any level is dropped, the whole analysis is recomputed, and the
  pass or fail of every hypothesis (H1, S1 to S4) is compared with the primary one. If one differs, it is reported
  as not robust. The sensitivity run compares pass or fail only; E1 is shown from the primary analysis.
- No episode is dropped or re-run for having a result that looks odd.

## What counts as a deviation

Any of these is recorded in the deviation log below with its date and reason, and the result note says that the
run deviated:

- the selector hash printed by the run (`selector sha256 ...` in the first line of its output, and
  `selector_sha256` in `run_summary_*.json`) is not the frozen hash above, or `tau` in the output is not the
  table above;
- `scripts/closed_loop.py`, `scripts/closed_loop_analysis.py` or anything in `cassvla/` that they import differs
  from the committed version recorded at the freeze (hashes in Freeze checks);
- a command other than the one below: a different `--out`, `--levels`, `--policies`, `--families`, `--seeds`,
  `--start-seed`, `--selector-dir` or `--oracle-labels`. The `--final-run` guard checks only the seed list, so it
  does not catch these; the run summary's `args` is checked after the run;
- a second run of any of these seeds into another folder, or a rerun of a finished chunk file;
- any change after the freeze to the metrics, hypotheses, margins, bootstrap, exclusion rules or the analysis
  script;
- any use of the final output to choose a method, a tau, a margin or a figure before the verdict is written.

These are not deviations: resuming after a stop with the identical command (finished chunk files are skipped, and
an unfinished chunk is only a `.tmp` file); the run stopping by itself under 800 MB of available memory; a
different `--procs` or `--chunk`, which change scheduling and not the episodes. Runs are not bit-identical across
resets (`docs/oracle.md`), so a rerun of the same chunk can give a different episode; that is why a finished chunk
is never rerun.

Anything after the verdict, such as other policies or other thresholds, or per-family cuts beyond D1, is post hoc
and is labelled so. Seeds 1260-1459 are seen after this run; any later use is post hoc.

## Run command

From the repository root, on the machine that holds `out/v6_closed/selector/`, after the freeze and the owner's
approval:

```
export OMP_NUM_THREADS=1
sha256sum out/v6_closed/selector/models.npz out/v6_closed/selector/thresholds.json
.venv/bin/python scripts/closed_loop.py run --out out/v6_closed/final --start-seed 1260 --seeds 200 --procs 8 --chunk 5 --final-run
.venv/bin/python scripts/closed_loop.py summarize out/v6_closed/final
.venv/bin/python scripts/closed_loop_analysis.py out/v6_closed/final --l5-margin 2.5
```

The `sha256sum` output must match the two file hashes above before the second line starts. The run takes the
defaults for `--levels` (low mid high) and `--policies` (none always_on signed) and for `--families` (all six).
`--final-run` makes the script accept the seed range 1260-1459 and nothing else. The output is one
`<family>_<first seed>.jsonl` per chunk and `run_summary_<time>.json`.

**Where it runs.** On the SJSU cluster, partition `cpuqs`, as the dev job did (job 174610, node c3, 1 node, 56 CPUs,
`--procs 56 --chunk 1`, via `closed_loop.sbatch`; the commands are in `HARNESS.md`). The final node is whatever
Slurm assigns; the node is recorded in the result note. Only the seed arguments, `--final-run` and the output
folder differ from the dev job, so `--procs 56 --chunk 1` instead of the `--procs 8 --chunk 5` above is not a
deviation.

**Measured on the dev run:** 1,680 simulated episodes in 56 s wall (sacct Elapsed; 53.2 s for the pool by the
harness), 44 min 59.7 s CPU (1.6 s per simulated episode including environment builds), 178.5 MB resident per
process, 9.9 GB for the job, exit 0, 0 harness errors. **Projected for the final run (not measured at that
size):** 5 times the dev run, so about 5 minutes wall on 56 processes and about 4 CPU hours (3.75 h from the dev
CPU time), well inside the job's 2 h limit. The earlier estimate of 140 CPU minutes is replaced by this one.

## Deviation log

None yet.

## Ledger entry (to apply at freeze)

To be added to `.agents/skills/doc/references/SEEDS.md` through `xewe_doc` at the freeze. Not applied yet. The
intro line "A new tuning or test run takes seeds from 1260 up." changes to say 1460 up.

```
Intro line:
Seeds below are already used. A new tuning or test run takes seeds from 1460 up.

Table row (after the 1160-1259 row):
| 1260-1459 | fifth final held-out test, the closed-loop run of the `signed` selector against always-on and no tools (Max); pre-registered in research/2026-11-27_wrapup/PREREG4.md after the dev run on train seeds (primary hypothesis: signed collides less than no tools; the collision cost against always-on is an estimate), before any final seed was run, frozen 2026-11-28; run once (`out/v6_closed/final`, selector hash 0af5fdc5...a9cbf7da). Never use it to choose methods or thresholds |
```
