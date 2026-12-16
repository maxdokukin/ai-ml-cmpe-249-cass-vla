# Note to Eshan

Max's side is done, including the closed-loop result. This is what you need to know and do.

## What changed on Max's side

- **Deck.** Max's deck was retold as one argument (question, setup, method, open-loop result, closed-loop result, limits) and now has 8 main slides (title included) and 28 backups, with less text and a figure on each result slide. Baselines moved to backup, so your "Setup" slide is the only slide of the old background pair that stays main. The list is in `research/2026-11-27_wrapup/DECK_CUT.md`.
- **Report.** One number in section 6.4 changed from 0.0117 to 0.0133 (the harm maximum at budget 0.3). Max's `report.md`, `report.html` and `report.pdf` were rebuilt.
- **Paper.** `paper/` is new: an IEEEtran skeleton that builds with `cd paper && make` (needs `tectonic`), Max's sections ported, tables generated from the result files, and the figures as PDFs.
- **Closed loop (result in).** Pre-registered run on 200 fresh seeds (1260-1459), numbers in `CLOSED_LOOP.md`. H1 passes: `signed` collides less than no tools (-0.237, -0.201, -0.180 at low, mid, high). It collides more than `always_on` (+0.073, +0.082, +0.048) at about 0.2 of its tool calls, mostly in `lead_brake_cutin`. S1 and S3 fail, S2 passes, S4 fails at low noise only. The paper has this as Section IV-G with a table, and the Limitations text is updated. Your abstract and conclusion must say it plainly: lower collision than no tools, higher than always-on, not "as safe as always-on". The joint report does not have it yet, so add it there too.
- **Docs.** The root `README.md` was rewritten, and `CONTRIBUTIONS.md` is new, with Max's half only.

## Patch for `docs/final/build_joint_deck.py`

The joint deck fails as it stands, because Max's moved slides no longer exist as main slides (`Max's deck changed; slides not found`). Replace the block from `MAX_KEYS = [` up to, but not including, `SUBTITLE_OLD = ` with:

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

That gives 14 main slides and 29 backups (the old block had 15 and 22; the `baselines` key is gone, and Max's baselines slide is picked up as a backup). Max's dry run with your slide functions stubbed out passed the test logic, so the real build is unverified. The `conclusion` text still says "Max's slides 9 and 17", which are now the headline slide and the backup summary. You may fix that, but the build does not need it. If the 10-minute talk runs long, move "Setup" to backup by removing its key in the same block.

## Rebuild on your Mac

The joint deck, the joint report and `tests/test_joint_deliverables.py` all read your `out/voi_eval`, which exists only on your Mac. Max's machine skips the test, so none of this is verified for real.

```sh
.venv/bin/python docs/final/build_joint_deck.py --no-pdf
.venv/bin/python docs/final/build_joint_report.py --no-pdf
.venv/bin/python -m pytest tests/test_joint_deliverables.py
```

The joint deck PDF needs LibreOffice, and the joint report PDF needs Chrome. After the rebuild, `docs/final/README.md` still says 23 main slides and 16 backups. It should say 14 and 29.

## Waiting for you in the paper

- Stub sections: abstract, III-D, III-E, IV-A text, IV-C, the VoI ablation table, IV-E, IV-F, V-A, V-C and VI. Contributions 3 and 4 in the Introduction are the draft's wording, so check them. In Related Work, the VoI sentences and the driving VLM/VLA paragraph are TODO.
- Hypothesis table: Max's rows are in (H1-H3, S1, S4, P1-P4, Q1, from `HYPOTHESES_MAX.md`). Rows V1-V4 are yours to fill.
- The video link in `main.tex` is a TODO.
- `grep -rn 'TODO{' paper/` lists everything, and the TODOs show in red in the PDF. The paper is 8 pages including references with your stubs empty (the closed-loop subsection added about one page), so watch the length.
- Not added to `refs.bib`, because Max could not verify them: mlx-vlm and the Qwen3.5-9B model card.

## Q1 softening, which affects your VLM story

Max ran the shuffle and family controls on the signed selector (`VLM_CONTROLS.md`, exploratory, seeds 1060-1159). Shuffling the features across rows removes the whole gain, so the gain needs features that match their rows. But a family one-hot alone gives about half of it (+0.009 of +0.016 at low noise, +0.005 of +0.012 at mid, +0.006 of +0.010 at high), with intervals above 0. So part of Q1's gain is scene-family information that the geometry features lack, and the image-specific part is smaller and weakest at high noise. Max has no interval for real minus family. Please write the 9B-feature claim as "a small gain, about half of it beyond family identity", and keep it away from any statement that images carry the gain.

## Two numbers to keep apart

The learned selector's numbers come from Max's build and seeds 1060-1159. The VoI comparison comes from your build and seeds 1160-1259. `LIMITATIONS_BUILD2.md` has the paragraph that says so. Do not compare absolute accuracies across the two builds.
