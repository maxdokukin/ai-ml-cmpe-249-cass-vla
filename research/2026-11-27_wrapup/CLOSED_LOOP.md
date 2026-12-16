# Closed-loop final run: results (PREREG4)

Pre-registration: `PREREG4.md`, frozen 2026-11-28. Run once on seeds 1260-1459 (200 seeds, 6 families, 3 noise levels, 3 policies). Every number below is read from `out/v6_closed/final/closed_loop_analysis.json` (written by `scripts/closed_loop_analysis.py out/v6_closed/final --l5-margin 2.5`), except the plain rates and counts in the run-facts and D1 rate columns, which come from `out/v6_closed/final/summary.json` (written by `closed_loop.py summarize`). Hypotheses are the PREREG4 ones; the script's own labels L1 to L5 map to S1, H1, S2, S3, S4 (PREREG4, last paragraph of Hypotheses).

## Verdict

- **H1 (primary): PASS** at all three levels.
- **E1 (estimate, no pass or fail):** `signed` collides more than `always_on` at every level, at about 0.2 of its calls (table below).
- **S1: FAIL**, **S2: PASS**, **S3: FAIL**, **S4: FAIL**.
- Sensitivity: robust, no verdict changes. No deviation from PREREG4 (see Run facts).
- Intervals computed: 33 (95% percentile bootstrap over seeds, paired, 10,000 resamples, `default_rng(20261128)`). Secondary and descriptive results are not corrected for multiplicity.

## H1: signed - none, collision (rule: upper bound below 0 at every level)

| Level | none | signed | Difference [95% CI] | Upper bound < 0 |
|---|---|---|---|---|
| low | 0.3300 | 0.0933 | -0.2367 [-0.2608, -0.2133] | yes |
| mid | 0.3300 | 0.1292 | -0.2008 [-0.2242, -0.1775] | yes |
| high | 0.3300 | 0.1500 | -0.1800 [-0.2050, -0.1558] | yes |

Result: **PASS**.

## E1: collision cost of signed relative to always_on, next to the call ratio

| Level | always_on collision | signed collision | signed - always_on [95% CI] | signed calls per decision | Call ratio (calls / 3) |
|---|---|---|---|---|---|
| low | 0.0208 | 0.0933 | +0.0725 [+0.0583, +0.0867] | 0.5924 | 0.1975 |
| mid | 0.0475 | 0.1292 | +0.0817 [+0.0658, +0.0975] | 0.6087 | 0.2029 |
| high | 0.1017 | 0.1500 | +0.0483 [+0.0308, +0.0667] | 0.6188 | 0.2063 |

No margin and no verdict applies to E1.

## Secondary tests

| Test | Rule | low | mid | high | Result |
|---|---|---|---|---|---|
| S1 | upper bound of collision diff signed - always_on < +0.02 | +0.0725 [+0.0583, +0.0867] FAIL | +0.0817 [+0.0658, +0.0975] FAIL | +0.0483 [+0.0308, +0.0667] FAIL | **FAIL** |
| S2 | pooled signed calls per decision in [0.55, 0.65] | 0.5924 ok | 0.6087 ok | 0.6188 ok | **PASS** |
| S3 | upper bound of any_event diff signed - always_on < +0.02 | +0.0767 [+0.0600, +0.0933] FAIL | +0.0875 [+0.0708, +0.1042] FAIL | +0.0558 [+0.0375, +0.0742] FAIL | **FAIL** |
| S4 | lower bound of odometer_m diff signed - always_on > -2.5 m | -1.574 [-2.523, -0.650] FAIL | -1.071 [-2.146, -0.009] ok | +0.702 [-0.423, +1.866] ok | **FAIL** |

S1 and S3 failed at every level, as PREREG4 said in advance they probably would. S4 failed at low noise only (lower bound -2.523 m). Calls per decision in window: low 0.6320, mid 0.6386, high 0.6590.

## D1: per-family collision, signed - always_on [95% CI] (200 seeds per cell)

| Family | Level | signed | always_on | none | signed - always_on [95% CI] |
|---|---|---|---|---|---|
| ambiguous_light | low | 0.000 | 0.000 | 0.150 | +0.000 [+0.000, +0.000] |
| ambiguous_light | mid | 0.000 | 0.000 | 0.150 | +0.000 [+0.000, +0.000] |
| ambiguous_light | high | 0.035 | 0.015 | 0.150 | +0.020 [+0.000, +0.045] |
| lane_blockage | low | 0.000 | 0.000 | 0.065 | +0.000 [+0.000, +0.000] |
| lane_blockage | mid | 0.000 | 0.000 | 0.065 | +0.000 [+0.000, +0.000] |
| lane_blockage | high | 0.005 | 0.005 | 0.065 | +0.000 [-0.015, +0.015] |
| lead_brake_cutin | low | 0.470 | 0.075 | 0.860 | +0.395 [+0.320, +0.475] |
| lead_brake_cutin | mid | 0.650 | 0.265 | 0.860 | +0.385 [+0.300, +0.470] |
| lead_brake_cutin | high | 0.660 | 0.505 | 0.860 | +0.155 [+0.070, +0.240] |
| merge_closing_speed | low | 0.020 | 0.000 | 0.535 | +0.020 [+0.005, +0.040] |
| merge_closing_speed | mid | 0.050 | 0.005 | 0.535 | +0.045 [+0.020, +0.075] |
| merge_closing_speed | high | 0.120 | 0.055 | 0.535 | +0.065 [+0.015, +0.115] |
| occluded_cross_traffic | low | 0.055 | 0.050 | 0.080 | +0.005 [-0.025, +0.035] |
| occluded_cross_traffic | mid | 0.040 | 0.015 | 0.080 | +0.025 [+0.000, +0.050] |
| occluded_cross_traffic | high | 0.060 | 0.020 | 0.080 | +0.040 [+0.010, +0.070] |
| occluded_pedestrian | low | 0.015 | 0.000 | 0.290 | +0.015 [+0.000, +0.035] |
| occluded_pedestrian | mid | 0.035 | 0.000 | 0.290 | +0.035 [+0.015, +0.060] |
| occluded_pedestrian | high | 0.020 | 0.010 | 0.290 | +0.010 [-0.015, +0.035] |

The cost is concentrated in `lead_brake_cutin` (+0.395, +0.385, +0.155 at low, mid, high), as the dev run flagged. `merge_closing_speed` is higher at every level but small (+0.020, +0.045, +0.065). `ambiguous_light` and `lane_blockage` show no difference except `ambiguous_light` at high noise (+0.020). Per-family intervals are uncorrected.

## D2: always_on - none, collision

| Level | Difference [95% CI] |
|---|---|
| low | -0.3092 [-0.3308, -0.2875] |
| mid | -0.2825 [-0.3050, -0.2608] |
| high | -0.2283 [-0.2525, -0.2042] |

## D3: red light, off-road, late collisions (late: t_collision > t_hi + 1.0 s)

| Policy | Level | n | red_light n | off_road n | collisions | late collisions | late share |
|---|---|---|---|---|---|---|---|
| none | low | 1200 | 57 | 0 | 396 | 166 | 0.419 |
| none | mid | 1200 | 57 | 0 | 396 | 166 | 0.419 |
| none | high | 1200 | 57 | 0 | 396 | 166 | 0.419 |
| always_on | low | 1200 | 1 | 8 | 25 | 5 | 0.200 |
| always_on | mid | 1200 | 0 | 6 | 57 | 11 | 0.193 |
| always_on | high | 1200 | 2 | 1 | 122 | 33 | 0.270 |
| signed | low | 1200 | 10 | 4 | 112 | 21 | 0.188 |
| signed | mid | 1200 | 10 | 3 | 155 | 29 | 0.187 |
| signed | high | 1200 | 7 | 5 | 180 | 46 | 0.256 |

(`none` is the same simulated episode at every level.)

## Exclusions and sensitivity

- `prefix_ended` scenarios dropped: 0. Rows analysed: 10800 of 10800 (200 seeds, 1,200 episodes per policy and level).
- `harness_error` and `harness_suspect` episodes: 0.
- Sensitivity (drop every family-seed with a harness error or suspect): dropped family-seeds 0, so the analysis equals the primary one. Pass/fail per hypothesis (script labels): {'L1': False, 'L2': True, 'L4': False, 'L5': False, 'L3': True}. Not robust: none.
- End reasons over 8,400 simulated episodes: {'arrive_dest': 1773, 'collision': 1047, 'off_road': 27, 'time_limit': 5553}.

## Run facts

- Slurm job 174866 (`cass_closed_dev` script, copy `$D/jobs/closed_loop_dev.sbatch`), partition `cpuqs`, node c4, 1 node, 56 CPUs, 32 GB requested. Started 2026-11-28 02:35:59 PST, exit 0.
- Elapsed 00:04:11 (sacct); the harness pool wall time was 247.1 s. TotalCPU 3:41:28 (UserCPU 3:33:18). Peak memory 10,023,572 KB over the job (sacct MaxRSS of the batch step), max 180.2 MB resident per process (harness). Minimum available memory on the node 119,505 MB.
- Command arguments as logged in `run_summary_1795862408.json`: `--out out/v6_closed/final --start-seed 1260 --seeds 200 --procs 56 --chunk 1 --final-run`, default levels, policies and families, no oracle labels, no selector-dir override.
- Selector sha256 printed and recorded: `0af5fdc5d6847e376b6d486b28bb35071b841b8d620fc323f9a48c06a9cbf7da`, tau low 0.3701, mid 0.276, high 0.12725: equal to the frozen values.
- `scripts/closed_loop.py` and `scripts/closed_loop_analysis.py` had the frozen hashes locally and on the cluster before the run and locally before the analysis.
- The guard (`--check-only`, run on a cpuqs node by srun before the job) passed 7 checks: seeds, selector_hash, policies, levels, families, out_empty, no_other_final_run. The real run added `lock_written`. `FINAL_RUN.lock` is in the output folder and was not touched.
- 1,200 chunk files, 10,800 rows, 8,400 simulated episodes, 0 harness errors, 0 suspects, mean 1.24 s per simulated episode.
- Slurm log: `out/v6_closed/final/slurm_174866.log`.

## Deviations

None. The code rsync left out `.venv`, `out`, `.git` and `research/` (as in the dev run; the run does not read `research/`). The ledger entry of PREREG4 was applied to `.agents/skills/doc/references/SEEDS.md` before the run. The `run_summary` records `git: ''` (no repository revision in the cluster copy, which has no `.git`); the hashes identify the code.

## Exploratory notes (post hoc, no verdict)

- The call rate on the final seeds (0.592, 0.609, 0.619) is close to the 0.60 calibration, so S2 holds.
- Against the dev run the collision cost of `signed` over `always_on` was +0.100, +0.058, +0.063 and is now +0.0725, +0.0817, +0.0483. The ordering of the families is the same.
