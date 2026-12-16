# Joint final deliverables

| File | What it is |
|---|---|
| `deck/joint_deck.pptx`, `deck/joint_deck.pdf` | Final talk: 23 main slides and 16 backups, with the speaker for each slide in the notes |
| `deck/SOURCES.md` | Speaker, section and number sources for every slide |
| `report/report.md`, `report/report.html`, `report/report.pdf` | Joint final report (Sections 1-6 and 8-9 are Max's, Section 7 is Contribution 2) |
| `figures/` | PNG renders of `paper/figures/*.pdf` and the pedestrian frame used by the VLM slide |
| `build_joint_deck.py`, `build_joint_report.py` | Build scripts |

## How Max's work is kept intact

Max's result files (`out/v4_eval`, `out/v3_eval`) exist only on his machine. If his numbers were rebuilt from the data
regenerated on the Mac, they would shift by the 0.010-0.016 reproduction gap (`research/2026-11-20_voi_selector/DATA.md`).
So both builds start from his published files and only add to them:

- **Deck.** The deck is his `deliverables/deck/deck.pptx`, with every slide and number unchanged. The only edit to his
  slides is the title-slide subtitle, which now names both contributions. Contribution 2, the conclusion and Eshan's
  backups are drawn with his own `build_pptx.py` renderer and `common.py` helpers, which are executed from his folder, not
  copied.
- **Report.** The report is his `deliverables/report/report.md`, word for word. Section 7, one abstract paragraph and one
  contributions paragraph are added, along with a related-work paragraph, Contribution 2 limits and next steps placed
  after his lists, and Appendices B and C. His Limitations and Next steps become Sections 8 and 9.
- **Fairness tests.** `tests/test_joint_deliverables.py` fails if any of his slide text or report paragraphs goes
  missing.

If Max updates his deck or report, rebuild. The deck needs `python-pptx` (`uv pip install --python .venv/bin/python python-pptx`):

```bash
.venv/bin/python docs/final/build_joint_deck.py      # needs LibreOffice for the PDF (--no-pdf to skip)
.venv/bin/python docs/final/build_joint_report.py    # needs Google Chrome for the PDF (--no-pdf to skip)
```

Each Contribution 2 number is read from `out/voi_eval`, `out/vlm_yesno` and `out/vlm_probe` at build time. Once
`out/voi_eval/final_v4_addendum.json` exists, the V4 addendum (VoI plus the VLM prior on the final seeds, exploratory)
appears on the VLM slide and in Section 7.6 automatically.

## Status

The IEEE paper in `paper/` (`paper/main.pdf`) is the final report. This joint report and deck were built for the talk
and predate the closed-loop run (`research/2026-11-27_wrapup/CLOSED_LOOP.md`), so their statement that nothing was run
closed loop is out of date; the paper has the closed-loop result. `build_joint_deck.py` now follows Max's reworked deck
(14 main slides, with his moved slides as backups); the committed `deck/joint_deck.*` files are from the earlier
23-slide build and were not rebuilt.
