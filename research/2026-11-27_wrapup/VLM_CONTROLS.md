# VLM controls on the signed selector

Exploratory, on the second final (seeds 1060-1159, seen); not pre-registered.

Script: `research/2026-11-27_wrapup/vlm_controls_signed.py`. Result: `out/v6_wrapup/vlm_controls_signed.json`.
Setup: `signed_vlm` as in the Q1 run (same train rows, PCA-32 of image_mid, 3 init seeds, 4922 final rows). Only the VLM block changes.
Controls follow `scripts/eval_vlm.py`: the train block and the test block are each changed on their own, with `default_rng(len(rows))`.
`shuffle` permutes across rows, `shuffle_family` within family, `family` replaces the block by a family one-hot.

Reproduction: `signed` and `real` match `out/v4_eval/final_vlm.json` exactly (0.5001/0.4473/0.3752 and 0.5163/0.4589/0.3851).

Difference in mean accuracy over budgets to `signed`, with the paired seed-bootstrap 95% CI:

| variant | low | mid | high |
|---|---|---|---|
| signed (geometry only), mean acc | 0.5001 | 0.4473 | 0.3752 |
| real | +0.0163 [+0.0129, +0.0196] | +0.0115 [+0.0084, +0.0149] | +0.0099 [+0.0073, +0.0126] |
| shuffle | +0.0028 [-0.0002, +0.0056] | +0.0004 [-0.0019, +0.0027] | -0.0001 [-0.0016, +0.0013] |
| shuffle_family | +0.0073 [+0.0042, +0.0101] | +0.0042 [+0.0016, +0.0069] | +0.0037 [+0.0015, +0.0059] |
| family | +0.0087 [+0.0063, +0.0112] | +0.0053 [+0.0025, +0.0079] | +0.0057 [+0.0035, +0.0079] |

Reading: shuffling across rows removes the whole gain, so the gain needs features that match their rows. Family identity alone
(the family one-hot, or features shuffled within family) gives about half of it at low noise (+0.009 of +0.016) and about half
or more at mid and high (+0.005 of +0.012, +0.006 of +0.010), with CIs above 0. The rest, roughly +0.008, +0.006 and +0.004,
is left for the image content; I did not compute a CI for real minus family. So part of Q1's gain is scene-family information the geometry features
lack, and the image-specific part is smaller and weakest at high noise.

Frozen-MLP controls (`f7_vlm_controls.svg`, no CIs, val/test) show the same order: shuffle near 0, family and shuffle_family slightly positive.
