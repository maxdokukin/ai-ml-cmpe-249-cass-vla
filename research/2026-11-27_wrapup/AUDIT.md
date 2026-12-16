# Audit of the wrap-up (S12)

Audited 2026-11-28, read-only. Only this file was written. The paper was built in a scratch copy, so `paper/main.pdf` is unchanged. No git writes.

## Result in short

No blockers. Pre-registration integrity holds and every closed-loop number in the notes, paper tables, README, video script and deck matches the JSON. Failures are not softened anywhere I found. Majors are stale text that contradicts the finished run, and one uncommitted freeze.

## What was checked and passed

- Script hashes: `scripts/closed_loop.py` 0c1198d7...b548 and `scripts/closed_loop_analysis.py` 8295a628...0444 equal PREREG4, the current files and `git show 11de91e:<path>`. `git diff --stat 11de91e HEAD -- cassvla scripts tests` is empty.
- Selector: `models.npz` e61f3740..., `thresholds.json` fe75f2a8..., both match `MANIFEST.json`; combined 0af5fdc5...a9cbf7da equals PREREG4, `run_summary_1795862408.json` (`selector_sha256`, `final_guard`) and the lock file. `final_guard.closed_loop_sha256` equals the frozen hash. Guard passed 8 checks including `lock_written`.
- Run args in `run_summary`: `--out out/v6_closed/final --start-seed 1260 --seeds 200 --procs 56 --chunk 1 --final-run`, default levels, policies, families, no `--selector-dir`, no oracle labels. Only `--procs/--chunk` differ from the PREREG4 command, which PREREG4 says is not a deviation.
- Seeds 1260-1459 used once: only one run_summary has them (final). Dev, smoke, smoke_oracle and calibration outputs and `seed_sets.json` contain seeds 101-397 only. Final output has 1200 chunk files, 10,800 rows, exactly 1260..1459, 1,200 rows per policy and level. SEEDS.md row matches the ledger text in PREREG4 (frozen date, hash prefix, 1460 up).
- `git diff c7bb64d -- PREREG4.md`: the only edits are the header paragraph, the two script hashes, the freeze date and the freeze wording in the SEEDS row. Within the stated limit.
- Re-ran `closed_loop_analysis.py out/v6_closed/final --l5-margin 2.5 --json-out <scratch>/a.json`: JSON identical to the saved `closed_loop_analysis.json` (dict equality), printed text identical.
- CLOSED_LOOP.md: every table value checked against the JSON and `summary.json` (H1, E1, S1-S4, D1 18 cells, D2, D3, exclusions, end reasons, call rates). All match. Run facts match the Slurm log (node c4, 247.1 s, 180.2 MB, 02:35:59 start, exit 0).
- MATCHED_UNSAFE.md: all 48 same-budget rows match `out/v6_wrapup/matched_unsafe.json` (diff and CI, within 0.001). Summary claims hold: all 12 margin cells below 0, 11 of 12 signed-vs-scene at or below 0 (only high noise, budget 0.1, +0.0115), signed-vs-frozen at high 0.1 is +0.0091.
- HYPOTHESES_MAX.md: H1, H2, H3 (including always-on accuracy 0.5841/0.4860/0.3586 and unsafe 0.4936), S1, S4, P1-P4, Q1 match `triggers_final.json`, `s4_signed.json`, `final_geom.json`, `final_vlm.json`.
- VLM_CONTROLS.md matches `vlm_controls_signed.json` (all CIs, reproduction ok, the "+0.008, +0.006, +0.004" remainder arithmetic).
- Item 8: `final_geom.json` `results["final/mid"]["signed"]["harm"]` = {0.1: 0.002, 0.2: 0.0084, 0.3: 0.0133, 0.5: 0.0117}; max 0.0133 at 0.3; `report.tmpl.md:226`, `report.md` and `report.html` carry "0.0133 (at budget 0.3)"; no "at most 0.0117" remains.
- LIMITATIONS_BUILD2.md numbers match `docs/voi_selector.md` and `DATA.md`.
- Paper: the scratch `make -B` builds (tectonic), 8 pages, no undefined references; 17 TODO markers remain (Eshan's stubs, expected). The committed `paper/main.pdf` also contains the closed-loop section. `paper/tables/closed_loop.tex` and the 18 `\numCl*` macros match the JSON; `gen_tables.py` asserts the verdicts (S1, S3 fail, S4 fails at low only). All 79 macros in `PAPER_NUMBERS.md` equal `numbers.tex`.
- Softening: none. README, paper IV-G, discussion, intro, conclusion TODO, deck slides 8, 9 and the summary, video script and NOTE_TO_ESHAN all state "less than no tools, more than always-on", S1 and S3 fail, S4 fails at low noise only, and the paper's conclusion TODO forbids "as safe as always-on in closed loop". Deck slide 8 reads numbers from the JSON in `slides.py` with asserts. No "as safe as always-on" claim for closed loop found.
- Hygiene: no AI attribution, tokens or keys in the audited files (grep). No `.env`, key or pem file was opened. Nothing in the notes says anything was written to `/data/cmpe295-suresh`; HARNESS.md and the lock file use only `cmpe249-fa26`.

## Tests

`pytest -q` with the given env: 132 passed, 3 skipped, 1 failed, 4 errors in 6 min 10 s. The failure and all 4 errors are `tests/test_frames.py` ("Could not open window", no display), as expected. The 3 skips are `test_joint_deliverables.py` (needs Eshan's `out/voi_eval`). Nothing else fails. The new closed-loop tests (`test_closed_loop.py`, `test_closed_loop_analysis.py`) pass.

## Findings

| Severity | file:line | Finding | Evidence |
|---|---|---|---|
| major | `CONTRIBUTIONS.md:14` | Says "The closed-loop result is pending." The result exists. | CLOSED_LOOP.md; README Status and NOTE_TO_ESHAN already report it. File was not in S11b's list and is unchanged since c7bb64d. |
| major | `CONTRIBUTIONS.md:11` | Lists only two pre-registered finals (760-859, 1060-1159) and omits the third, the closed-loop run on 1260-1459 (PREREG4), and the closed-loop result link. | SEEDS.md row 1260-1459; CLOSED_LOOP.md. |
| major | `research/2026-11-27_wrapup/PREREG4.md` (working tree) | The frozen PREREG4 with hashes is not committed. HEAD (c7bb64d, 02:34:01) holds the `TBD-FREEZE` version; the freeze edit was made at 02:34:32 and the run started 02:35:59. The freeze exists only in the working tree, as does the SEEDS.md row. | `git status`: ` M PREREG4.md`, ` M SEEDS.md`; `git diff c7bb64d` shows the hashes. Commit both before anything else changes them. |
| minor | `PREREG4.md:3`, `:110`, `:323` | Stale pre-freeze wording left in the frozen file: "Until then no seed from 1260 up may be run", "Both script files are expected to change before the freeze", ledger section "Not applied yet". All three are now false. Does not affect results. | Lines read as written; ledger applied at SEEDS.md. If the freeze rule is strict, record this in the deviation log rather than editing the text. |
| minor | `PREREG4.md:305` vs `PLAN.md:25,40` | PREREG4 runs on the cluster; PLAN D4 says local, no HPC. PLAN is stale (known). | See list below. |
| minor | `run_summary_1795862408.json` | Records only the `closed_loop.py` hash; the analysis script hash is not recorded in the run output. CLOSED_LOOP.md says it matched locally before the analysis, which I confirmed now (file equals 8295a628...). | `final_guard` has `closed_loop_sha256` only; `git: ""`. |
| minor | `out/v6_closed/final/FINAL_RUN.lock` | Contains the course-folder path with the student ID (`/fs/atipa/data/cmpe249-fa26/students/017025164/...`). `out/` is not in git, so no leak. The same ID is already in committed `HARNESS.md:207,237,238`, `.agents/skills/doc/references/HPC.md` and `scripts/hpc/*.sbatch`, so this is existing practice, not new. | grep. |
| minor | `HYPOTHESES_MAX.md` (H3 row) | Source key `.always_on` is wrong: always-on is the sibling `results["final/<lv>"].always_on` (acc, unsafe) and `h3_always_on.<method>.always_on_unsafe`. Numbers are right. | `triggers_final.json` structure. |
| minor | `research/2026-11-27_wrapup/vlm_controls_signed.py:13`, `make_figures_pdf.py:8` | Hard-coded `/home/user/CASS-VLA` path. | grep. |
| minor | `README.md:69-75` | The closed-loop section shows only the dev command; the final-run command (`--start-seed 1260 --seeds 200 --final-run`) and where the result lives are not in the reproduction text. The Status paragraph does link CLOSED_LOOP.md. | README read. |
| minor | `VIDEO_SCRIPT.md:1` | Script is about 2:44; PLAN item 12 asked for 2 minutes. The file says how to cut to 2:00. | Time table. |
| minor | deck `slides.py:26` (slide 2 title), slide 7 headline | Slide 2 title "cheaper perception checks, without losing safety" and the headline slide say "safer", which in the open-loop sense means the oracle unsafe label. Next to slide 8 (signed collides more than always-on) a viewer may read it as a safety claim. Slide 9 does say unsafe is a label. Consider "without losing accuracy". The backup row "P4: non-inferior to always-on" (`slides.py:99`) is open-loop and labelled as P4 only. | Deck PDF text. |
| minor | `NOTE_TO_ESHAN.md` | Joint-deck patch and the "15 main, 22 backup" figures are unverified (Eshan's `out/voi_eval` missing); the note says so. Not testable here. | Note text. |

## Where PLAN.md differs from what happened (known stale)

- Seeds: PLAN says 1260-1359 (100 seeds), about 900 episodes; actual is 1260-1459 (200 seeds), 8,400 simulated episodes, 10,800 rows.
- Where it runs: PLAN D4 and the rules say local, no HPC; the dev and final runs were on the SJSU cluster (cpuqs, jobs 174610 and 174866).
- Primary hypothesis: PLAN has `signed` minus always-on non-inferiority (+0.02) as primary; PREREG4 makes H1 (signed vs none) primary, E1 an estimate, and keeps +0.02 as secondary S1.
- Run time: PLAN 2-4 h on 8 processes; actual 4 min 7 s pool wall (4:11 Elapsed) on 56 processes.
- PLAN lists `paper/figures/closed_loop.pdf` as the closed-loop figure; there is none. The paper has Table VI instead.
- Deck: PLAN target about 13 main slides for the joint deck; Max's deck now has 9 main + 21 backup (30), and the joint deck is expected to have 15 main + 22 backup after Eshan's rebuild.
- Item 4 wording: PLAN asks for unsafe rates against always-on at budgets 0.1, 0.3, 0.6, 1.0; MATCHED_UNSAFE.md has those and also the pairwise same-budget comparisons.

## Coverage of PLAN items 1-13

PLAN.md does not number the items; the numbering below follows the phase text ("Item N").

| Item | What | Status | Shown by |
|---|---|---|---|
| 1 | Closed-loop check | done (no figure PDF) | `scripts/closed_loop.py`, `PREREG4.md`, `CLOSED_LOOP.md`, `out/v6_closed/final`; paper IV-G and Table VI |
| 2 | Task is our own budgeted-query setup over simulated tools | done | deck slide 2 text, paper intro (PAPER.md, DECK_CUT.md) |
| 3 | Online/offline boundary, Fig. 1 | done | `paper/figures/architecture.tex`, deck slide 3 strip |
| 4 | Matched-budget unsafe table | done | `MATCHED_UNSAFE.md`, `matched_unsafe.py`, `out/v6_wrapup/matched_unsafe.json`, `paper/tables/matched_unsafe.tex` |
| 5 | Build-2 limitations paragraph | done | `LIMITATIONS_BUILD2.md`; in paper discussion (not separately re-read) |
| 6 | Hypothesis table input | done | `HYPOTHESES_MAX.md`, `paper/tables/hypotheses_max.tex` |
| 7 | Deck cut | done, joint build unverified | `DECK_CUT.md`, `deck/slides.py`, `deck.pptx`; `test_joint_deliverables` skipped |
| 8 | Harm-rate fix | done, joint report rebuild unverified | `S1_REPORT_FIX.md`, `report.tmpl.md:226`, `report.md`, `.html`, `.pdf` |
| 9 | IEEEtran skeleton | done (builds, 8 pages, Eshan's stubs open) | `paper/main.tex`, `paper/sections/`, `paper/Makefile` |
| 10 | Figures as vector PDF | done | `paper/figures/f0-f7*.pdf`, `FIGURES.md` (0 raster images per the note; not re-checked) |
| 11 | refs.bib | done, with two noted gaps (mlx-vlm, Qwen3.5-9B card) | `paper/refs.bib`, `PAPER.md` |
| 12 | README, CONTRIBUTIONS, video script, note to Eshan | partial | README, VIDEO_SCRIPT.md, NOTE_TO_ESHAN.md done; CONTRIBUTIONS.md is stale (see findings) and the video script is 2:44 |
| 13 | VLM controls on signed | done | `VLM_CONTROLS.md`, `vlm_controls_signed.py`, `out/v6_wrapup/vlm_controls_signed.json` |

## Not verified

- Slurm accounting values (sacct Elapsed, TotalCPU, MaxRSS) in CLOSED_LOOP.md: only the harness-side numbers in the Slurm log were checked.
- Joint deck, joint report and `test_joint_deliverables.py`: need Eshan's `out/voi_eval`.
- Rendering of the deck and the paper beyond text extraction; raster-image check of the figures was not repeated.
- `.agents/RUNNING.md` and `DECISIONS.md` have no closed-loop entry; I did not check whether the project expects one.
