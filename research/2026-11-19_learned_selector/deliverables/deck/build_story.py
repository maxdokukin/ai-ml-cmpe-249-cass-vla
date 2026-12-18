import copy
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

TEMPLATE = Path(sys.argv[1])
OUT = Path(sys.argv[2])
FIG = Path(__file__).resolve().parent.parent / "figures"
FINAL2 = "Second pre-registered final test: 100 new scenarios (seeds 1060-1159), 4,922 decisions"

prs = Presentation(TEMPLATE)
ids = prs.slides._sldIdLst
for sid in list(ids):
    prs.part.drop_rel(sid.rId)
    ids.remove(sid)

L = {l.name: l for l in prs.slide_layouts}
W, H = prs.slide_width, prs.slide_height
X0, CW = Emu(1206499), Emu(21971002)


def ph(slide, idx):
    for p in slide.placeholders:
        if p.placeholder_format.idx == idx:
            return p
    return None


def fill(p, lines, gap=True):
    tf = p.text_frame
    tf.text = ""
    first = True
    for line in lines:
        if not first and gap:
            tf.add_paragraph()
        para = tf.paragraphs[0] if first else tf.add_paragraph()
        para.text = line
        first = False


def drop_unused(slide):
    for p in list(slide.placeholders):
        if p.placeholder_format.type != 13 and not p.text_frame.text.strip():
            p._element.getparent().remove(p._element)


def footer(slide, text):
    tb = slide.shapes.add_textbox(X0, Emu(12959999), CW, Emu(600000))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = 4
    r = tf.paragraphs[0].add_run()
    r.text = text
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(0x5E, 0x5E, 0x5E)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def statement(text, note):
    s = prs.slides.add_slide(L["Statement"])
    fill(ph(s, 1), text.split("\n"), gap=False)
    notes(s, note)
    drop_unused(s)


def bullets(title, lines, note, src=None, sub=None):
    s = prs.slides.add_slide(L["Agenda"])
    ph(s, 0).text = title
    fill(ph(s, 21), lines)
    if sub:
        ph(s, 1).text = sub
    if src:
        footer(s, src)
    notes(s, note)
    drop_unused(s)


def figure(title, sub, png, note, src):
    s = prs.slides.add_slide(L["Title Only"])
    ph(s, 0).text = title
    ph(s, 1).text = sub
    top, bottom = Emu(288 * 12700), Emu(1005 * 12700)
    pic = s.shapes.add_picture(str(FIG / png), X0, top)
    scale = min(CW / pic.width, (bottom - top) / pic.height)
    pic.width, pic.height = int(pic.width * scale), int(pic.height * scale)
    pic.left = int((W - pic.width) / 2)
    footer(s, src)
    notes(s, note)
    drop_unused(s)


def bigfact(fact, info, note, src):
    s = prs.slides.add_slide(L["Big Fact"])
    ph(s, 1).text = fact
    ph(s, 21).text = info
    footer(s, src)
    notes(s, note)
    drop_unused(s)


def section(text):
    s = prs.slides.add_slide(L["Section"])
    ph(s, 0).text = text
    drop_unused(s)


statement("A self-driving car can check more\n\nthan it has time to check",
          "Every extra perception call costs time inside a planning cycle.")

s = prs.slides.add_slide(L["Title"])
ph(s, 0).text = "Ask Before You Look"
ph(s, 21).text = "Learning when a driving planner should call a perception tool"
ph(s, 1).text = "Max Dokukin: CMPE 249, November 2026"
drop_unused(s)

statement("So which check is worth running,\n\nand when?",
          "The usual answer is to run all of them on every decision. That is the baseline we call always-on.")

bullets("The setup",
        ["The planner proposes up to 6 maneuvers",
         "Three tools can check them: region of interest, depth, collision",
         "Each call costs time, so we count calls per decision"],
        "Simulated in MetaDrive. Always-on runs all three tools, so it costs 3 calls per decision. "
        "A selector makes at most one call, and may make none.",
        "Simulator: MetaDrive")

figure("One decision", "The selector picks one tool, or none, before the planner chooses",
       "f0_pipeline.png",
       "We score the chosen maneuver against an oracle that sees the true scene.",
       "Diagram by the author")

bullets("Research question",
        ["Can a learned selector match calling every tool on every decision, "
         "with a fraction of the calls?"],
        "This is the criterion from the proposal feedback: match always-on with fewer calls.")

bullets("The idea",
        ["Look at the candidate maneuvers, not only the scene",
         "Predict how much each tool would help",
         "Call nothing when no tool is predicted to help"],
        "A small network reads 39 features, 11 about the scene and 28 about the candidates. "
        "It is trained on the gain each tool gave, averaged over 8 noise draws, and the gain can be negative. "
        "It calls only when the best predicted gain is above zero.")

statement("We wrote the test down\n\nbefore we ran it",
          "The hypotheses, methods and the budget were fixed in a pre-registration, "
          "then run once on scenarios never used before.")

bullets("The test",
        ["100 new scenarios, 4,922 decisions",
         "Three levels of sensor noise",
         "Rules fixed in advance, run once"],
        "Trained on 34,718 decisions from earlier seeds. 95% intervals come from resampling scenarios.",
        FINAL2)

figure("It beats the simple trigger", "Accuracy against calls per decision, mid noise",
       "f1_pareto_mid.png",
       "The learned selector, in blue, is above the uncertainty trigger at every budget, "
       "by about 0.10 averaged over budgets. The dashed line is always-on at 3 calls.",
       FINAL2)

bigfact("20%", "of always-on's calls, with at least the same accuracy and fewer unsafe choices",
        "0.6 calls per decision against 3. At low noise accuracy is no worse, and at mid and high it is higher, "
        "by 0.03 and 0.07. The unsafe rate is lower at every level, by 0.013 to 0.034.",
        FINAL2)

figure("At every noise level", "Selector minus always-on at 0.6 calls, with 95% intervals",
       "f3_p4.png",
       "Accuracy differences must stay above -0.01, and unsafe-rate differences below +0.01. "
       "All six pass.",
       FINAL2)

bullets("What makes it work",
        ["The candidates matter: +0.02 over a scene-only selector",
         "So does knowing when not to call",
         "Camera images add a little: +0.01 to +0.02"],
        "Scene-only uses the same network without the candidate features. "
        "Training on signed gain, so the model can say 'no tool helps', beat the earlier version in both final tests. "
        "Image features come from a vision-language model, compressed to 32 numbers.",
        FINAL2)

bullets("What we did not show",
        ["We score choices, not full drives",
         "The 0.6 budget came from the earlier test",
         "The image gain may come from extra inputs, not the image"],
        "'Unsafe' means the simulator's safety check rejects the chosen maneuver, not a crash. "
        "No correction was applied for multiple comparisons. "
        "The image shuffle controls were not repeated on the final selector.")

bullets("Wrapping up",
        ["Problem: checking everything wastes time",
         "Method: predict each tool's value from the candidates",
         "Result: 20% of the calls, as accurate, and safer"],
        "Next: a closed-loop driving check, and a counterfactual value-of-information selector.")

statement("Look when it helps.\n\nSkip it when it doesn't.", "")
section("Questions?")

section("Backup")
figure("Every pre-registered test", "Both final tests, differences with 95% intervals",
       "f4_hypotheses.png",
       "All primary hypotheses passed. The flip-feature test, S1, failed.",
       "First final: seeds 760-859, 4,903 decisions. Second final: seeds 1060-1159, 4,922 decisions")
figure("Low noise", "Accuracy against calls per decision, low noise", "f1_pareto_low.png", "",
       FINAL2)
figure("High noise", "Accuracy against calls per decision, high noise", "f1_pareto_high.png", "",
       FINAL2)
figure("Unsafe choices", "Unsafe rate against calls per decision, mid noise", "f2_unsafe_mid.png", "",
       FINAL2)
figure("Calls that hurt", "Harm rate at small budgets, mid noise", "f5_harm.png",
       "A harmful call is one that changes a correct choice into a wrong one.", FINAL2)
figure("Where the gap is", "Share of the gap to the ceiling: wrong decision or wrong tool",
       "f6_gap_split.png", "Exploratory, on validation and test splits.",
       "Exploratory analysis, validation and test splits")
figure("Is it the image?", "VLM gain with shuffled and family-only controls",
       "f7_vlm_controls.png",
       "About half the image gain remains beyond the scene family label. One run per cell, no intervals.",
       "Exploratory, validation and test splits")

prs.save(OUT)
print(len(prs.slides), "slides ->", OUT)
