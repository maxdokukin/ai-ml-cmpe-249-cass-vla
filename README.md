# CASS-VLA: a learned tool selector for driving planners

A selector that picks one perception tool for a driving planner to call, or none. It is Max Dokukin's part of a two-person CMPE 249 project at SJSU.

![The same pedestrian scene with three planners](static/media/pedestrian_demo.gif)

## Problem

A planner often has several candidate maneuvers that look equally good until one detail is checked, such as a pedestrian behind a parked car.

- Calling all three tools (region of interest, depth, collision check) at every decision costs 3 calls each time.
- Calling none leaves the ambiguity in place, and the car collides in 33% of test runs.
- Triggers based on the scene, or on how unsure the planner is, spend calls where no tool helps.

## Solution

The selector reads the candidate maneuvers and predicts how much each tool would improve the choice. It calls the best tool only when that gain is above zero, and it uses 0.6 calls per decision, a fifth of always-on.

1. It looks at the candidates, not only at the scene, because a tool is worth calling only when it would change the choice.
2. It trains on oracle labels from MetaDrive ground truth, so every decision has a known best maneuver.
3. It predicts signed gains, so it learns when a noisy tool would make the choice worse, and then calls nothing.

## See it

In the clip, with no tools the car hits the pedestrian. The selector checks depth three times and stops in time, and always-on stops too, after 27 calls.

Over 200 unseen seeds in each of 6 scenario types, run in closed loop:

![Collision rate in closed loop](static/media/closed_loop.png)

## Why not always-on or a confidence trigger

| Policy | Calls per decision | Collision rate, mid noise |
|---|---:|---:|
| No tools | 0 | 0.33 |
| Learned selector | 0.6 | 0.13 |
| Always-on | 3 | 0.05 |

Open loop, the selector stays within 0.01 of always-on accuracy at all three noise levels. At mid noise it scores 0.434 mean accuracy over budgets, against 0.354 for the confidence (margin) trigger. In closed loop it is 5 to 8 points behind always-on. Most of that gap comes from one scenario type, where the car ahead brakes and cuts in.

## Install

You need [uv](https://docs.astral.sh/uv/). From the repository root:

```sh
./scripts/setup.sh
source .venv/bin/activate
export OMP_NUM_THREADS=1
```

The first run downloads 200 MB of MetaDrive assets.

## Usage

Run the closed-loop harness with the policies `none`, `always_on` and `signed`:

```sh
python scripts/closed_loop.py run --out out/v6_closed/dev --seed-set dev --procs 8 --chunk 5
python scripts/closed_loop.py summarize out/v6_closed/dev
```

Reproduce the open-loop numbers with the rules in [PREREG.md](research/2026-11-19_learned_selector/PREREG.md) and [PREREG2.md](research/2026-11-19_learned_selector/run2/PREREG2.md). The results land in `out/v3_eval` and `out/v4_eval`.

Rebuild the IEEE report with `cd paper && make`, which needs `tectonic`. The built copy is [CASS-VLA_final_report.pdf](CASS-VLA_final_report.pdf).

## Status

The project is finished. All rules for the three final tests were written before the results existed. The closed-loop test passed against no tools at every noise level and failed against always-on, see [CLOSED_LOOP.md](research/2026-11-27_wrapup/CLOSED_LOOP.md). The next step would be to close the gap in brake-and-cut-in scenes.

Eshan Chawla built the second contribution, a value-of-information selector that needs no training. It was 0.076 to 0.098 below the learned selector, see [docs/voi_selector.md](docs/voi_selector.md). Who built what is in [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

---

## Development

```sh
python -m pytest tests/test_scenarios.py
```

Run the suite one file at a time, because the whole of it takes over 5 minutes.

## Layout

- `cassvla/`: scenario types, planning, oracle and tools.
- `scripts/`: sweeps, datasets, evaluation and the closed-loop harness.
- `paper/`: source of the IEEE report.
- `research/`: dated work folders with pre-registrations and results.
- `tests/`: checks for scenarios, oracle and tools.

## License

MIT, see [LICENSE](LICENSE).
