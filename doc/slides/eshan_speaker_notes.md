# Eshan's speaker notes: final talk

These notes are for the slides in `doc/slides/eshan_slides.pptx`, in the order they are presented. Each slide has a short **Say** script to read out loud, then a few **Key points** to remember if you lose your place. Your part is about 4.5 minutes.

---

## Abbreviations and terms

| Term | Meaning |
|---|---|
| **CASS-VLA** | Calibrated Active Safety Shielding for Vision-Language-Action driving planners. This is the original project name from the proposal. |
| **PlanDiscrim** | The narrowed project: choosing which perception tool a planner should call by looking at how its candidate plans differ ("plan discrimination"). Max's code calls the learned selector `plandiscrim`. |
| **VLA** | Vision-Language-Action model: a model that takes images and text and outputs actions, such as a driving plan. |
| **VLM** | Vision-Language Model: takes images and text, outputs text. We used Qwen2.5-VL-3B (on the Mac) and a 9B model (on Max's cluster). |
| **VoI** | Value of Information: how much a piece of information (a tool's answer) is expected to improve a decision. This is Contribution 2. |
| **ROI** | Region of Interest: the tool that looks closer at part of the scene and can reveal hidden objects or the light state. |
| **Depth** | The tool that measures distance and speed precisely. |
| **Collision** | The tool that checks tracked objects in front and behind for collisions. |
| **Always-on** | The baseline that calls all 3 tools on every decision (3 calls per decision). |
| **Ranker** | The fixed scoring rule that picks one candidate maneuver from what it knows. |
| **Ranker margin** | The uncertainty baseline: call a tool when the ranker's top two candidates score close together. |
| **Oracle** | Re-simulates every candidate against the true scene and labels the best one (**c\***) and which ones are unsafe. It is the ground truth for scoring. |
| **c\*** | The oracle's best candidate maneuver. |
| **Learned selector / "signed"** | Max's Contribution 1: a small MLP that predicts each tool's signed expected gain and calls only if the best gain is above 0. |
| **MLP** | Multi-Layer Perceptron: a small neural network. |
| **MetaDrive** | The open-source driving simulator we used. |
| **Hazard families** | The 6 scenario types: occluded (hidden) pedestrian, occluded cross traffic, ambiguous light, lead brake or cut-in, lane blockage, merge closing speed. |
| **Budget / calls per decision** | How many tool calls are spent on average per decision. 0.6 means 60% of decisions get one call. |
| **Accuracy (top-1)** | How often the planner's pick equals the oracle's best (c\*), averaged over budgets from 0 to 1 call per decision. |
| **Unsafe rate** | How often the chosen maneuver is labelled unsafe by the oracle. |
| **Pre-registration (PREREG3)** | Writing down hypotheses, pass margins and seeds before running the test. Mine is `PREREG3.md`. |
| **V1, V2, V3** | My three pre-registered hypotheses. **V1:** VoI is no worse than the learned selector. **V2:** VoI beats the ranker margin. **V3:** VoI at its own call rate is no worse than always-on. All three failed. |
| **V4** | VoI plus a VLM prior beats plain VoI. This was not run in the confirmatory test; it was run later as an exploratory check, with no gain. |
| **Seeds** | Scenario random seeds. Fresh seeds are scenarios no model or decision has seen. My final test used seeds 1160-1259. |
| **CI** | Confidence interval (95%, from a seed bootstrap). |
| **Ablation** | Removing one part of a method to see how much it mattered. |
| **Prior** | How likely each hidden event is before looking. Mine are event rates counted on training data. |
| **AUROC** | Area Under the ROC Curve: how well a score separates yes from no. 0.5 is chance and 1.0 is perfect. |
| **Rank correlation (Spearman)** | How well one ranking tracks another. 0 means no relation and 1 means identical order. |
| **Harm rate** | The share of tool calls that turn a correct decision into a wrong one. |
| **Qwen2.5-VL-3B** | The 3-billion-parameter vision-language model I ran on the MacBook. |
| **4-bit / quantization** | Storing model weights in 4 bits to save memory and run on a laptop. |
| **mlx** | Apple's machine-learning framework for Apple Silicon Macs. |
| **float16 / float32** | Number precisions. The vision part overflowed in float16 and produced NaN, which I fixed by running it in float32. |
| **NaN** | "Not a number": a broken numeric output. |
| **Open loop / closed loop** | **Open loop:** score each decision on its own, which is what we did. **Closed loop:** actually drive the chosen maneuver and measure crashes, which is not done yet. |

---

## Talk order

| Order | Who | Slides | Time |
|---|---|---|---|
| 1 | Max | Intro | 1:15 |
| 2 | **Eshan** | **Slides 1-3: Background** | **1:30** |
| 3 | Max | Contribution 1 | 2:30 |
| 4 | **Eshan** | **Slides 4-7: Contribution 2** | **2:45** |
| 5 | Max | Limitations | 0:45 |
| 6 | **Eshan** | **Slides 8-9: Conclusion and questions** | **0:45** |

---

## Part 1: Background (after Max's intro)

**Cue:** Max finishes with "Eshan will show how we measure that."

### Slide 1: One decision (0:40)

**Say:**
> "We built this in the MetaDrive simulator, with six kinds of hazards, like a pedestrian hidden behind a parked car, or a traffic light the car can't read yet.
> At each decision, the planner has up to six possible maneuvers. A selector picks one tool, or none. The tool's answer goes to a fixed ranker, which picks the maneuver.
> To grade it, an oracle replays every maneuver in the true scene and marks the best one.
> Our score: how often the planner picks that best maneuver. Always-on costs three calls."

**Key points:** 6 hazard families · up to 6 maneuvers · 3 tools · oracle gives the best maneuver and the unsafe flags · score = picked the best.

### Slide 2: Two ways to choose the tool (0:35)

**Say:**
> "Everyone uses the same ranker and the same tools.
> The baselines are no tool, a random tool, always-on, and the important one: an uncertainty trigger that calls when the top two maneuvers are close.
> Both our methods sit on the right side of this grid. They look at the planner's options, not just the scene.
> Max's selector learns which tool to call. Mine reasons it out, with no training."

**Key points:** baselines = no tool, random, ranker margin, always-on · Max = learned · Eshan = reasoned.

### Slide 3: We wrote the test down before we ran it (0:15)

**Say:**
> "For both methods, we wrote the test down first: the hypotheses, the pass margins, and fresh scenarios nobody had seen. Then we ran it once.
> Max."

**Key points:** pre-registered · fresh seeds · run once · hand over to Max.

---

## Part 2: Contribution 2 (after Max's Contribution 1)

**Cue:** Max finishes with "Eshan then asked whether we need learning at all."

### Slide 4: Can we reason it out instead? (0:45)

**Say:**
> "My question: do we even need to learn this? Can we just reason out which tool is worth calling?
> For each decision, my selector takes only what the car can see, and imagines possible worlds. For example, a pedestrian behind that parked car, or a red light it hasn't read.
> In each world, it simulates what each tool would say, and checks if that answer would change the choice for the better.
> That expected improvement is the value of information. It calls the best tool only if it's above zero. Nothing is trained."

**Key points:** imagine worlds → simulate tool answers → rerun the ranker → expected gain → call if above 0 · no training · reads nothing hidden.

### Slide 5: Result: it ties the simple trigger (0:40)

**Say:**
> "I pre-registered three hypotheses and tested on 100 fresh scenarios. All three failed.
> VoI is eight to ten points below Max's learned selector, and only level with the simple uncertainty trigger.
> It does help in one case: when calls are very scarce. At 0.1 calls per decision, it beats the trigger.
> But the learned selector stays ahead at every budget."

**Key points:** V1-V3 failed · 0.397 / 0.345 / 0.288 against learned 0.495 / 0.435 / 0.364 · ties the margin · wins only at 0.1 calls (0.259 vs 0.225 at mid noise).

### Slide 6: 24%: the limits of the VoI selector (0:40)

**Say:**
> "Why does it fall short? VoI judges every tool through the ranker's eyes.
> But the ranker agrees with the oracle on only 24% of decisions. So VoI inherits the ranker's mistakes.
> At mid noise, 12% of its calls actually make the decision worse, against 2% for the learned selector.
> It also relies on hand-built guesses about hidden events, and it's slower.
> The lesson: reasoning is only as good as the model you reason with."

**Key points:** ranker right only 24% · 12.2% harmful calls vs 2.4% · hand-built hypotheses, global priors · 0.07 s per decision · lesson = the world model is the bottleneck.

### Slide 7: On-device VLM: sees the pedestrian, ignores it (0:40)

**Say:**
> "Last, can a small vision-language model on a laptop help? I ran a 3-billion-parameter model on a MacBook.
> Asked to pick a tool, it said 'none' on every one of 1,018 frames.
> On this frame, it lists the pedestrian, then says there's no pedestrian, then picks no tool.
> Asked simple yes-or-no questions, it reads traffic lights almost perfectly, but hidden road users are a coin flip. As a helper for VoI, it changed nothing.
> One caveat: this is one small model, on simulator images, without fine-tuning.
> Small VLMs answer narrow questions, not tool choice. Max."

**Key points:** "none" on all 1,018 frames · sees, then denies the pedestrian · float16 bug fixed (11 NaN frames to 0) · red light AUROC 0.999, hidden 0.51 · no gain as a prior · limits: one 3B model, simulator frames · hand over to Max.

---

## Part 3: Conclusion (after Max's limitations)

**Cue:** Max finishes his limitations slide.

### Slide 8: Wrapping up (0:35)

**Say:**
> "To wrap up: checking everything wastes time.
> Learning when to look, from real outcomes, works. Max's selector uses 20% of the calls, is as accurate, and is safer.
> Reasoning it out with the planner's own model doesn't, at least here. That's a pre-registered negative result, and it shows the bottleneck is the world model.
> Small on-device VLMs are good for narrow questions, like light state, not for choosing tools.
> Next: closed-loop driving tests, VLM controls, and using VoI as an extra input to the learned selector."

**Key points:** learned works · reasoned ties the trigger · VLMs for narrow questions · next steps.

### Slide 9: Look when it helps (0:10)

**Say:**
> "Look when it helps. Skip it when it doesn't.
> Thank you. We're happy to take questions."

---

## Backup slides (only open these if asked)

| Backup | Open it when asked about | One line to say |
|---|---|---|
| **B1: VoI unsafe rate** | Safety of VoI | "At its own call rate, VoI is less accurate and about 4 to 5 points more often unsafe than always-on, so V3 failed." |
| **B2: VoI ablations** | Which parts of VoI matter | "Fitted priors help most. Removing the light or noise worlds hurts. The car-behind event never happens, so removing it helps." |
| **B3: VLM yes/no detectors** | How good the VLM's perception is | "Red light 0.999, hidden road user 0.58 on validation and 0.51 on the final frames, which is chance." |
| **B4: Cost on the MacBook** | Speed or deployment | "The learned selector takes microseconds, VoI 0.07 s, and the VLM 0.4 to 1.7 s per frame." |

---

## Likely questions and answers

**About the VoI selector (Contribution 2)**

1. **Why is a negative result a contribution?**
   > "It was pre-registered and run once, so it's an honest test. And we found the measurable cause: the ranker agrees with the oracle only 24% of the time. That tells the next person to fix the world model, not the search."

2. **Why did a principled method lose to a small neural network?**
   > "VoI is only as good as the model it simulates with, and that model is the planner's own ranker, which is usually wrong. The learned selector trains directly on oracle outcomes, so that mismatch is already in its labels."

3. **How could VoI be fixed?**
   > "Give it a better world model: a utility calibrated to the oracle's outcomes instead of the ranker's score. Or feed VoI's estimate into the learned selector as one more feature."

4. **Does VoI cheat by looking at hidden objects?**
   > "No. It only reads what the car can observe. A unit test changes the hidden objects, the oracle labels and the true light, and checks that its output stays the same."

5. **Where does VoI actually win?**
   > "When calls are very scarce. At 0.1 calls per decision it beats the uncertainty trigger at every noise level, for example 0.259 against 0.225 at mid noise."

6. **Why are the learned-selector numbers on your slide lower than on Max's?**
   > "For my comparison I retrained it on my own rebuild of the data, which reads 0.010 to 0.016 lower. The cause isn't confirmed. All methods on my slide are scored on the same rows, so the comparison is fair, and the ranking doesn't change."

7. **Did you change anything after seeing results?**
   > "One design fix, adding noise draws to every imagined world, was made on validation data only, before the final test, and it's disclosed. The final test itself was run once."

8. **How fast is VoI?**
   > "About 0.07 seconds per decision for each noise level, roughly 100 ranker calls. That's fine offline, but far slower than the learned selector's microseconds."

**About the on-device VLM**

9. **Why use such a small model?**
   > "To see what runs on a laptop with no cloud. It fit in 5.7 GB and embeds a frame in 0.4 seconds. Max's 9-billion-parameter model on a cluster GPU also called a tool rarely, so size alone doesn't fix tool choice."

10. **Maybe your prompt was bad?**
    > "I tried several prompts: free description, a direct pedestrian question, no JSON schema, and a forced choice. It sees the pedestrian when asked to describe, then denies it when asked directly. So it's a reasoning failure, not just formatting. But we didn't fine-tune, and that's a limitation."

11. **What was the float16 bug?**
    > "The vision encoder overflowed in half precision on some intersection frames and returned NaN. Running it in float32 fixed it: 11 broken frames went to 0."

12. **Is the red-light result just recognising the scenario type?**
    > "Partly a fair worry. But within the light family alone it still gets 0.97, so it's actually reading the light. The pedestrian score is the weak one, because only one family has pedestrians."

**About the project as a whole**

13. **Where is the VLA in this project?**
    > "Max's selector uses image features from a 9B vision-language model, which add one to two points. My study tests a 3B model on device. Neither runs a full VLA inside the decision loop; the proposal feedback scoped it this way."

14. **Why no closed-loop driving test?**
    > "We scored decisions against an oracle, which lets us compare many methods fairly on thousands of decisions. Closed loop, actually driving and counting crashes, is our first next step."

15. **Are the tools realistic?**
    > "They're simulated: ground truth plus a noise model at three levels. That isolates the selection question, but real perception networks would make different errors."

16. **What would you do with more time?**
    > "Run a closed-loop check on new seeds, give VoI a world model calibrated to real outcomes, and try VoI's score as an input to Max's learned selector."
