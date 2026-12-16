// Build Eshan's sections of the final talk as a .pptx for import into Google Slides.
// Slide text and speaker notes are in this file; images come from doc/slides/visuals/ (make_visuals.py).
//
//   NODE_PATH=<folder with pptxgenjs>/node_modules node doc/slides/build_eshan_slides.js [path/to/apply_theme.js]
//
// Writes doc/slides/eshan_slides.pptx. Style follows Max's deck (doc/slides/selector.pdf): white, bold left titles,
// one idea per slide, so the slides sit next to his after import.
const path = require("path");
const pptxgen = require("pptxgenjs");

const HERE = __dirname;
const IMG = (f) => path.join(HERE, "visuals", f);
const OUT = path.join(HERE, "eshan_slides.pptx");

const THEME = {
	name: "CASS-VLA",
	headFontFace: "Arial",
	bodyFontFace: "Arial",
	colors: {
		dk1: "1F2328", lt1: "FFFFFF", dk2: "5F6670", lt2: "E8EEF8",
		accent1: "2A78D6", accent2: "EB6834", accent3: "1BAF7A", accent4: "EDA100",
		accent5: "FBEEE6", accent6: "E6F4EF", hlink: "2A78D6", folHlink: "6D2E46",
	},
};

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in, the Google Slides default
pres.author = "Eshan Chawla";
pres.title = "CASS-VLA final talk: Eshan's sections";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- layouts ----------
const TITLE = { name: "title", type: "title", x: 0.5, y: 0.3, w: 9, h: 0.55, fontSize: 26, bold: true, color: C.text1, align: "left", valign: "top", margin: 0 };
const SUB = { name: "sub", type: "body", x: 0.5, y: 0.85, w: 9, h: 0.35, fontSize: 14, bold: true, color: C.text1, align: "left", valign: "top", margin: 0 };

pres.defineSlideMaster({
	title: "Title and subtitle",
	background: { color: C.background1 },
	objects: [{ placeholder: { options: TITLE, text: "" } }, { placeholder: { options: SUB, text: "" } }],
});
pres.defineSlideMaster({
	title: "Statement",
	background: { color: C.background1 },
	objects: [
		{ placeholder: { options: { name: "main", type: "title", x: 0.75, y: 1.3, w: 8.5, h: 2.3, fontSize: 36, color: C.text1, align: "center", valign: "middle" }, text: "" } },
		{ placeholder: { options: { name: "small", type: "body", x: 0.75, y: 4.2, w: 8.5, h: 0.7, fontSize: 14, color: C.text2, align: "center", valign: "top" }, text: "" } },
	],
});
pres.defineSlideMaster({
	title: "Big number",
	background: { color: C.background1 },
	objects: [
		{ placeholder: { options: { name: "number", type: "title", x: 0.5, y: 0.45, w: 9, h: 1.55, fontSize: 96, bold: true, color: C.accent2, align: "center", valign: "middle" }, text: "" } },
		{ placeholder: { options: { name: "label", type: "body", x: 0.5, y: 2.05, w: 9, h: 0.5, fontSize: 18, bold: true, color: C.text1, align: "center", valign: "top" }, text: "" } },
	],
});

// ---------- helpers ----------
const notes = (script, extra = []) => script + (extra.length ? "\n\nNotes:\n" + extra.map((e) => "- " + e).join("\n") : "");
const bullets = (lines, size, extra = {}) =>
	lines.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < lines.length - 1, paraSpaceAfter: 6, fontSize: size, ...extra } }));
function fit(ratio, x, y, maxW, maxH) { // largest image of this aspect ratio inside the box, centered
	let w = maxW, h = w / ratio;
	if (h > maxH) { h = maxH; w = h * ratio; }
	return { x: x + (maxW - w) / 2, y, w, h };
}
const R = { // image aspect ratios (width / height) from the PNGs
	pipeline: 2666 / 1100, grid: 2207 / 994, flow: 2273 / 594, pareto: 1432 / 460, vlm: 2666 / 1000,
	unsafe: 1432 / 460, ablations: 1432 / 950, yesno: 700 / 480, latency: 2000 / 680,
};
function titled(section, title, sub) {
	const s = pres.addSlide({ masterName: "Title and subtitle", sectionTitle: section });
	s.addText(title, { placeholder: "title" });
	s.addText(sub, { placeholder: "sub" });
	return s;
}
function statement(section, main, small) {
	const s = pres.addSlide({ masterName: "Statement", sectionTitle: section });
	s.addText(main, { placeholder: "main" });
	s.addText(small, { placeholder: "small" });
	return s;
}
const caption = (s, text, box, name) =>
	s.addText(text, { ...box, fontSize: 11, color: C.text2, isTextBox: true, margin: 0, valign: "top", objectName: name });

// ================= Section 2: Background =================
pres.addSection({ title: "Background (Eshan)" });

// Slide 1: One decision
let s = titled("Background (Eshan)", "One decision", "The selector picks one tool, or none, before the planner chooses");
s.addText(bullets([
	"MetaDrive, 6 hazard families: hidden pedestrian, hidden cross traffic, unclear light, lead brake or cut-in, lane blockage, merge",
	"Up to 6 candidate maneuvers · 3 tools (region of interest, depth, collision) · 3 noise levels",
	"An oracle re-simulates every candidate: the best one, and which are unsafe",
	"Score: did the planner pick the oracle's best? Averaged over 0 to 1 calls per decision; always-on = 3",
], 14), { x: 0.5, y: 1.4, w: 4.2, h: 3.7, color: C.text1, valign: "top", isTextBox: true, margin: 0, objectName: "Setup bullets" });
s.addImage({ path: IMG("c1_pipeline.png"), ...fit(R.pipeline, 4.95, 1.75, 4.55, 2.2), altText: "Pipeline: scene and candidate plans, selector, one tool or none, ranker, decision", objectName: "Pipeline diagram" });
caption(s, "Diagram: Max Dokukin", { x: 4.95, y: 3.75, w: 4.55, h: 0.3 }, "Diagram credit");
s.addNotes(notes("We built this in MetaDrive with six hazard families. For example, a pedestrian hidden behind a parked car, or a traffic light the car can't read yet. In each decision the planner proposes up to six maneuvers. A selector picks one tool or none. The tool's noisy answer goes to a fixed ranker, and the ranker picks a maneuver. To grade it, an oracle re-simulates every candidate against the true scene. It marks the best one and flags the unsafe ones. Our score is simple: how often the planner picks the oracle's best maneuver, averaged over budgets from zero to one call per decision. Always-on costs three."));

// Slide 2: Two ways to choose the tool
s = titled("Background (Eshan)", "Two ways to choose the tool", "What the selector sees, against how it decides");
s.addImage({ path: IMG("bg_landscape_2x2.png"), ...fit(R.grid, 0.5, 1.35, 9, 3.35), altText: "2x2 grid: learned or reasoned, scene only or scene plus candidates; Contribution 1 learned with candidates, Contribution 2 reasoned with candidates", objectName: "Landscape grid" });
s.addText("Baselines (same ranker, same tools): no tool · random tool · ranker-margin uncertainty trigger · always-on (3 calls)",
	{ x: 0.5, y: 4.85, w: 9, h: 0.4, fontSize: 12, color: C.text1, isTextBox: true, margin: 0, valign: "top", objectName: "Baselines line" });
s.addNotes(notes("Every method shares the same ranker and the same tools. The baselines are no tool, a random tool, always-on, and the one that matters most: a ranker-margin trigger. It calls a tool when the top two maneuvers score close together, which is generic uncertainty. Our two contributions sit on the right of this grid, because both look at the planner's candidates, not just the scene. Max's selector learns the tool from outcomes. Mine reasons it out, with no training at all."));

// Slide 3: We wrote the test down
s = statement("Background (Eshan)", "We wrote the test down\nbefore we ran it",
	"Each contribution: hypotheses and pass margins committed first, then 100 scenario seeds that did not exist yet, run once");
s.addNotes(notes("For both contributions, we wrote the test down before we ran it. The hypotheses and pass margins were committed first. Then we ran once, on fresh scenarios. Max.",
	["Max's Contribution 1 slides come next."]));

// ================= Section 4: Contribution 2 =================
pres.addSection({ title: "Contribution 2 (Eshan)" });

// Slide 4: Can we reason it out instead?
s = titled("Contribution 2 (Eshan)", "Can we reason it out instead?", "Contribution 2: counterfactual value of information (VoI), no trained model");
s.addImage({ path: IMG("c2_voi_flow.png"), ...fit(R.flow, 0.5, 1.45, 9, 2.4), altText: "VoI flow: what the car sees, imagine worlds, simulate each tool, rerun the ranker, call or abstain", objectName: "VoI flow" });
s.addText("Reads nothing privileged: no hidden actors, no oracle labels, no true light state. The only fitted numbers are how often each hidden event happens in training data.",
	{ x: 0.5, y: 4.2, w: 9, h: 0.7, fontSize: 13, color: C.text2, isTextBox: true, margin: 0, valign: "top", objectName: "Privileged-info line" });
s.addNotes(notes("My question was whether we need to learn this at all, or whether we can reason out which tool is worth calling. For each decision, my selector takes only what the car can see and imagines possible worlds. Each world is the same scene with fresh measurement noise, sometimes with one hidden event: a pedestrian behind the parked car, a light it hasn't read, a car behind. In each world it simulates what each tool would report, reruns the ranker, and asks whether that answer would have improved the choice. That expected gain is the value of information. It calls the best tool only if the gain is above zero. Nothing is trained. The only numbers fitted are how often each hidden event happens.",
	["It reads nothing privileged: no hidden actors, no oracle labels, no true light state. A test enforces this.",
		"The hidden-event priors are event rates counted on the training decisions."]));

// Slide 5: Result
s = titled("Contribution 2 (Eshan)", "Result: it ties the simple trigger", "Pre-registered final test · seeds 1160-1259 · 4,557 decisions");
const hdr = { bold: true, color: C.text1, fill: { color: C.background2 } };
const rows = [
	["Mean accuracy over budgets", "Low noise", "Mid noise", "High noise"].map((t) => ({ text: t, options: hdr })),
	["Learned selector", "0.495", "0.435", "0.364"].map((t) => ({ text: t, options: { bold: true, color: C.text1 } })),
	["VoI (Contribution 2)", "0.397", "0.345", "0.288"].map((t) => ({ text: t, options: { color: C.accent2, bold: true } })),
	["Ranker margin", "0.400", "0.345", "0.280"].map((t) => ({ text: t, options: { color: C.text1 } })),
];
s.addTable(rows, { x: 0.5, y: 1.35, w: 5.6, colW: [2.3, 1.1, 1.1, 1.1], rowH: 0.3, fontSize: 12, fontFace: "Arial",
	border: { type: "solid", pt: 0.75, color: "D6DAE0" }, align: "left", valign: "middle", objectName: "Result table" });
s.addText([
	{ text: "All three pre-registered hypotheses failed", options: { bold: true, color: C.accent2, fontSize: 15, breakLine: true } },
	{ text: "VoI is 0.076 to 0.098 below the learned selector and level with the ranker margin", options: { color: C.text1, fontSize: 12 } },
], { x: 6.4, y: 1.35, w: 3.1, h: 1.25, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 4, objectName: "Result callout" });
s.addImage({ path: IMG("c2_voi_pareto_acc.png"), ...fit(R.pareto, 0.5, 2.8, 9, 2.45), altText: "Accuracy against calls per decision at low, mid and high noise for the learned selector, VoI, the ranker margin and always-on", objectName: "VoI accuracy curves" });
s.addNotes(notes("I pre-registered three hypotheses and tested on another 100 fresh scenarios. All three failed. VoI trails the learned selector by eight to ten points at every noise level, and it is level with the simple uncertainty trigger. It helps in one place: when calls are scarce. At 0.1 calls per decision it beats the trigger, 0.259 to 0.225 at mid noise. But the learned selector is ahead at every budget.",
	["The learned selector here was retrained on my rebuild of the data, which reads 0.010 to 0.016 lower than Max's own numbers. All methods are scored on the same rows.",
		"Always-on on these seeds: 0.577 / 0.472 / 0.346.",
		"At 0.1 calls: VoI 0.270 / 0.259 / 0.247 against the trigger's 0.239 / 0.225 / 0.213.",
		"V1 failed: VoI is 0.076 to 0.098 below the learned selector. V2 failed: level with the ranker margin. V3 failed: at its own call rate it is less accurate and less safe than always-on."]));

// Slide 6: 24% -- why it falls short, framed as the limits of the VoI selector
s = pres.addSlide({ masterName: "Big number", sectionTitle: "Contribution 2 (Eshan)" });
s.addText("24%", { placeholder: "number" });
s.addText("of decisions where the ranker already agrees with the oracle", { placeholder: "label" });
s.addText([
	{ text: "Why it falls short: the limits of the VoI selector", options: { bold: true, color: C.accent2, fontSize: 15, breakLine: true, paraSpaceAfter: 6 } },
	...bullets([
		"It reasons with the ranker; the score comes from the oracle",
		"12.2% of its calls hurt at mid noise, against 2.4% for the learned selector",
		"Hand-built hypotheses (at most one hidden event, global priors) and 0.07 s per decision",
	], 15),
], { x: 1.25, y: 2.75, w: 7.5, h: 2.1, color: C.text1, valign: "top", isTextBox: true, margin: 0, objectName: "Limits of VoI" });
caption(s, "Diagnosis on validation; harm at 0.3 calls per decision on the final test", { x: 0.5, y: 5.0, w: 9, h: 0.3 }, "Source line");
s.addNotes(notes("Why does it fall short? VoI measures gain through the ranker's eyes. But the ranker agrees with the oracle on only 24% of decisions, because the oracle re-simulates how hazards actually play out. So VoI inherits the ranker's mistakes, and at mid noise 12% of its calls make the decision worse, against 2% for the learned selector. Its hypotheses are also hand-built, with at most one hidden event and fixed priors, and it costs 0.07 seconds per decision. The lesson: reasoning is only as good as the model you reason with.",
	["The 24% is from the validation split; the harm rates are at 0.3 calls per decision on the final seeds.",
		"VoI's gain estimates barely track the true gain: rank correlation 0.08 to 0.22.",
		"The learned selector is trained on oracle outcomes, so it absorbs the ranker-oracle mismatch.",
		"When some tool helps, VoI picks the best tool 38% of the time, against 50% for the learned selector.",
		"Priors are global event rates from training data, not conditioned on the scene; the car-behind event never occurs (prior 0)."]));

// Slide 7: On-device VLM -- the work, plus one line on the limits of the study
s = titled("Contribution 2 (Eshan)", "On-device VLM: sees the pedestrian, ignores it", "Qwen2.5-VL-3B, 4-bit, mlx on a MacBook");
s.addImage({ path: IMG("c2_vlm_sees_then_ignores.png"), ...fit(R.vlm, 0.5, 1.3, 9, 2.5), altText: "Pedestrian frame; the model lists one pedestrian, then says there is no pedestrian, then chooses no tool", objectName: "VLM panel" });
s.addText(bullets(["Asked to choose a tool: \"none\" on all 1,018 frames", "Found and fixed a float16 overflow: 11 NaN frames → 0"], 13),
	{ x: 0.5, y: 3.95, w: 4.35, h: 1.0, color: C.text1, valign: "top", isTextBox: true, margin: 0, objectName: "VLM bullets left" });
s.addText(bullets(["Yes/no by token probability: red light AUROC 0.999; \"is a road user hidden?\" 0.51 (chance)", "As VoI's occlusion prior: no gain (−0.006 / −0.007 / +0.001)"], 13),
	{ x: 5.15, y: 3.95, w: 4.35, h: 1.0, color: C.text1, valign: "top", isTextBox: true, margin: 0, objectName: "VLM bullets right" });
s.addText([{ text: "Limits of this study: ", options: { bold: true, color: C.accent2 } },
	{ text: "one 3B model at 4-bit, simulator frames only, a few prompts, no fine-tuning", options: { color: C.text2 } }],
	{ x: 0.5, y: 5.05, w: 9, h: 0.3, fontSize: 12, isTextBox: true, margin: 0, valign: "top", objectName: "Limits of the VLM study" });
s.addNotes(notes("Last, could a small VLM on a laptop help? I ran Qwen2.5-VL 3B on a MacBook. Asked to choose a tool, it said \"none\" on all 1,018 frames. On this frame it lists a pedestrian, then says there is no pedestrian, then picks no tool. Scored as yes or no, it reads lights almost perfectly, hidden road users are a coin flip, and as VoI's prior it changed nothing. The caveat: one 3B model, on simulator frames, without fine-tuning. Small VLMs answer narrow questions, not tool choice. Max.",
	["4-bit with mlx: 0.40 s per image embedding, 5.7 GB peak memory.",
		"Red light: 0.97 within the light family alone. The pedestrian score tracks the scenario family (only occluded_pedestrian has pedestrians), so it cannot be tested within a family.",
		"The VoI + VLM prior run was exploratory, made after the confirmatory test.",
		"Max's limitations slide comes next."]));

// ================= Section 6: Conclusion =================
pres.addSection({ title: "Conclusion (Eshan)" });

// Slide 8: Wrapping up
s = titled("Conclusion (Eshan)", "Wrapping up", "Problem: checking everything wastes time");
const cards = [
	["Learned (Max)", "20% of the calls, as accurate, and safer", C.background2, C.accent1],
	["Reasoned (Eshan)", "Ties a simple trigger; only as good as its world model", C.accent5, C.accent2],
	["Small on-device VLMs", "Narrow questions, not tool choice", C.accent6, C.accent3],
];
cards.forEach(([head, body, fill, col], i) => {
	const x = 0.5 + i * 3.075;
	s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.5, w: 2.85, h: 2.1, fill: { color: fill }, line: { color: fill }, rectRadius: 0.08, objectName: `Card ${i + 1}` });
	s.addText([
		{ text: head, options: { bold: true, color: col, fontSize: 18, breakLine: true } },
		{ text: body, options: { color: C.text1, fontSize: 15 } },
	], { x: x + 0.2, y: 1.7, w: 2.45, h: 1.75, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 8, objectName: `Card ${i + 1} text` });
});
s.addText([{ text: "Next: ", options: { bold: true } }, { text: "closed loop · VLM controls · VoI as an input to the learned selector" }],
	{ x: 0.5, y: 4.0, w: 9, h: 0.5, fontSize: 15, color: C.text1, isTextBox: true, margin: 0, valign: "top", objectName: "Next steps" });
s.addNotes(notes("To wrap up: checking everything wastes time. Learning when to look, from real outcomes, works: 20% of the calls, as accurate, and safer. Reasoning it out with the planner's own model does not, here. That is a pre-registered negative result, and it points at the bottleneck, which is the world model. Small on-device VLMs are useful for narrow questions like light state, not for choosing tools. Next, we want closed-loop runs, the VLM controls, and VoI's score as one more input to the learned selector.",
	["Check that the \"Learned (Max)\" line matches the headline on Max's own slides."]));

// Slide 9: Close
s = statement("Conclusion (Eshan)", "Look when it helps.\nSkip it when it doesn't.", "Questions? · github.com/SJSU-IAS-Project/CASS-VLA");
s.addNotes(notes("Look when it helps; skip it when it doesn't. Thank you. We're happy to take questions.",
	["The closing line is Max's, from his deck. Keep it only if he isn't ending his own section with it."]));

// ================= Backup =================
pres.addSection({ title: "Backup (Eshan)" });
const backups = [
	["VoI unsafe rate against calls", "backup_c2_voi_pareto_unsafe.png", R.unsafe,
		"At its own call rate (0.75 to 0.85 calls per decision), VoI is 2.7 to 6.7 points less accurate and 4.3 to 5.3 points more often unsafe than always-on (V3 failed)."],
	["What each part of VoI contributes", "c2_voi_ablations.png", R.ablations,
		"Change in mean accuracy on validation. Fitted priors help most (+0.006 to +0.018). Removing the light worlds costs about 0.008; removing the depth-noise worlds costs up to 0.012. The car behind never happens, so removing it helps."],
	["VLM yes/no detectors", "backup_c2_vlm_yesno_auroc.png", R.yesno,
		"Scored by P(Yes) against P(No) in the first answer token. Validation: red light 0.999 (0.97 within its family), hidden road user 0.58. On the final frames the hidden question drops to 0.51."],
	["Cost on the MacBook", "backup_c2_latency.png", R.latency,
		"Learned selector: about 2 µs per decision. VoI: 0.07 s per decision and noise level (about 100 ranker calls). VLM: 0.40 s per embedding, 1.66 s per answer, 5.7 GB peak memory."],
];
backups.forEach(([title, file, ratio, cap], i) => {
	const b = titled("Backup (Eshan)", title, `Backup B${i + 1} · Contribution 2`);
	b.addImage({ path: IMG(file), ...fit(ratio, 0.5, 1.35, 9, 3.2), altText: title, objectName: `Backup figure ${i + 1}` });
	b.addText(cap, { x: 0.5, y: 4.7, w: 9, h: 0.65, fontSize: 12, color: C.text2, isTextBox: true, margin: 0, valign: "top", objectName: "Backup caption" });
	b.addNotes(notes("If asked: " + cap));
});

(async () => {
	await pres.writeFile({ fileName: OUT });
	const applyTheme = process.argv[2];
	if (applyTheme) await require(applyTheme).applyTheme(OUT, THEME);
	console.log(OUT);
})();
