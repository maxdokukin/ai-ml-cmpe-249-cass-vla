"""Write paper/tables/*.tex and numbers.tex from the JSON result files; also write PAPER_NUMBERS.md.

Run from anywhere:  .venv/bin/python paper/gen_tables.py
Inputs: out/v4_eval/final_geom.json, out/v4_eval/final_vlm.json, out/v3_eval/triggers_final.json,
        out/v3_eval/final/s4_signed.json.  Nothing here is typed by hand except the TYPED list at the bottom,
which only feeds the audit file.
"""
import json, os, re, glob

R = "/home/user/code/maxdokukin/cass-vla"
T = f"{R}/paper/tables"
J = lambda p: json.load(open(f"{R}/{p}"))
G = J("out/v4_eval/final_geom.json")
V = J("out/v4_eval/final_vlm.json")
TR = J("out/v3_eval/triggers_final.json")
S4 = J("out/v3_eval/final/s4_signed.json")
LV = ["low", "mid", "high"]
B06 = 12  # index of budget 0.6 on the 21-point grid 0, 0.05, ..., 1
GF, VF = "out/v4_eval/final_geom.json", "out/v4_eval/final_vlm.json"

from decimal import Decimal, ROUND_HALF_UP
def rh(x, n=3):
    return str(Decimal(repr(round(x, 6))).quantize(Decimal(10) ** -n, rounding=ROUND_HALF_UP))
f3 = lambda x: rh(x)
f4 = lambda x: f"{x:.4f}"
sgn3 = lambda x: f"{x:+.3f}".replace("-", "$-$")
sgn3r = lambda x: ("+" if x >= 0 else "-") + rh(abs(x))

macros = {}   # name -> (latex text, source)
def M(name, text, src):
    macros[name] = (text, src)

def tex_minus(s):
    return s.replace("-", "$-$")

# ---- res accessors
def res(js, lv, m):
    return js["results"][f"final/{lv}"][m]

# ---- table: C1 main (second final)
rows = [("signed", G, "\\texttt{signed}"), ("frozen", G, "frozen"), ("signed_scene", G, "signed, scene only"),
        ("uncertainty_margin", G, "ranker margin"), ("signed_vlm", V, "signed + VLM (9B)"),
        ("always_on", G, "always-on (3 calls)")]
L = ["\\begin{tabular}{@{}lcccccc@{}}", "\\toprule",
     " & \\multicolumn{3}{c}{Mean accuracy} & \\multicolumn{3}{c}{Mean unsafe rate} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
     "Method & Low & Mid & High & Low & Mid & High \\\\", "\\midrule"]
for m, js, lab in rows:
    a = [f3(res(js, lv, m)["mean_acc"]) for lv in LV]
    u = [f3(res(js, lv, m)["mean_unsafe"]) for lv in LV]
    L.append(f"{lab} & " + " & ".join(a + u) + " \\\\")
    if m == "uncertainty_margin":
        L.append("\\midrule")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/c1_main.tex", "w").write("\n".join(L) + "\n")

# ---- table: P4 at 0.6 calls (per method acc/unsafe at budget 0.6; signed diff vs always-on with CI)
P4 = G["hypotheses"]["final"]["P4"]["cells"]
L = ["\\setlength{\\tabcolsep}{3pt}", "\\begin{tabular}{@{}lcccccc@{}}", "\\toprule",
     " & \\multicolumn{3}{c}{Accuracy at 0.6 calls} & \\multicolumn{3}{c}{Unsafe rate at 0.6 calls} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}",
     "Method & Low & Mid & High & Low & Mid & High \\\\", "\\midrule"]
for m, js, lab in rows:
    if m == "always_on":
        a = [f3(res(js, lv, m)["mean_acc"]) for lv in LV]
        u = [f3(res(js, lv, m)["mean_unsafe"]) for lv in LV]
        lab = "always-on (3 calls)"
    else:
        a = [f3(res(js, lv, m)["curve"][B06]) for lv in LV]
        u = [f3(res(js, lv, m)["unsafe_curve"][B06]) for lv in LV]
    L.append(f"{lab} & " + " & ".join(a + u) + " \\\\")
    if m == "uncertainty_margin":
        L.append("\\midrule")
L.append("\\midrule")
da = [f"{tex_minus(sgn3r(P4[lv]['acc_diff']))}" for lv in LV]
du = [f"{tex_minus(sgn3r(P4[lv]['unsafe_diff']))}" for lv in LV]
L.append("signed $-$ always-on & " + " & ".join(da + du) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/c1_p4.tex", "w").write("\n".join(L) + "\n")

# ---- hypotheses table (Max's rows, then Eshan's V1-V4 from tables/hypotheses_voi_rows.tex)
H = G["hypotheses"]["final"]
Hv = V["hypotheses"]["final"]
t3 = TR["hypotheses"]["final"]
s1 = TR["results"]
def ci_ok(c):
    return c["ci_lower_above_0"] if "ci_lower_above_0" in c else c["ci95"][0] > 0
def verdict_cells(cells, need):
    ok = all(cells[l]["ci_lower_above_0"] for l in need)
    return ok
assert H["P1"]["pass"] and H["P2"]["pass"] and H["P3"]["pass"] and H["P4"]["pass"] and Hv["Q1"]["pass"]
assert t3["H1"] is True and t3["H2"] is True and t3["S1"] is False
s4 = S4["results"]["signed_mse_abstain"]
s4_ok = all(s4[f"final/{lv}/plandiscrim"]["diff_vs_frozen"]["ci95"][0] > 0 for lv in ("mid", "high"))
s1c = {lv: TR["results"][f"final/{lv}"]["comparisons"]["plandiscrim_flip_vs_plandiscrim"] for lv in LV}
s1_levels = [lv for lv in LV if s1c[lv]["ci_lower_above_0"]]
h3 = {lv: TR["results"][f"final/{lv}"]["h3_always_on"]["plandiscrim"] for lv in LV}
assert all(h3[lv]["reached"] for lv in LV)
rng = lambda vals: f"{min(vals):+.3f} to {max(vals):+.3f}".replace("-", "$-$").replace("+", "$+$")
H1d = [TR["results"][f"final/{lv}"]["comparisons"]["plandiscrim_vs_uncertainty_margin"] for lv in LV]
HYP = [
 ("H1", "frozen MLP beats ranker-margin trigger (all levels)", "760--859", "pass"),
 ("H2", "frozen MLP beats its scene-only version (all levels)", "760--859", "pass"),
 ("H3", "budget at which frozen MLP matches always-on accuracy (descriptive)", "760--859",
  "descr.: " + "/".join(f"{h3[lv]['budget']:.2f}" for lv in LV)),
 ("S1", "counterfactual flip features help (secondary)", "760--859",
  "fail (CI $>0$ at " + ", ".join(s1_levels) + " only)"),
 ("S4", "signed abstain beats frozen MLP (mid, high)", "760--859", "pass" if s4_ok else "FAIL"),
 ("P1", "\\texttt{signed} beats frozen (mid, high)", "1060--1159", "pass"),
 ("P2", "\\texttt{signed} beats scene-only \\texttt{signed} (all levels)", "1060--1159", "pass"),
 ("P3", "\\texttt{signed} beats ranker margin (all levels)", "1060--1159", "pass"),
 ("P4", "at 0.6 calls, non-inferior to always-on in accuracy and unsafe rate", "1060--1159", "pass"),
 ("Q1", "9B image features improve \\texttt{signed} (secondary); about half is family identity, exploratory controls", "1060--1159", "pass"),
]
L = ["\\setlength{\\tabcolsep}{3pt}", "\\begin{tabular}{@{}lp{3.5cm}ll@{}}", "\\toprule", "ID & Claim & Final seeds & Verdict \\\\", "\\midrule"]
for i, c, s, v in HYP:
    L.append(f"{i} & {c} & {s} & {v} \\\\")
L.append("\\midrule")
L += open(f"{T}/hypotheses_voi_rows.tex").read().strip().splitlines()   # rows V1-V4, written by paper/gen_voi.py
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/hypotheses_max.tex", "w").write("\n".join(L) + "\n")

# ---- macros used in prose
for lv in LV:
    c = P4[lv]
    M(f"PfourAcc{lv.capitalize()}", tex_minus(sgn3r(c["acc_diff"])), f"{GF}: hypotheses.final.P4.cells.{lv}.acc_diff")
    M(f"PfourUnsafe{lv.capitalize()}", tex_minus(sgn3r(c["unsafe_diff"])), f"{GF}: hypotheses.final.P4.cells.{lv}.unsafe_diff")
    M(f"PfourUnsafeAbs{lv.capitalize()}", f3(abs(c["unsafe_diff"])), f"{GF}: hypotheses.final.P4.cells.{lv}.unsafe_diff (absolute value)")
    M(f"PfourAccCI{lv.capitalize()}", "[" + tex_minus(sgn3r(c["acc_diff_ci95"][0])) + ", " + tex_minus(sgn3r(c["acc_diff_ci95"][1])) + "]",
      f"{GF}: hypotheses.final.P4.cells.{lv}.acc_diff_ci95")
    M(f"QoneDiff{lv.capitalize()}", sgn3r(Hv["Q1"]["cells"][lv]["mean_diff"]), f"{VF}: hypotheses.final.Q1.cells.{lv}.mean_diff")
    for p in ("P2", "P3"):
        M(f"{ {'P2':'Ptwo','P3':'Pthree'}[p] }{lv.capitalize()}", sgn3r(H[p]["cells"][lv]["mean_diff"]), f"{GF}: hypotheses.final.{p}.cells.{lv}.mean_diff")
for lv in ("mid", "high"):
    M(f"Pone{lv.capitalize()}", sgn3r(H["P1"]["cells"][lv]["mean_diff"]), f"{GF}: hypotheses.final.P1.cells.{lv}.mean_diff")
p2 = [H["P2"]["cells"][lv]["mean_diff"] for lv in LV]
p3 = [H["P3"]["cells"][lv]["mean_diff"] for lv in LV]
q1 = [Hv["Q1"]["cells"][lv]["mean_diff"] for lv in LV]
M("PtwoRange", f"{sgn3r(min(p2))} to {sgn3r(max(p2))}", f"{GF}: hypotheses.final.P2.cells.*.mean_diff (min, max)")
M("PthreeRange", f"{sgn3r(min(p3))} to {sgn3r(max(p3))}", f"{GF}: hypotheses.final.P3.cells.*.mean_diff (min, max)")
M("QoneRange", f"{sgn3r(min(q1))} to {sgn3r(max(q1))}", f"{VF}: hypotheses.final.Q1.cells.*.mean_diff (min, max)")
M("NfinalTwo", f"{G['n_test']['final']:,}".replace(",", "{,}"), f"{GF}: n_test.final")
M("NtrainRows", f"{G['n_train']:,}".replace(",", "{,}"), f"{GF}: n_train")
M("AlwaysOnCalls", str(G["results"]["final/mid"]["always_on"]["calls_per_decision"]), f"{GF}: results.final/mid.always_on.calls_per_decision")
for lv in LV:
    M(f"DropFrozen{lv.capitalize()}", f3(G["results"][f"final/{lv}"]["frozen"]["drop_after_peak"]), f"{GF}: results.final/{lv}.frozen.drop_after_peak")
    M(f"DropSigned{lv.capitalize()}", f3(G["results"][f"final/{lv}"]["signed"]["drop_after_peak"]), f"{GF}: results.final/{lv}.signed.drop_after_peak")
M("DropSignedMax", f3(max(G["results"][f"final/{lv}"]["signed"]["drop_after_peak"] for lv in LV)), f"{GF}: max over levels of signed.drop_after_peak")
shr = G["results"]["final/mid"]["tool_share"] if "tool_share" in G["results"]["final/mid"] else None
sh = G["results"]["final/mid"]["signed"]["tool_share"]
shf = G["results"]["final/mid"]["frozen"]["tool_share"]
M("FrozenShareDepth", f"{shf[1]:.2f}", f"{GF}: results.final/mid.frozen.tool_share[1] (order roi, depth, collision)")
M("SignedShareDepth", f"{sh[1]:.2f}", f"{GF}: results.final/mid.signed.tool_share[1] (order roi, depth, collision)")
# first final
for lv in LV:
    M(f"HthreeBudget{lv.capitalize()}", f"{h3[lv]['budget']:.2f}", f"out/v3_eval/triggers_final.json: results.final/{lv}.h3_always_on.plandiscrim.budget")
M("HthreeHighUnsafeGap", sgn3r(round(h3["high"]["unsafe"] - h3["high"]["always_on_unsafe"], 4)),
  "out/v3_eval/triggers_final.json: results.final/high.h3_always_on.plandiscrim.unsafe minus .always_on_unsafe")
M("Hone Range".replace(" ", ""), f"{sgn3r(min(c['mean_diff'] for c in H1d))} to {sgn3r(max(c['mean_diff'] for c in H1d))}",
  "out/v3_eval/triggers_final.json: results.final/*.comparisons.plandiscrim_vs_uncertainty_margin.mean_diff")
M("SfourMid", sgn3r(s4["final/mid/plandiscrim"]["diff_vs_frozen"]["mean"]), "out/v3_eval/final/s4_signed.json: results.signed_mse_abstain.final/mid/plandiscrim.diff_vs_frozen.mean")
M("SfourHigh", sgn3r(s4["final/high/plandiscrim"]["diff_vs_frozen"]["mean"]), "out/v3_eval/final/s4_signed.json: results.signed_mse_abstain.final/high/plandiscrim.diff_vs_frozen.mean")
M("NfinalOne", "4{,}903", "report.md section 6.1 (4,903 decisions); not stored in out/v3_eval/triggers_final.json")


# ---- matched-budget table (second final; descriptive) and VLM controls (exploratory)
MU = J("out/v6_wrapup/matched_unsafe.json")
MUF = "out/v6_wrapup/matched_unsafe.json"
BUD = [str(b) for b in MU["budgets"]]
def sg(x):
    return tex_minus(sgn3r(x))
def ci(c):
    return "[" + sg(c[0]) + ", " + sg(c[1]) + "]"
def cell(lv, pair, b):
    return MU["levels"][lv]["same_budget"][pair][b]
L = ["\\setlength{\\tabcolsep}{4pt}", "\\begin{tabular}{@{}llccccc@{}}", "\\toprule",
     " & & \\multicolumn{2}{c}{Unsafe rate} & \\multicolumn{3}{c}{\\texttt{signed} minus other [95\\% CI]} \\\\",
     "\\cmidrule(lr){3-4}\\cmidrule(lr){5-7}",
     "Noise & Calls & \\texttt{signed} & margin & vs margin & vs scene-only & vs frozen \\\\", "\\midrule"]
for i, lv in enumerate(LV):
    if i:
        L.append("\\midrule")
    for b in BUD:
        sm = MU["levels"][lv]["methods"]["signed"][b]["unsafe"]
        mm = MU["levels"][lv]["methods"]["uncertainty_margin"][b]["unsafe"]
        parts = []
        for pair in ("signed-uncertainty_margin", "signed-signed_scene", "signed-frozen"):
            c = cell(lv, pair, b)
            parts.append(sg(c["unsafe_diff"]) + " " + ci(c["unsafe_diff_ci95"]))
        L.append(f"{lv.capitalize() if b == BUD[0] else ''} & {b} & {f3(sm)} & {f3(mm)} & " + " & ".join(parts) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/matched_unsafe.tex", "w").write("\n".join(L) + "\n")

pairs = lambda pr: [(lv, b, cell(lv, pr, b)) for lv in LV for b in BUD]
mg = pairs("signed-uncertainty_margin")
sc = pairs("signed-signed_scene")
assert len(mg) == 12 and all(c["unsafe_diff_ci95"][1] < 0 for _, _, c in mg)
M("MbMarginRange", f"{sg(max(c['unsafe_diff'] for *_, c in mg))} to {sg(min(c['unsafe_diff'] for *_, c in mg))}",
  f"{MUF}: levels.*.same_budget.signed-uncertainty_margin.*.unsafe_diff (smallest to largest gap over 12 cells)")
M("MbMarginN", str(sum(c["unsafe_diff_ci95"][1] < 0 for *_, c in mg)), f"{MUF}: count of 12 cells with CI upper bound below 0")
M("MbSceneLeN", str(sum(c["unsafe_diff"] <= 0 for *_, c in sc)), f"{MUF}: count of 12 signed-signed_scene cells with unsafe_diff <= 0")
sc06 = [c for _, b, c in sc if b == "0.6"]
M("MbSceneGapSix", f"{sg(max(c['unsafe_diff'] for c in sc06))} to {sg(min(c['unsafe_diff'] for c in sc06))}",
  f"{MUF}: signed-signed_scene.0.6.unsafe_diff over levels (smallest to largest gap)")
M("MbSceneHighTenth", sg(cell("high", "signed-signed_scene", "0.1")["unsafe_diff"]), f"{MUF}: levels.high.same_budget.signed-signed_scene.0.1.unsafe_diff")
M("MbFrozenHighTenth", sg(cell("high", "signed-frozen", "0.1")["unsafe_diff"]), f"{MUF}: levels.high.same_budget.signed-frozen.0.1.unsafe_diff")
for lv in ("low", "mid"):
    for pr in ("signed-signed_scene", "signed-frozen"):
        lo, hi = cell(lv, pr, "0.1")["unsafe_diff_ci95"]
        assert lo < 0 < hi, (lv, pr)
assert cell("high", "signed-signed_scene", "0.1")["unsafe_diff_ci95"][0] > 0 and cell("high", "signed-frozen", "0.1")["unsafe_diff_ci95"][0] > 0

VC = J("out/v6_wrapup/vlm_controls_signed.json")
VCF = "out/v6_wrapup/vlm_controls_signed.json"
vc = lambda lv, k: VC["results"][f"final/{lv}"][k]
for lv in LV:
    r, fam, shf, shu = (vc(lv, k) for k in ("real", "family", "shuffle_family", "shuffle"))
    assert abs(r["diff_vs_signed"] - Hv["Q1"]["cells"][lv]["mean_diff"]) < 6e-4
    assert shu["ci95"][0] < 0 < shu["ci95"][1]
    M(f"CtlFamily{lv.capitalize()}", sgn3r(fam["diff_vs_signed"]), f"{VCF}: results.final/{lv}.family.diff_vs_signed")
    M(f"CtlShuffleFam{lv.capitalize()}", sgn3r(shf["diff_vs_signed"]), f"{VCF}: results.final/{lv}.shuffle_family.diff_vs_signed")
shr = [vc(lv, "family")["diff_vs_signed"] / vc(lv, "real")["diff_vs_signed"] for lv in LV]
fam_all = [vc(lv, "family")["diff_vs_signed"] for lv in LV]
M("CtlShuffleMax", f3(max(abs(vc(lv, "shuffle")["diff_vs_signed"]) for lv in LV)), f"{VCF}: max over levels of |shuffle.diff_vs_signed| (all CIs include 0)")
M("CtlFamilyRange", f"{sgn3r(min(fam_all))} to {sgn3r(max(fam_all))}", f"{VCF}: family.diff_vs_signed over levels")
M("CtlShareRange", f"{min(shr):.2f} to {max(shr):.2f}", f"{VCF}: family.diff_vs_signed / real.diff_vs_signed over levels")


# ---- closed loop (PREREG4 final run, seeds 1260-1459)
CL = J("out/v6_closed/final/closed_loop_analysis.json")
CS = J("out/v6_closed/final/summary.json")
CLF, CSF = "out/v6_closed/final/closed_loop_analysis.json", "out/v6_closed/final/summary.json"
cl = lambda lv, k: CL["levels"][lv][k]
HY = CL["hypotheses"]   # script labels L1..L5 are PREREG4's S1, H1, S2, S3, S4
assert CL["verdict"]["primary_H1"] is True and HY["L2"]["passed"] and CL["n_boot"] == 10000
assert not HY["L1"]["passed"] and HY["L3"]["passed"] and not HY["L4"]["passed"] and not HY["L5"]["passed"]
assert [lv for lv in LV if not HY["L5"]["per_level"][lv]] == ["low"]
for lv in LV:
    assert cl(lv, "signed_minus_none_collision")["hi"] < 0 and cl(lv, "signed_minus_always_on_collision")["lo"] > 0
cp = {(r["policy"], r["level"]): r for r in CS["by_policy_level"]}
sg3 = lambda x, nd=3: ("-" if x < 0 else "+") + rh(abs(x), nd)
cwi = lambda x: "$" + sg3(x) + "$"
def cd(lv, k, nd=3):
    c = cl(lv, k)
    return "$" + sg3(c["mean"], nd) + "$ [$" + sg3(c["lo"], nd) + "$, $" + sg3(c["hi"], nd) + "$]"
ok = lambda b: "pass" if b else "fail"
CLR = [
 ("H1", "collision, signed $-$ none", [cd(lv, "signed_minus_none_collision") for lv in LV], ok(HY["L2"]["passed"])),
 ("E1", "collision, signed $-$ always-on", [cd(lv, "signed_minus_always_on_collision") for lv in LV], "estimate"),
 ("S1", "E1 upper bound $<+0.02$", ["$" + sg3(cl(lv, "signed_minus_always_on_collision")["hi"]) + "$" for lv in LV], ok(HY["L1"]["passed"])),
 ("S2", "calls per decision, in [0.55, 0.65]", [f3(cl(lv, "signed_calls_per_decision")) for lv in LV], ok(HY["L3"]["passed"])),
 ("S3", "any event, signed $-$ always-on; upper $<+0.02$", [cd(lv, "signed_minus_always_on_any_event") for lv in LV], ok(HY["L4"]["passed"])),
 ("S4", "odometer (m), signed $-$ always-on; lower $>-2.5$", [cd(lv, "signed_minus_always_on_odometer_m", 2) for lv in LV], ok(HY["L5"]["passed"]) + ", at low only"),
]
L = ["\\setlength{\\tabcolsep}{3pt}", "\\begin{tabular}{@{}llcccl@{}}", "\\toprule", "ID & Quantity & Low & Mid & High & Verdict \\\\", "\\midrule"]
for i, q, v, vd in CLR:
    L.append(f"{i} & {q} & " + " & ".join(v) + f" & {vd} \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/closed_loop.tex", "w").write("\n".join(L) + "\n")

fam = lambda lv, f: cl(lv, "d1_by_family")[f]["mean"]
for lv in LV:
    u = lv.capitalize()
    M(f"ClNone{u}", f3(cp[("none", lv)]["collision"]), f"{CSF}: by_policy_level none/{lv}.collision")
    M(f"ClAlways{u}", f3(cp[("always_on", lv)]["collision"]), f"{CSF}: by_policy_level always_on/{lv}.collision")
    M(f"ClSigned{u}", f3(cp[("signed", lv)]["collision"]), f"{CSF}: by_policy_level signed/{lv}.collision")
    M(f"ClLead{u}", cwi(fam(lv, "lead_brake_cutin")), f"{CLF}: levels.{lv}.d1_by_family.lead_brake_cutin.mean")
    M(f"ClMerge{u}", cwi(fam(lv, "merge_closing_speed")), f"{CLF}: levels.{lv}.d1_by_family.merge_closing_speed.mean")
cr = [cl(lv, "signed_calls_per_decision") / 3 for lv in LV]
M("ClCallRatioRange", f"{rh(min(cr), 2)} to {rh(max(cr), 2)}", f"{CLF}: levels.*.signed_calls_per_decision / 3 (always-on makes 3 calls per decision)")
M("ClSeeds", str(CL["exclusions"]["n_seeds_analysed"]), f"{CLF}: exclusions.n_seeds_analysed")
M("ClEpisodes", f"{cl('low', 'signed_minus_none_collision')['n_episodes']:,}".replace(",", "{,}"), f"{CLF}: levels.low.signed_minus_none_collision.n_episodes (per policy and level)")

with open(f"{T}/numbers.tex", "w") as f:
    f.write("% generated by paper/gen_tables.py; do not edit\n")
    for k, (v, _) in macros.items():
        f.write(f"\\newcommand{{\\num{k}}}{{{v}}}\n")

# ---- audit file
used = {}
for p in glob.glob(f"{R}/paper/sections/*.tex") + [f"{R}/paper/main.tex"]:
    txt = open(p).read()
    for k in macros:
        if f"\\num{k}" in txt:
            used.setdefault(k, []).append(os.path.basename(p))
TYPED = json.load(open(f"{R}/paper/typed_numbers.json")) if os.path.exists(f"{R}/paper/typed_numbers.json") else []
out = ["# Numbers in the paper (for the auditor)", "",
       "Written by `paper/gen_tables.py`. Part A: numbers generated from JSON (macros `\\num...` in `paper/tables/numbers.tex`, and the tables). "
       "Part B: numbers typed in the LaTeX prose, each with the source that holds it (`report.md` = "
       "`research/2026-11-19_learned_selector/deliverables/report/report.md`). Rebuild: `.venv/bin/python paper/gen_tables.py`.", "",
       "## A. Generated from JSON", "", "| macro | value | used in | source file: key |", "|---|---|---|---|"]
for k, (v, s) in macros.items():
    out.append(f"| `\\num{k}` | {v} | {', '.join(used.get(k, ['(unused)']))} | `{s}` |")
out += ["", "Tables: `paper/tables/c1_main.tex` (mean_acc, mean_unsafe per method and level; `final_geom.json` results.final/<lv>.<method>, "
        "and `final_vlm.json` for signed_vlm), `c1_p4.tex` (curve[12] and unsafe_curve[12], i.e. budget 0.6, plus hypotheses.final.P4.cells), "
        "`hypotheses_max.tex` (verdicts computed from the `hypotheses` blocks of `final_geom.json`, `final_vlm.json`, "
        "`out/v3_eval/triggers_final.json` and CIs in `out/v3_eval/final/s4_signed.json`).", "",
        "## B. Typed in the prose", "", "| number | sentence (short) | section | source file and key |", "|---|---|---|---|"]
for n, s, sec, src in TYPED:
    out.append(f"| {n} | {s} | {sec} | {src} |")
open(f"{R}/research/2026-11-27_wrapup/PAPER_NUMBERS.md", "w").write("\n".join(out) + "\n")
print("macros", len(macros), "typed", len(TYPED))
