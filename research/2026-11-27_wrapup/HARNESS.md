# Closed-loop harness (S4, 2026-11-27)

Code: `scripts/closed_loop.py`. Tests: `tests/test_closed_loop.py` (6 pass, about 6 s). No tracked module was changed.
Smoke output: `out/v6_closed/smoke/` and `smoke_oracle/` (run before the closed-loop calibration, so with the open-loop tau and hash `1b8908e4...`). Calibration output: `out/v6_closed/calibration/`. Frozen selector: `out/v6_closed/selector/`. Seed sets: `out/v6_closed/seed_sets.json`.
Seeds used: only train-split seeds of `out/v2_dataset` (101 128 161 188 224 255 282 313 343 373, every 21st train seed). No seed from 1160 up was run, and the script refuses them without `--final-run`.

## Design

**Episode.** One episode is (family, seed, noise level, policy). The ego resets and drives the hazard-blind cruise prefix with `Oracle._prefix`, the same code as the sweep, up to `t_lo`, the first time of the family's decision window (`FamilySpec.t_window[0]`). If the prefix itself ends the episode, the episode is logged as `prefix_ended` and is the same for every policy.

**Decision cadence.** A decision happens at `t_lo`, `t_lo + 1.0 s`, and so on. At each one the harness:

1. builds the decision record from the live state (`build_record`, which copies `Oracle.label` up to the rollouts);
2. gets the base observation, lets the policy pick tools, calls them at the level's noise, merges, and ranks with `ranker.rank`;
3. drives the top-ranked candidate with `Tracker` for 10 steps (1.0 s), then replans.

The decision at `t` uses the same tool noise as the open-loop record `(family, seed, t, level)`, because the noise is seeded from that key. The belief is rebuilt from scratch at every decision, with no memory of earlier tool answers.

**End conditions.** The first of these ends the episode:

- **collision:** a MetaDrive `crash_vehicle`, `crash_object` or `crash_human` flag, or polygon clearance to any non-light actor of 0 or less (the oracle's definition);
- **off-road:** `out_of_road`, `crash_sidewalk` or `crash_building`; MetaDrive also terminates on these;
- **route end:** `arrive_dest`;
- **time limit:** `min(t_hi + 5.0 s, 30 s)`, where `t_hi` is the end of the family's window and 5 s is the oracle horizon.

Red-light violation (`ego.red_light`) is recorded but does not end the episode. Decisions after `t_hi` are logged with `in_window = false`.

**Per-episode record.** Collision, red light, off-road (each with its time), `any_event` (the union of those three), end reason, odometer, route completion, minimum clearance, minimum TTC (computed as in the oracle, from `t_lo` on), tracking error, decisions, calls, and wall time.

**Per-decision record.** Time, tools called, chosen candidate, the base top-1, ranker margin, predicted gains of the selector, ego speed, tracking error of the 1 s segment. With `--oracle-labels` the harness also runs the oracle rollouts of all candidates at each decision and logs `c_star`, whether the chosen candidate is oracle-safe, and whether it collides. It then replays the episode to restore the state. This costs about 30 s per episode.

**Policies.**

| Policy | Tools called |
|---|---|
| `none` | none |
| `always_on` | roi, depth, collision, merged |
| `signed` | the tool with the highest predicted signed gain, if that gain is above the level's threshold tau |

`none` does not depend on the noise level, so it is simulated once per seed and written once per level (`shared_with_levels = true`). The 900-episode count in `PLAN.md` is per family: 6 families x 200 seeds x (1 + 3 + 3) = 8,400 simulated episodes, 10,800 rows.

**The `signed` selector.** It is the second final's `signed` (`signed_mse_abstain`, plandiscrim features, all 39). The training data are `train_dirs = v2_dataset, v2_extra_ds, v3_extra_ds` with their expected-gain files, which gives 34,718 rows (the script aborts on any other number, matching `n_train` in `out/v4_eval/final_geom.json`). For each level there are three MLPs (init seeds 0, 1, 2; 32 hidden units, MSE, 300 Adam steps, lr 0.01, L2 1e-3). `train-selector --verify` checks that the re-implemented fit equals `exp.fit_reg` (maximum difference 0.0 on 500 rows, seed 0, all three levels). The three init seeds are averaged: the predicted gains are the mean of the three networks, which differs from the open-loop evaluation in one way: it ranked by each seed separately and averaged the metric.

**Threshold.** One constant tau per level. It is first set on the open-loop data and then recalibrated in closed loop, because the open-loop tau gave 0.67 to 0.71 calls per decision in the closed loop.

1. *Open-loop tau* (`tau_open_loop` in `thresholds.json`, kept for reference): the cut on the held-out val split of `out/v2_dataset` (2,222 rows; not in training, not a final seed) that calls 60% of decisions, never below 0. This copies the open-loop budget of 0.6, which calls the top 60% of decisions by predicted gain and only if the gain is above 0 (`final.py`: `mask_for` and `allow`). The abstain rule did not bind: 73% to 82% of val decisions have a positive gain. Values: low 0.24396, mid 0.15923, high 0.08928. On the v2 test split the same tau calls 0.616, 0.620 and 0.631 of decisions; `final_geom.json` has an open-loop call rate of exactly 0.6 at budget 0.6.
2. *Closed-loop calibration* (`python scripts/closed_loop.py calibrate --procs 8`): run `signed` on the 30 calibration seeds (below), all 6 families and the 3 levels (540 episodes per iteration). Over every logged decision of that run, tau is set to the cut of `max(pred_gains)` that gives 0.60 of decisions a call, `max(0, cut)` as before. Because the trajectory depends on tau, the harness re-runs with the new tau and repeats, per level, until the measured rate is within 0.60 +/- 0.02, with at most 3 re-runs. A level that has converged keeps its tau and drops out of later iterations. The models do not change.

| Iteration | tau (low / mid / high) | Measured calls per decision (low / mid / high) | Decisions per level (low / mid / high) |
|---|---|---|---|
| 0 (open-loop tau) | 0.24396 / 0.15923 / 0.08928 | 0.7057 / 0.7083 / 0.6735 | 1903 / 1851 / 1844 |
| 1 (re-run with the new tau) | 0.37010 / 0.27600 / 0.12725 | 0.6016 / 0.6054 / 0.6080 | 1870 / 1812 / 1811 |

All three levels converged at iteration 1, so the frozen tau is the iteration-1 tau: **low 0.3701, mid 0.276, high 0.12725**. Not tuned further on any outcome; the rule uses only the logged predicted gains and the call decisions.

Seed sets (train split of `out/v2_dataset`, from `default_rng(20261127).permutation(train)`, no overlap; written by `closed_loop.py seed-sets` to `out/v6_closed/seed_sets.json`):

- calibration (30): 106 108 139 141 154 155 163 180 188 192 202 217 232 243 250 251 256 272 276 301 307 315 317 332 364 366 375 381 386 391
- dev (40): 111 131 133 147 158 159 166 195 199 200 206 214 221 230 231 235 260 262 265 273 280 287 288 290 294 299 304 313 330 336 339 340 346 347 348 349 367 370 392 397

**Frozen artefacts and hash.** `out/v6_closed/selector/` holds `models.npz` (unchanged since training), `thresholds.json` (now with the calibrated `tau`, `tau_open_loop` and the full calibration history) and `MANIFEST.json`. The harness refuses to start if the files do not match the manifest. Combined SHA-256 (`models.npz` hash followed by `thresholds.json` hash):

`0af5fdc5d6847e376b6d486b28bb35071b841b8d620fc323f9a48c06a9cbf7da`

(`models.npz` alone: `e61f37403101fedd928bbb76ff7d64fea154e3a3c74936413a477497ca4386f6`; `thresholds.json`: `fe75f2a8865d2e3efa3d500261c58ddf3d5fa3f9d9d145e6213a9f53405fab31`. The earlier open-loop-tau hash `1b8908e4...` and the iteration-1 working hash `6fc26473...` are not used for any result.)

`.gitignore` ignores `out/` and `*.npz`, so these files are not in git. Keep the folder, or copy it to the cluster as is. Retraining with `train-selector` overwrites the calibration; whether it would reproduce the same `models.npz` was not checked.

## Differences from the open-loop setup

1. **Decision states.** Open loop evaluates only decisions in `retained` scenes (the oracle finds at least one safe and one unsafe candidate) on the 0.5 s grid, always after the hazard-blind prefix. Closed loop decides on every state the policy reaches, every 1 s, including states where nothing is wrong and states after the window.
2. **Candidates start at the ego.** The generator starts each path on the lane centre. After a lane change begins, the ego is off centre, and in a test on `lane_blockage` seed 101 the offset reached 1.7 m over 6 s and the lane change never finished, because each replan restarted it. `reanchor` shifts each path to start at the ego and lets the shift fade linearly over 3 s (the lane-change blend time). With the ego on the lane centre nothing changes. After this change the same lane change finished in about 3 s. This was checked on that one seed, not as a systematic ablation. The shifted paths also feed the ranker and the selector features.
3. **No memory.** The belief is rebuilt at each decision from the base observation and the tools called at that decision. A pedestrian found by `roi` at one decision is forgotten at the next if the policy does not call a tool.
4. **Outcome is driven, not scored.** There is no oracle in the loop by default, so there is no "oracle-unsafe" label per decision. The outcome is what happened in the simulator.
5. **The call budget is a threshold, not a rank.** Open loop calls exactly the top 60% of a dataset. Closed loop applies a fixed tau per level, calibrated so that 0.60 of the decisions on the 30 calibration seeds get a call (measured 0.60 to 0.61). On other seeds the rate is whatever the visited states give; it is reported, not tuned.
6. **Extra time after the window.** Episodes continue to `t_hi + 5 s`. In the smoke, 16 of 47 collisions came more than 1 s after `t_hi` (most in `merge_closing_speed`).
7. **Candidate bank.** The bank has `keep` (hold speed), `keep_fast` (+3 m/s) and the others, but no "return to 8 m/s cruise". A policy that decelerates stays slow unless `keep_fast` is picked. Progress numbers reflect this.
8. **Reset drift.** `docs/oracle.md` notes that resetting the same env is not bit-identical. The same smoke run with `--oracle-labels` (replays inside the episode) gave the same end reason and the same chosen candidates in 34 of 36 episodes; the 2 others were in `lead_brake_cutin` seed 128. Runs with and without `--oracle-labels` are therefore separate runs.

## Smoke test

60 scenarios (6 families x 10 train-split seeds), 7 simulated episodes each (420), 540 rows. No seed was used to choose anything. Command: `python scripts/closed_loop.py run --out out/v6_closed/smoke --seed-list 101 128 161 188 224 255 282 313 343 373 --procs 4`. Table: `python scripts/closed_loop.py summarize out/v6_closed/smoke`.

| Policy | Level | n | Collision | Red light | Off-road | Any event | Calls per decision | Decisions per episode | Odometer (m) | Mean min clearance (m) |
|---|---|---|---|---|---|---|---|---|---|---|
| none | all | 60 | 0.300 | 0.050 | 0 | 0.350 | 0 | 9.2 | 62.8 | 14.0 |
| always_on | low | 60 | 0.017 | 0 | 0 | 0.017 | 3 | 10.8 | 65.1 | 16.2 |
| always_on | mid | 60 | 0.067 | 0 | 0 | 0.067 | 3 | 10.5 | 62.4 | 15.5 |
| always_on | high | 60 | 0.117 | 0 | 0 | 0.117 | 3 | 10.3 | 62.0 | 15.5 |
| signed | low | 60 | 0.033 | 0 | 0 | 0.033 | 0.710 | 10.7 | 64.0 | 16.2 |
| signed | mid | 60 | 0.117 | 0 | 0 | 0.117 | 0.690 | 10.3 | 60.8 | 15.7 |
| signed | high | 60 | 0.133 | 0 | 0 | 0.133 | 0.697 | 9.9 | 61.3 | 14.7 |

Collision rate by family (none / always_on low, mid, high / signed low, mid, high):

| Family | none | always_on low, mid, high | signed low, mid, high |
|---|---|---|---|
| ambiguous_light | 0.10 | 0, 0, 0.10 | 0, 0, 0 |
| lane_blockage | 0 | 0, 0, 0 | 0, 0, 0 |
| lead_brake_cutin | 0.90 | 0.10, 0.40, 0.40 | 0.20, 0.60, 0.70 |
| merge_closing_speed | 0.60 | 0, 0, 0.10 | 0, 0.10, 0.10 |
| occluded_cross_traffic | 0.10 | 0, 0, 0.10 | 0, 0, 0 |
| occluded_pedestrian | 0.10 | 0, 0, 0 | 0, 0, 0 |

These are 10 seeds per cell, so one episode moves a rate by 0.10. They are a check that the harness works, not an estimate of anything.

Harness checks:

- **Crashes:** 0 harness errors, 0 prefix-ended scenarios, 0 off-road events, 0 "off-road with nothing within 10 m" suspects. The 0 off-road events mean the suspect rule was never exercised.
- **Tracking:** error per 1 s segment, measured against the shifted path. Lateral: median 0.11 m, p95 0.57 m, max 0.99 m. Along-track: median 0.19 m, p95 0.93 m, max 1.28 m.
- **End reasons (420 simulated):** 275 time limit, 98 route end, 47 collision.
- **Plausibility:** `none` collides in `occluded_pedestrian` (1 of 10), `lead_brake_cutin` (9 of 10) and `merge_closing_speed` (6 of 10). `always_on` is below `none` overall at all levels (0.017, 0.067, 0.117 against 0.300). It collides more at high noise than at low noise, which fits the noisier tools.
- **Call rate of `signed`:** 0.69 to 0.71 calls per decision against 0.6 in open loop. It differs by family (over all decisions in the smoke: 0.44 in `occluded_cross_traffic`, 0.85 in `ambiguous_light`). Not tuned.
- **`signed` against `always_on` in the smoke:** `signed` is worse in `lead_brake_cutin` (0.6 against 0.4 at mid, 0.7 against 0.4 at high). With 10 seeds this is only a pointer for the pre-registration, not a result.
- **Oracle labels (36 episodes, 2 seeds per family, level mid):** share of decisions where the chosen candidate is oracle-unsafe: `none` 0.47, `always_on` 0.38, `signed` 0.32 (109, 117 and 123 decisions). This is a count of decisions, not a rate per seed. The chosen candidate is `c*` in 0.47, 0.57 and 0.59 of in-window decisions.

## Dev run (train seeds)

Run on the SJSU cluster, partition `cpuqs`, on 2026-11-28. These are train-split seeds (the 40 dev seeds listed above); the numbers are for the power analysis and are not a result.

- **Job:** Slurm 174610 (`cass_closed_dev`), node c3, 1 node, 56 CPUs, 32 GB requested, `--procs 56 --chunk 1`, frozen tau (low 0.3701, mid 0.276, high 0.12725), selector hash `0af5fdc5...` checked at start. Exit 0, 0 harness errors.
- **Wall time:** 56 s by sacct (Elapsed 00:00:56); the harness reports 53.2 s for the pool. 240 chunks of 7 simulated episodes, 1,680 simulated episodes, 2,160 rows.
- **CPU time:** 44 min 59.7 s by sacct (TotalCPU; user 43 min 7 s), which is 1.6 s per simulated episode including environment builds (harness mean 1.22 s per episode). Peak memory: 178.5 MB resident per process, 9.9 GB for the job (sacct MaxRSS, summed over 56 processes). Minimum available memory on the node 119.8 GB.
- **Output:** `out/v6_closed/dev/` (240 chunk files, `run_summary_*.json`, `summary.json`, `summarize.txt`, `slurm_174610.log`). Pulled back with rsync and summarised locally: `scripts/closed_loop.py summarize out/v6_closed/dev`.
- **Cluster check before the run:** `$D/venv` has metadrive-simulator 0.4.3 (`importlib.metadata`; `metadrive.__version__` does not exist), Python 3.11.18, and `tests/test_closed_loop.py` gave 8 passed in 7 s on a cpuqs node (srun job 174587). The venv needed no repair.
- **Sync deviation:** the code rsync left out `research/` as well as `.venv`, `out` and `.git`. It holds 398 MB of small files from the literature sweep, the transfer was too slow, and the run does not read it. The selector files were copied unchanged; sha256 prefixes match (`models.npz` e61f3740, `thresholds.json` fe75f2a8).

Collisions, any event and calls per decision (n = 240 episodes per row; `none` is the same simulation at every level):

| Policy | Level | Collision | Red light | Off-road | Any event | Calls per decision | Calls per decision in window | Decisions per episode | Odometer (m) | Mean min clearance (m) |
|---|---|---|---|---|---|---|---|---|---|---|
| none | all | 0.304 | 0.050 | 0 | 0.354 | 0 | 0 | 9.3 | 62.6 | 10.92 |
| always_on | low | 0.025 | 0 | 0.004 | 0.029 | 3 | 3 | 10.9 | 63.1 | 14.21 |
| always_on | mid | 0.071 | 0 | 0.008 | 0.079 | 3 | 3 | 10.5 | 61.4 | 13.23 |
| always_on | high | 0.104 | 0.004 | 0 | 0.108 | 3 | 3 | 10.6 | 58.0 | 13.44 |
| signed@0.6 | low | 0.125 | 0.008 | 0.004 | 0.138 | 0.594 | 0.629 | 10.5 | 60.7 | 13.31 |
| signed@0.6 | mid | 0.129 | 0.008 | 0 | 0.138 | 0.594 | 0.628 | 10.3 | 60.2 | 12.50 |
| signed@0.6 | high | 0.167 | 0 | 0 | 0.167 | 0.616 | 0.649 | 10.1 | 58.6 | 12.48 |

End reasons (1,680 simulated): arrive_dest 307, collision 222, off_road 4, time_limit 1,147. Tracking error per 1 s segment: lateral median 0.12 m, p95 0.56, max 1.01; along median 0.20, p95 0.93, max 1.31.

Collision rate by family (none / always_on low, mid, high / signed low, mid, high; 40 seeds per cell):

| Family | none | always_on | signed |
|---|---|---|---|
| ambiguous_light | 0.15 | 0, 0, 0 | 0, 0, 0.03 |
| lane_blockage | 0.05 | 0, 0, 0.07 | 0, 0, 0 |
| lead_brake_cutin | 0.82 | 0.15, 0.33, 0.47 | 0.57, 0.55, 0.65 |
| merge_closing_speed | 0.50 | 0, 0, 0 | 0.07, 0.07, 0.20 |
| occluded_cross_traffic | 0.07 | 0, 0.10, 0.07 | 0.10, 0.15, 0.10 |
| occluded_pedestrian | 0.23 | 0, 0, 0 | 0, 0, 0.03 |

Reading: on the dev seeds `signed@0.6` collides more than `always_on` at every level, mostly in `lead_brake_cutin` and `merge_closing_speed`, as the smoke test hinted. The paired difference is above the proposed +0.02 non-inferiority margin at all three levels. Both are 40-seed estimates.

### Expected CI half-widths for a 200-seed final run

Paired difference on the same (family, seed) episode, signed@0.6 minus the comparator, 95% half-width for 200 seeds x 6 families. **Method:** seed-clustered. The unit is the seed: the 6 family differences of a seed are averaged, and the SD of the 40 seed means (`SD/seed-mean`) gives `1.96 * SD / sqrt(200)` (normal approximation). A paired seed bootstrap (20,000 resamples of 200 seeds drawn from the 40 seed means, half of the 2.5-97.5 percentile range) agrees within 0.001. The episode-independent number (`1.96 * SD_episode / sqrt(1200)`) is the one `summarize` prints; it is almost the same here. Half-widths are for the SD seen on 40 seeds, so they carry its sampling error (about 11% on an SD from 40 seeds); the mean difference is shown for orientation and is not part of the pre-registration.

Primary: collision, signed@0.6 minus always_on.

| Level | Mean diff (dev) | SD per seed mean | Half-width, normal (seed-clustered) | Half-width, seed bootstrap | Half-width, episodes independent |
|---|---|---|---|---|---|
| low | +0.100 | 0.124 | 0.0172 | 0.0167 | 0.0185 |
| mid | +0.058 | 0.144 | 0.0200 | 0.0200 | 0.0184 |
| high | +0.063 | 0.159 | 0.0220 | 0.0217 | 0.0226 |

Secondary: any event, signed@0.6 minus always_on.

| Level | Mean diff (dev) | SD per seed mean | Half-width, normal (seed-clustered) | Half-width, seed bootstrap | Half-width, episodes independent |
|---|---|---|---|---|---|
| low | +0.108 | 0.144 | 0.0200 | 0.0196 | 0.0198 |
| mid | +0.058 | 0.153 | 0.0213 | 0.0208 | 0.0198 |
| high | +0.058 | 0.167 | 0.0231 | 0.0229 | 0.0229 |

Against `none` (collision; any event), same method, normal / bootstrap: low 0.0284 / 0.0275 and 0.0297 / 0.0292; mid 0.0256 / 0.0254 and 0.0263 / 0.0258; high 0.0245 / 0.0242 and 0.0263 / 0.0258. Mean differences (collision) are -0.179, -0.175 and -0.138.

What this means for the margin: the half-width is 0.017 to 0.022, about the size of the proposed +0.02 margin. A non-inferiority test passes only if the upper limit (mean + half-width) is below +0.02, so the final run can confirm non-inferiority only if the true difference is below about 0 to +0.003. With the dev means (+0.06 to +0.10) it would fail clearly. The numbers use the dev SD; the SD grows with the true difference, so a smaller true difference gives somewhat smaller half-widths.

## Time and memory

- **Speed:** 0.98 s per simulated episode on average (smoke: 420 episodes, 130 s wall on 4 processes, including environment builds). The calibration took about 2 minutes per iteration for 540 episodes on 8 processes on this machine while other jobs ran.
- **Memory:** peak resident memory 202 MB per process (229 MB with `--oracle-labels`).
- **Estimates (not measured at that size):** dev run 40 seeds x 6 families x 7 = 1,680 simulated episodes, about 30 CPU minutes. Final run 200 seeds x 6 x 7 = 8,400 episodes, about 140 CPU minutes, so about 20 to 25 minutes on 8 processes and about 1.8 GB of memory in total.
- **With `--oracle-labels`:** about 30 s per episode. Use it only on a subset of seeds, in a separate output folder.

## Known issues and open points

- The harness cannot tell a ranker error from a tracker error by itself. Tracking errors were small, but the check is in the numbers above, not a test.
- 10 smoke seeds per cell cannot show whether `signed` is non-inferior.
- The time limit `t_hi + 5 s` and the 3 s re-anchoring fade are my choices. Both change outcomes; neither was tuned on outcomes, but the re-anchoring was added after I saw the lane change stall.
- The closed-loop tau is fitted to the call rate on 30 seeds, so on other seeds the measured rate can differ by a few points (0.60 to 0.61 on the calibration seeds themselves, which is in-sample).
- Scripted actors do not react to the ego, so some collisions are the hazard hitting the ego from the side or behind. They count as collisions, as in the oracle.
- `none` on the same seed is identical across levels by construction, so bootstrap over seeds must pair on seed and not treat the three levels as independent.
- `.gitignore` excludes `out/` and `*.npz`, so the frozen selector is not committed.
- A scratch script that did not call `close()` crashed with a segmentation fault at interpreter exit. The harness closes its environments, and no crash appeared in 60 smoke chunks.

## Run-time inputs and commands for the cluster

**What a run reads.** Checked by reading the code and by running one family and one seed from a clean copy that held only `scripts/`, `cassvla/`, `out/v6_closed/selector/` and `out/v6_closed/seed_sets.json`. It needs:

- the repository code (`scripts/closed_loop.py`, `cassvla/`) and the `.venv` from `scripts/setup.sh` (MetaDrive 0.4.3, numpy; no torch, no GPU);
- `out/v6_closed/selector/` with its three files, unchanged (the hash above is checked at start);
- `out/v6_closed/seed_sets.json`, only if you pass `--seed-set dev`; with `--seed-list` or `--start-seed` it is not read.

It does not read `out/v2_dataset`, the expected-gain files, the sweeps or any VLM file. Those are read only by `train-selector`, `calibrate` (to build the seed sets) and tests. The run writes only under `--out`. Each process needs about 230 MB; set `OMP_NUM_THREADS=1`. The `LD_LIBRARY_PATH` and `FONTCONFIG_FILE` exports from `ENV.md` are for this machine's missing system libraries; skip them if `import cv2, metadrive` already works on the node.

**Cluster commands as run for the dev job (2026-11-28).** `D=/data/cmpe249-fa26/students/017025164`, ControlMaster to hpc1 at `/tmp/claude-1000/cm-hpc1`, second master to g17 at `/tmp/cm-$USER/g17` on hpc1 (`VPN_AND_SSH.md` section 6).

```
# 1. code and frozen files (no .venv, out, .git; research/ left out for speed)
rsync -a -e "ssh -o ControlPath=/tmp/claude-1000/cm-hpc1" --exclude .venv --exclude out --exclude .git --exclude research ./ coe-hpc1:$D/CASS-VLA/
rsync -a -e "ssh -o ControlPath=/tmp/claude-1000/cm-hpc1" --relative out/v6_closed/selector out/v6_closed/seed_sets.json coe-hpc1:$D/CASS-VLA/
scp -o ControlPath=/tmp/claude-1000/cm-hpc1 closed_loop.sbatch coe-hpc1:$D/jobs/

# 2. submit on g17 (submit.sh holds: cd $D/CASS-VLA; sbatch $D/jobs/closed_loop.sbatch ARGS </dev/null)
ssh -o ControlPath=/tmp/claude-1000/cm-hpc1 coe-hpc1 'ssh -o BatchMode=yes -o ControlPath=/tmp/cm-$USER/g17 g17 "bash -s"' < submit.sh

# 3. watch
ssh -o ControlPath=/tmp/claude-1000/cm-hpc1 coe-hpc1 'ssh -o BatchMode=yes -o ControlPath=/tmp/cm-$USER/g17 g17 "squeue -j JOBID; sacct -j JOBID -X -o JobID,State,Elapsed,TotalCPU -P"' </dev/null

# 4. pull and summarise
rsync -a -e "ssh -o ControlPath=/tmp/claude-1000/cm-hpc1" coe-hpc1:$D/CASS-VLA/out/v6_closed/dev/ out/v6_closed/dev/
.venv/bin/python scripts/closed_loop.py summarize out/v6_closed/dev      # with the local env from ENV.md
```

Job script, copy in `$D/jobs/closed_loop_dev.sbatch` (rename to `closed_loop.sbatch` for the final run; the content does not change):

```
#!/bin/bash
#SBATCH --job-name=cass_closed_dev
#SBATCH --partition=cpuqs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=56
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=/data/cmpe249-fa26/students/017025164/logs/%x_%j.log
D=/data/cmpe249-fa26/students/017025164
cd $D/CASS-VLA
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=$D/cache/mpl
OUT=$1; shift
echo "node $(hostname)  $(date)  out $OUT  args $*"
$D/venv/bin/python scripts/closed_loop.py run --out $OUT "$@" --procs 56 --chunk 1
echo "exit $?  $(date)"
```

Dev: `sbatch $D/jobs/closed_loop_dev.sbatch out/v6_closed/dev --seed-set dev`. Final (only after the pre-registration is approved; seeds 1260-1459, nothing else is accepted with `--final-run`): `sbatch $D/jobs/closed_loop_dev.sbatch out/v6_closed/final --start-seed 1260 --seeds 200 --final-run`, then pull `out/v6_closed/final` and run `summarize` on it. Only the seed arguments, `--final-run` and the output folder change. The final run is 200 seeds x 6 families = 1,200 chunks of 1; at 56 processes that is about 5x the dev run, so expect about 5 minutes wall and 4 CPU hours. The 2 h limit is ample. The job needs the frozen selector at `$D/CASS-VLA/out/v6_closed/selector` and the check on the cluster venv from the dev job still holding (rerun `tests/test_closed_loop.py` on a node through `srun` first, as in the dev job).

Finished chunks are kept, and rerunning the same command skips them. Output is one `<family>_<first seed>.jsonl` per chunk plus `run_summary_<time>.json` (with the selector hash and the repository revision). The run stops by itself below 800 MB available (`--min-free-mb`).
