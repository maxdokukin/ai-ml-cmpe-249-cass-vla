# Deck cut and retelling, Max's slides

Edited: `research/2026-11-19_learned_selector/deliverables/deck/` (`slides.py`, `build_pptx.py`, rebuilt `deck.html`, `deck.pptx`, `deck.pdf`, `SOURCES.md`), plus the new figure files in `deliverables/figures/`. The story files were not touched. Nothing is committed.

The first cut (professor items 2 and 3, 2026-11-27) made 9 main slides. On 2026-11-28 the deck was retold as one argument, with each title a claim, at most three short bullets per main slide, and a figure on each result slide. Detail moved into the speaker notes (the notes start with the `Sources:` line, then the talk notes). `build_pptx.py` now writes both into the notes.

## Main slides (8 including the title)

| # | Title | Figure |
|---|---|---|
| 1 | Title | none |
| 2 | The question: can a planner call only the one perception tool that matters? | none |
| 3 | Setup: three noisy tools, up to six candidate maneuvers, a call budget | none |
| 4 | Method: the signed selector picks a tool from how the candidates differ | `f0_pipeline` |
| 5 | At 0.6 calls per decision, signed is within the accuracy margin of always-on | `f1_pareto_mid` |
| 6 | Open loop: signed beats the baselines, and all four pre-registered hypotheses pass | `f4_hypotheses` |
| 7 | Closed loop: tools cut collisions sharply, but signed collides more than always-on | `f8_closed_loop` (new) |
| 8 | Limits: part of the VLM gain is family identity, and lead_brake_cutin is the next fix | `f8b_closed_family` (new) |

The wording rule: "safer" and "without losing safety" are gone from the main slides. Slide 5 says "unsafe-label rate ... the oracle's label in open loop, not a collision", and slide 7 never implies that signed is as safe as always-on in closed loop.

## New backups (7 more, 28 in total)

Placed first among the backups, kept in full. Old title on the right.

| New backup | Was |
|---|---|
| Backup: baselines, what the selector has to beat | main "Baselines: what the selector has to beat" |
| Backup: second final test, hypothesis table | main "Second final test: all four pre-registered hypotheses pass" (the P4 cells now say "see P4 backup") |
| Backup: at 0.6 calls, signed against always-on | main headline "At 0.6 calls per decision, signed is within the accuracy margin of always-on and safer" (reworded to "unsafe-label rate") |
| Backup: closed loop, all pre-registered tests | main "Closed loop: signed collides far less than no tools, but more than always-on" (table and test list) |
| Backup: limits in full | main "Limits: what these numbers do and do not show" |
| Backup: setup in detail | main "Setup: three tools, a few candidates, a call budget" (with the "where each part runs" strip) |
| Backup: method in detail | main "Method: pick the tool from the candidates" (flow boxes, frozen against signed) |

The old backup "accuracy against calls at mid noise" stays, although its figure is now also on slide 5, because it holds the first-reach budgets. The summary backup now says "lower unsafe-label rate" instead of "safer".

## Joint deck: patch for `docs/final/build_joint_deck.py` (Eshan's file, not edited)

`MAX_KEYS` selects Max's main slides by title prefix, so it must change. Replace the block from `MAX_KEYS = [` up to (not including) `SUBTITLE_OLD = ` with:

```python
MAX_KEYS = [("problem", "The question:"), ("setup", "Setup:"), ("method", "Method:"), ("headline", "At 0.6 calls"),
            ("res2", "Open loop:"), ("closed", "Closed loop:"), ("limits", "Limits:")]
ORDER = [("title", "Max"), ("problem", "Max"),
         ("setup", "Eshan"),
         ("method", "Max"), ("headline", "Max"), ("res2", "Max"), ("closed", "Max"),
         ("c2_method", "Eshan"), ("c2_result", "Eshan"), ("c2_curve", "Eshan"), ("c2_why", "Eshan"), ("c2_vlm", "Eshan"),
         ("limits", "Max"),
         ("conclusion", "Eshan")]
SECTION = {"title": "Intro", "problem": "Intro", "setup": "Background",
           "limits": "Limitations", "conclusion": "Conclusion"}
```

Result: 14 main slides (was 15) and 29 backups (was 22): the 28 Max backups plus Eshan's one. Checked by reading only. The real build needs Eshan's `out/voi_eval` and was not run, and I did not redo the earlier dry run. Because the notes now start with `Sources:` and then the talk notes, the joint `SOURCES.md` will list the talk notes under each Max slide too. The `conclusion` text still says "Max's slides 9 and 17"; that is now the headline slide and the backup summary. `docs/final/README.md` should say 14 main slides and 29 backups. The 10-minute talk now has 14 slides; if it runs long, drop the `setup` key to move Setup to backup.

## Rebuild

With the `ENV.md` variables, in the deck folder: `build_html.py`, `build_pptx.py`, `build_sources.py`, then `make_pdf.sh`. Output: 36 pages (8 main, 28 backup). Figure: `MPLBACKEND=Agg .venv/bin/python research/2026-11-19_learned_selector/deliverables/figures/make_f8_closed_loop.py --pdf` also writes `paper/figures/f8_closed_loop.pdf` and `f8b_closed_family.pdf`.
