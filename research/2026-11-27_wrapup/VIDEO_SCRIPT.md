# Video script: Max's part (about 1:49)

Narration for the 8 main slides of Max's deck (`research/2026-11-19_learned_selector/deliverables/deck/`, order taken from `slides.py`). Pace is 2.2 words a second, and the script has 241 words. Times are the word counts divided by 2.2, rounded per slide, so the total reads 1:49; that is within the 2:00 target. The numbers match slides 5 to 7 and `HYPOTHESES_MAX.md`, `CLOSED_LOOP.md` and `VLM_CONTROLS.md`. Max records this; Eshan's part is separate.

| # | Slide | Time | Cumulative |
|---|---|---|---|
| 1 | Title | 0:09 | 0:09 |
| 2 | The question | 0:15 | 0:24 |
| 3 | Setup | 0:11 | 0:35 |
| 4 | Method | 0:17 | 0:52 |
| 5 | Open-loop headline | 0:16 | 1:08 |
| 6 | Open-loop hypotheses | 0:11 | 1:19 |
| 7 | Closed-loop result | 0:19 | 1:38 |
| 8 | Limits and next step | 0:11 | 1:49 |

## 1. Title (0:09)

"Which perception tool should a driving planner call, and when? I'm Max Dokukin, and this is my half of CASS-VLA."

## 2. The question (0:15)

"Calling every perception tool at every decision is expensive. Can a planner call only the one tool that matters? This is our own budgeted-query task over simulated tools, not an industry pipeline."

## 3. Setup (0:11)

"We use MetaDrive with three noisy simulated tools and up to six candidate maneuvers per decision. The budget is calls per decision. Always-on uses three."

## 4. Method (0:17)

"The signed selector predicts the gain of each tool from how the candidates differ. It is trained on gains that can be negative, so it calls the best tool only when its predicted gain is above zero."

## 5. Open-loop headline (0:16)

"At 0.6 calls per decision, one fifth of always-on's calls, signed stays within the 0.01 accuracy margin at all three noise levels. Its unsafe-label rate is also lower. That is the oracle's label, not a collision."

## 6. Open-loop hypotheses (0:11)

"On fresh seeds with the rules written first, all four pre-registered hypotheses pass. Signed beats the uncertainty trigger by about 0.09 to 0.10 in accuracy."

## 7. Closed-loop result (0:19)

"In closed loop, tools cut collisions sharply: signed against no tools is minus 0.24, minus 0.20 and minus 0.18. But signed collides 5 to 8 points more than always-on, mostly in lead brake cut-in. The non-inferiority test failed, as the pre-registration predicted."

## 8. Limits and next step (0:11)

"Next, we fix lead brake cut-in. And part of the image-feature gain is just scene-family identity. Everything here uses simulated tools in one simulator."
