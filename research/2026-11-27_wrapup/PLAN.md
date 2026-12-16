# Wrap-up plan: Max's items 1-13

Written 2026-11-27 on `main` at `ffbcebc`. Nothing in this plan runs until the owner approves it. It
takes Max's 13 action items from the professor's feedback and the joint repo to done. Eshan's items are
out of scope; where an item is shared, this plan produces only Max's part plus a note Max can send him.

## Starting state (checked 2026-11-27)

- `main` holds both contributions. `out/` holds Max's data and results (`out/v4_eval/final_geom.json`,
  `final_vlm.json` with `curve` and `unsafe_curve` per method). Eshan's `out/voi_eval` is only on his Mac.
- No `.venv` exists in the checkout, so nothing in the project imports yet. `scripts/setup.sh` rebuilds it.
- Not installed: LaTeX (`latexmk`, `pdflatex`, IEEEtran), `rsvg-convert`/Inkscape, Chromium/Chrome, LibreOffice.
- No trained selector is saved. `research/2026-11-19_learned_selector/run2/experiments/exp2.py` and `final.py`
  retrain from `out/` in each run.
- The machine has 14 cores and 8 GB of RAM, with about 3.3 GB available at check time. Sweeps use about 230 MB per process.
- Untracked: `deliverables/deck/build_story.py`, `story_to_html.py`, `deck_story.pptx/pdf`, a 25-slide
  Max-only "story" deck (17 main + backups) made on 2026-11-23. The joint deck does not use it.
- The harm-rate fix (item 8) is in `deliverables/report/report.tmpl.md:226`; `SOURCES.md` already says 0.0133.

## Rules every agent follows

- No commit, push or PR (R-10). The manager prints the commit commands at the end, in U-01 style.
- Any change to a README, `CONTRIBUTIONS.md`, `.agents/skills/doc/` (SEEDS, RUNNING, DECISIONS) goes through the
  `xewe_doc` skill (R-11).
- No HPC jobs. Everything runs on this machine (decision D4).
- At most one heavy job at a time (closed-loop run, VLM controls, test suite), because of the 8 GB of RAM. Use
  `OMP_NUM_THREADS=1` and at most 8 processes.
- Seeds 1260-1359 are opened exactly once, for the pre-registered closed-loop run. Development and smoke tests use
  train-split seeds (100-399 train split) only.
- Every number written into the report, deck or README is read from a result file, never copied by hand.
- Each agent writes only the files listed for its task, so parallel agents never touch the same file.

## Decisions the owner approves with this plan

| ID | Decision | Recommended |
|---|---|---|
| D1 | Rebuild `.venv` with `scripts/setup.sh` (downloads wheels from the internet) | yes |
| D2 | LaTeX: install `tectonic` (one binary, user space, fetches TeX packages on first build) vs. Max builds on Overleaf | tectonic in `~/.local/bin` |
| D3 | PDF helpers: `cairosvg` into `.venv` for SVG→PDF; Playwright Chromium in user space for the report PDF; deck PDF skipped here (`--no-pdf`), built on Eshan's Mac or by Max | yes |
| D4 | Closed loop: geometry-only `signed` (no VLM in the loop), run locally, not on HPC | yes |
| D5 | Closed-loop policies: `signed` at 0.6 calls/decision, always-on (3 calls), plus a no-tool reference (cheap, shows the floor) | all three |
| D6 | Deck to cut (item 7): the joint deck built from `deliverables/deck/deck.pptx`, keeping Max's sections of the 13-slide outline in `docs/final_presentation_slides.md` (slides 1-2, 5-7, 12) and moving the rest to backup. The story deck stays untouched. | joint deck |
| D7 | Create the IEEEtran skeleton `paper/main.tex` + `paper/sections/` now (none exists), with Eshan's sections as stubs | yes, and tell Eshan |

## Phases

### Phase 0: environment (blocks everything that runs Python)

- Rebuild `.venv` (D1), install `cairosvg`, `python-pptx`, Playwright Chromium (D3) and tectonic (D2).
- Run the test suite file by file in the background (it takes over 5 minutes) and record pass/fail.
- Done when `import metadrive, cassvla` works, and the test results are written to `research/2026-11-27_wrapup/ENV.md`.

### Phase 1: quick fixes for the talk (Dec 1/3 deadline)

- **Item 8.** Change 0.0117 to 0.0133 in `report.tmpl.md` 6.4 (quoting the budget, as `SOURCES.md` does), rebuild
  Max's report, then rebuild the joint report with `docs/final/build_joint_report.py`. Run
  `tests/test_joint_deliverables.py`.
- **Item 7.** Move Max's slides beyond the outline into backup in Max's deck source (`slides.py` / `build_pptx.py`),
  rebuild `deck.pptx`, then `build_joint_deck.py --no-pdf`. Main deck target: about 13 slides. List every slide moved in
  `research/2026-11-27_wrapup/DECK_CUT.md`, so Max can undo any single move. `test_joint_deliverables.py` must still pass.
- **Items 2, 3 (slides part).** One sentence on slide 1-2 that the tool-choice task is our own budgeted-query setup over
  simulated tools. One "online vs offline" strip on the setup slide: selector in the loop; 9B features cached offline;
  3B VLM a standalone study. These go into the same deck edit as item 7.

### Phase 2: numbers that need no new runs

- **Item 4.** Matched-budget unsafe table for the C1 final (1060-1159): for each method in `final_geom.json` and
  `final_vlm.json`, the unsafe rate at budgets 0.1, 0.3, 0.6, 1.0 with paired seed-bootstrap CIs against always-on.
  A script `research/2026-11-27_wrapup/matched_unsafe.py` writes `out/v6_wrapup/matched_unsafe.json` and a Markdown table.
- **Item 6.** `research/2026-11-27_wrapup/HYPOTHESES_MAX.md`: every pre-registered hypothesis of Max's two finals
  (H1-H3, S1, S4 from `PREREG.md`; P1-P4, Q1 from `PREREG2.md`) with rule, seeds, verdict and source key. This is the
  input to the shared table that Eshan builds.
- **Item 5.** One Limitations paragraph on the build-2 rerun, citing `docs/voi_selector.md` for the numbers
  (0.495 / 0.435 / 0.364) and `research/2026-11-20_voi_selector/DATA.md` for the 0.010-0.016 gap. It goes into the LaTeX section in Phase 4.

### Phase 3: closed-loop check (item 1, critical path)

1. **Design and harness.** `scripts/closed_loop.py`, which reuses `Oracle._prefix`, `candidates`, `tools`, `ranker`,
   `control.Tracker` and the feature code. Per episode: the hazard-blind cruise prefix as in the sweep; then every
   1 s: generate candidates, build the base observation, the policy picks the tools, merge, rank, then track the chosen
   candidate for 1 s. The episode ends at a collision, red-light violation, off-road event, the route's end or the time limit. Log per decision the
   calls, the chosen candidate and the oracle-unsafe label where cheap, and per episode the outcome and progress.
2. **Budget rule.** `signed` calls when its predicted signed gain is above a threshold. The threshold is set on the
   training data to give 0.6 calls per decision in the open-loop setting, then frozen. The closed-loop call rate is reported as
   measured, not tuned.
3. **Smoke test** on 10 train-split seeds per family: no crashes, the tracker follows candidates, the outcomes look sane;
   measure seconds per episode and peak memory, and give the time estimate for the full run.
4. **Pre-registration.** `research/2026-11-27_wrapup/PREREG4.md`, written before seeds 1260-1359 are first run.
   Primary: collision rate per episode of `signed@0.6` minus always-on at each noise level, 95% seed bootstrap;
   non-inferiority margin stated in advance (proposed: +0.02 absolute). Secondary: any safety event (collision,
   red light, off-road), route progress, calls per decision. Record 1260-1359 in `SEEDS.md` via `xewe_doc`.
5. **Run once** on seeds 1260-1359, 3 noise levels, 3 policies (D5): about 900 episodes. Estimate 2-4 h on 8 processes
   (unverified until the smoke test measures it). Output to `out/v6_closed/`.
6. **Analysis.** `research/2026-11-27_wrapup/CLOSED_LOOP.md`: the verdict against PREREG4, a table, one figure as a vector PDF
   in `paper/figures/closed_loop.pdf`. A negative or mixed result is reported as it is.

### Phase 4: report (Dec 15)

- **Item 9.** Create `paper/main.tex`, `paper/sections/*.tex`, `paper/refs.bib`, `paper/Makefile` (D7). Port Max's
  sections from `docs/final_report_draft.md` and the joint report: I, II, III-A to C, IV-B, V-B, V-D. Eshan's
  sections are stubs with a pointer to his drafts.
- **Item 2.** The Introduction states that the task is our budgeted-query setup over simulated tools, not an industry pipeline.
- **Item 3.** Fig. 1 in TikZ (`paper/figures/architecture.tex`), from `f0_pipeline.svg`, with an online/offline
  boundary: selector + simulated tools + ranker inside; 9B features (cached) and the 3B study outside.
- **Item 10.** Convert Max's figures `f0`-`f7` from SVG to PDF into `paper/figures/` with cairosvg; check that no raster images
  remain (`pdfimages` if available, otherwise an equivalent check in PyMuPDF).
- **Item 11.** `paper/refs.bib` from `research/2026-11-06_cass_vla_sota/references.bib`, with the draft's minimum set;
  flag any entry that is missing.
- Fold in items 1, 4 and 5: closed-loop subsection, matched-budget table, build-2 paragraph in Limitations.
- Build the PDF with tectonic and check the page count (target 6-8 pages + references).

### Phase 5: repository and video (Dec 15)

- **Item 12.** Through `xewe_doc`: a README rewrite from `run2/README_DRAFT.md` with the links and the
  reproduction chain for Max's part, and Max's half of `CONTRIBUTIONS.md`. A 2-minute video script with shot list in
  `research/2026-11-27_wrapup/VIDEO_SCRIPT.md`. Max records the video.
- A note to Eshan in `research/2026-11-27_wrapup/NOTE_TO_ESHAN.md`: what changed in the shared files, the
  hypothesis input, the skeleton, the deck rebuild.

### Phase 6: optional VLM controls (item 13)

- Run the shuffle, shuffle_family and family controls on the `signed` model with the cached 9B features
  (`out/vlm_main`, `vlm_extra`, `vlm_v3`), one at a time and never while Phase 3 is running. `eval_vlm.py` trains the
  frozen MLP, so it needs a `signed` option or a wrapper. Estimate 1-2 h CPU. Output `out/v6_wrapup/vlm_controls_signed.json`
  and a short note. Report only; this is exploratory.

### Phase 7: audit and handoff

- An auditor agent checks every new number in the report, deck, README and notes against its source file, and
  that every test passes.
- The manager prints the commit commands, then writes a handoff via `xewe_handoff write`.

## Risks

- The closed-loop harness may show that the tracker or the 1 s replanning causes failures that none of the policies
  are responsible for. The smoke test catches this before any seed from 1260 up is used, and the fix goes into the harness, not the result.
- Calls per decision may drift from 0.6 in closed loop because the states differ from the sweep. It is reported as measured.
- tectonic may not resolve IEEEtran offline. Fallback: Max builds on Overleaf from the same `paper/` folder.
- The deck cut changes Max's published slides, which `test_joint_deliverables.py` guards. If the test needs
  updating, that change is listed for the owner, not made silently.

## Subagent schedule

All agents run on Sonnet. "Effort" is the reasoning effort the agent is given. Times are wall-clock estimates and are
unverified until Phase 0 and the smoke test measure them. The manager (the main session) reviews at each gate and
does not do the agents' work.

| Wave | Agent | Items | Task | Effort | Est. time | Depends on | Gate |
|---|---|---|---|---|---|---|---|
| 0 | S0 env | — | Phase 0: venv, tools, test baseline | low | 30-45 min | approval | tests recorded in `ENV.md` |
| 1 | S1 report-fix | 8 | harm-rate fix, rebuild both reports | low | 15-20 min | S0 | `test_joint_deliverables.py` passes |
| 1 | S2 deck | 7, 2, 3 (slides) | cut to about 13 main slides, setup sentence, online/offline strip, rebuild | medium | 1-1.5 h | S0 | `DECK_CUT.md` + test passes |
| 1 | S3 numbers | 4, 6, 5 | matched-budget unsafe table, hypothesis list, build-2 paragraph | medium | 45-60 min | S0 | the manager spot-checks 3 numbers |
| 1 | S4 harness | 1 | `closed_loop.py`, budget threshold, smoke test, time estimate | high | 3-5 h | S0 | manager review of the code and smoke outcomes |
| 2 | S5 prereg | 1 | `PREREG4.md`, `SEEDS.md` entry via `xewe_doc` | medium | 30 min | S4 | manager approves before any 1260+ seed runs |
| 2 | S7 paper | 9, 11, 2, 5 | IEEEtran skeleton, port Max's sections, refs, first tectonic build | medium | 2-3 h | S0, S3 | PDF builds |
| 2 | S8 figures | 10, 3 | SVG→PDF, TikZ Fig. 1 with the online/offline boundary | medium | 1-1.5 h | S0 | no raster plots |
| 3 | S6 closed-loop run | 1 | run seeds 1260-1359 once, analyse, figure | medium | 2-4 h compute + 30 min | S5 | verdict against PREREG4 |
| 4 | S10 VLM controls | 13 | controls on `signed`, one at a time | medium | 1.5-2.5 h | S6 finished (RAM) | exploratory note |
| 4 | S11 fold-in | 1, 4 | closed-loop + matched-budget into paper and one slide, rebuild | medium | 45 min | S2, S6, S7 | PDF and deck rebuild |
| 4 | S9 repo | 12 | README, Max's `CONTRIBUTIONS.md`, video script, note to Eshan | medium | 1.5 h | S6, S7 | `xewe_doc` checks |
| 5 | S12 audit | all | every new number against its source; full test suite | high | 1 h | all | findings fixed or listed |

Runs at the same time: wave 1 is S1-S4 together (disjoint files; only S4 is CPU-heavy). Wave 2 is S5, S7 and S8. S6 runs alone
on the CPU; S7 and S8 may continue next to it because they are light. Estimated total: about 12-16 h of wall clock, most of it
S4 and S6. 13 agents, above the session's guideline of about 10, because each item set is kept to disjoint files.
