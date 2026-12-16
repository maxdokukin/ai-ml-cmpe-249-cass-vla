"""Write Eshan's paper tables, number macros and one-column figures from the Contribution 2 result files.

Run from anywhere, on the machine that holds out/voi_eval and out/vlm_yesno (Eshan's Mac):
    .venv/bin/python paper/gen_voi.py

Inputs (all under out/):
    voi_eval/final.json            pre-registered final test of the VoI selector, seeds 1160-1259 (PREREG3)
    voi_eval/final_v4_addendum.json  exploratory V4 run (VoI + VLM prior) on the same seeds
    voi_eval/valtest.json          validation and test, seeds 100-399
    voi_eval/val_ablations.json    VoI ablations on validation
    voi_eval/diagnosis.json        why VoI falls short (validation)
    vlm_yesno/eval_val.json, vlm_yesno/eval_final.json  yes/no detectors of the on-device VLM
    vlm_probe/report.json, vlm_dev_fp32/profile.json    prompted-VLM probe and on-device cost
Outputs:
    paper/tables/c2_voi.tex, c2_ablations.tex, hypotheses_voi_rows.tex, numbers_voi.tex
    paper/figures/voi_pareto_mid_1col.pdf, vlm_yesno_1col.pdf
gen_tables.py (Max's) inlines hypotheses_voi_rows.tex into tables/hypotheses_max.tex.
"""
import json
import os
import sys
from decimal import ROUND_HALF_UP, Decimal

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "scripts"))
from make_figures import INK, MUTED, NEUTRAL, plt, style  # noqa: E402

T, F = f"{R}/paper/tables", f"{R}/paper/figures"
J = lambda p: json.load(open(f"{R}/{p}"))
FIN, ADD, VT, AB, DG = ("out/voi_eval/final.json", "out/voi_eval/final_v4_addendum.json", "out/voi_eval/valtest.json",
                        "out/voi_eval/val_ablations.json", "out/voi_eval/diagnosis.json")
YV, YF, PR, PF = "out/vlm_yesno/eval_val.json", "out/vlm_yesno/eval_final.json", "out/vlm_probe/report.json", "out/vlm_dev_fp32/profile.json"
fin, add, vt, ab, dg, yv, yf, pr, pf = (J(p) for p in (FIN, ADD, VT, AB, DG, YV, YF, PR, PF))
LV = ("low", "mid", "high")
BUD = [round(0.05 * i, 2) for i in range(21)]
ib = lambda b: BUD.index(b)


def rh(x, n=3):
    return str(Decimal(repr(round(x, 6))).quantize(Decimal(10) ** -n, rounding=ROUND_HALF_UP))


f3 = rh
sg = lambda x, n=3: rh(0, n) if rh(abs(x), n) == rh(0, n) else ("$-$" if x < 0 else "+") + rh(abs(x), n)   # signed, LaTeX minus
ci = lambda c, n=3: "[" + sg(c[0], n) + ", " + sg(c[1], n) + "]"
pct = lambda x: rh(100 * x, 1) + "\\%"
macros = {}


def M(name, text, src):
    assert name.isalpha(), name
    macros[name] = (text, src)


res = lambda lv, m: fin["results"][f"final/{lv}"][m]
H = fin["hypotheses"]["final"]
assert H["V1"]["status"] == "fail" and H["V2"]["status"] == "fail" and H["V3"]["status"] == "fail" and H["V4"]["status"] == "not run"
assert add["hypotheses"]["final"]["V4"]["status"] == "fail"

# ---- Table: final split, mean accuracy and unsafe rate over budgets
rows = [("signed", "\\texttt{signed} (retrained)"), ("voi", "VoI, abstains at VoI $\\le 0$"), ("voi_budget", "VoI, budget only"),
        ("uncertainty_margin", "ranker margin"), ("always_on", "always-on (3 calls)")]
L = ["\\setlength{\\tabcolsep}{3pt}", "\\begin{tabular}{@{}lcccccc@{}}", "\\toprule",
     " & \\multicolumn{3}{c}{Mean accuracy} & \\multicolumn{3}{c}{Mean unsafe rate} \\\\",
     "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}", "Method & Low & Mid & High & Low & Mid & High \\\\", "\\midrule"]
for m, lab in rows:
    a = [f3(res(lv, m)["mean_acc"]) for lv in LV]
    u = [f3(res(lv, m)["mean_unsafe"]) for lv in LV]
    if m == "always_on":
        L.append("\\midrule")
    L.append(f"{lab} & " + " & ".join(a + u) + " \\\\")
L.append("\\midrule")
for key, lab in (("V1", "VoI $-$ \\texttt{signed} (V1)"), ("V2", "VoI $-$ margin (V2)")):
    L.append(f"{lab} & " + " & ".join(sg(H[key]["cells"][lv]["mean_diff"]) for lv in LV) + " & & & \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/c2_voi.tex", "w").write("\n".join(L) + "\n")

# ---- Table: ablations on validation (variant minus the uniform-prior reference)
ABL = [("fitted_priors", "fitted priors (frozen)"), ("no_depth", "no noise draws"), ("no_light", "no light worlds"),
       ("no_occl_ped", "no occluded pedestrian"), ("no_rear", "no car behind"), ("alternatives_uniform", "first design"),
       ("noise_unaware", "noise-unaware tool answers")]
L = ["\\setlength{\\tabcolsep}{3pt}", "\\begin{tabular}{@{}lccc@{}}", "\\toprule", "Variant $-$ reference & Low & Mid & High \\\\", "\\midrule"]
for k, lab in ABL:
    cells = []
    for lv in LV:
        c = ab["comparisons"][f"val/{lv}"][f"abl_{k}_minus_abl_reference"]
        s = sg(c["mean_diff"])
        if c["ci95"][0] > 0 or c["ci95"][1] < 0:          # interval excludes 0
            s = "\\textbf{" + s + "}"
        cells.append(s)
    L.append(f"{lab} & " + " & ".join(cells) + " \\\\")
L += ["\\bottomrule", "\\end{tabular}"]
open(f"{T}/c2_ablations.tex", "w").write("\n".join(L) + "\n")

# ---- Hypothesis rows V1-V4 (inlined by gen_tables.py into hypotheses_max.tex)
v1 = [H["V1"]["cells"][lv]["mean_diff"] for lv in LV]
HYP = [("V1", "VoI non-inferior to \\texttt{signed} (all levels)", "fail"),
       ("V2", "VoI beats ranker margin (all levels)", "fail"),
       ("V3", "VoI at its own call rate non-inferior to always-on in accuracy and unsafe rate", "fail"),
       ("V4", "VLM prior improves VoI (secondary); a later exploratory run found no gain", "not run")]
L = [f"{i} & {c} & 1160--1259 & {v} \\\\" for i, c, v in HYP]
open(f"{T}/hypotheses_voi_rows.tex", "w").write("\n".join(L) + "\n")

# ---- Macros used in the prose
M("VNfinal", f"{fin['n_test']['final']:,}".replace(",", "{,}"), f"{FIN}: n_test.final")
M("VNtrain", f"{fin['n_train']:,}".replace(",", "{,}"), f"{FIN}: n_train")
M("VoneRange", f"{sg(min(v1))} to {sg(max(v1))}", f"{FIN}: hypotheses.final.V1.cells.*.mean_diff (min, max)")
M("VoneAbsRange", f"{rh(min(abs(x) for x in v1))} to {rh(max(abs(x) for x in v1))}", f"{FIN}: |V1 mean_diff| (min, max)")
for lv in LV:
    u = lv.capitalize()
    for k, nm in (("V1", "Vone"), ("V2", "Vtwo")):
        c = H[k]["cells"][lv]
        M(f"{nm}{u}", sg(c["mean_diff"]), f"{FIN}: hypotheses.final.{k}.cells.{lv}.mean_diff")
        M(f"{nm}CI{u}", ci(c["ci95"]), f"{FIN}: hypotheses.final.{k}.cells.{lv}.ci95")
    c = H["V3"]["cells"][lv]
    M(f"VthreeRate{u}", rh(c["call_rate"], 2), f"{FIN}: hypotheses.final.V3.cells.{lv}.call_rate")
    M(f"VthreeAcc{u}", sg(c["acc_diff"]), f"{FIN}: hypotheses.final.V3.cells.{lv}.acc_diff")
    M(f"VthreeUnsafe{u}", sg(c["unsafe_diff"]), f"{FIN}: hypotheses.final.V3.cells.{lv}.unsafe_diff")
    c = add["comparisons"][f"final/{lv}"]["voi_vlm_minus_voi"]
    M(f"Vfour{u}", sg(c["mean_diff"]), f"{ADD}: comparisons.final/{lv}.voi_vlm_minus_voi.mean_diff")
    M(f"VfourCI{u}", ci(c["ci95"]), f"{ADD}: comparisons.final/{lv}.voi_vlm_minus_voi.ci95")
    M(f"HarmVoi{u}", pct(res(lv, "voi")["harm"]["0.3"]), f"{FIN}: results.final/{lv}.voi.harm['0.3']")
    M(f"HarmSigned{u}", pct(res(lv, "signed")["harm"]["0.3"]), f"{FIN}: results.final/{lv}.signed.harm['0.3']")
    M(f"AurocVoi{u}", rh(dg["levels"][lv]["auroc_maxvoi_any_gain"], 2), f"{DG}: levels.{lv}.auroc_maxvoi_any_gain")
    M(f"AurocMargin{u}", rh(dg["levels"][lv]["auroc_neg_margin_any_gain"], 2), f"{DG}: levels.{lv}.auroc_neg_margin_any_gain")
v2u = [H["V2"]["cells"][lv]["ci95"][1] for lv in LV]
v2l = [H["V2"]["cells"][lv]["ci95"][0] for lv in LV]
assert all(lo < 0 < hi for lo, hi in zip(v2l, v2u))
for b, nm in ((0.1, "Tenth"), (1.0, "One")):
    M(f"VoiMid{nm}", f3(res("mid", "voi")["curve"][ib(b)]), f"{FIN}: results.final/mid.voi.curve[budget {b}]")
    M(f"MarginMid{nm}", f3(res("mid", "uncertainty_margin")["curve"][ib(b)]), f"{FIN}: results.final/mid.uncertainty_margin.curve[budget {b}]")
for m, nm in (("voi", "Voi"), ("signed", "Signed"), ("uncertainty_margin", "Margin"), ("always_on", "Always")):
    M(f"Val{nm}Mid", f3(vt["results"]["val/mid"][m]["mean_acc"]), f"{VT}: results.val/mid.{m}.mean_acc")
M("ValUniformMid", f3(vt["results"]["val/mid"]["voi_uniform"]["mean_acc"]), f"{VT}: results.val/mid.voi_uniform.mean_acc")
uni = [vt["results"][f"val/{lv}"]["voi"]["mean_acc"] - vt["results"][f"val/{lv}"]["voi_uniform"]["mean_acc"] for lv in LV]
M("ValUniformGapRange", f"{rh(min(uni))} to {rh(max(uni))}", f"{VT}: val/*.voi.mean_acc - voi_uniform.mean_acc (min, max)")
M("BaseCorrect", pct(dg["levels"]["mid"]["base_correct_rate"]), f"{DG}: levels.mid.base_correct_rate (same at every level)")
sp = [x for lv in LV for x in dg["levels"][lv]["spearman_per_tool"]]
M("SpearmanRange", f"{rh(min(sp), 2)} to {rh(max(sp), 2)}", f"{DG}: levels.*.spearman_per_tool (min, max)")
M("ToolOptVoiMid", pct(dg["levels"]["mid"]["tool_optimal_when_gain"]), f"{DG}: levels.mid.tool_optimal_when_gain")
M("ToolOptSignedMid", pct(vt["results"]["val/mid"]["signed"]["tool_optimal"]), f"{VT}: results.val/mid.signed.tool_optimal")
pri = fin["voi_configs"]["voi"]["priors"]
for k, nm in (("occl_static", "Veh"), ("occl_ped", "Ped"), ("light", "Light"), ("rear", "Rear")):
    M(f"Prior{nm}", rh(pri[k], 3), f"{FIN}: voi_configs.voi.priors.{k}")
tot = pri["null"] + pri["occl_static"] + pri["occl_ped"] + pri["light"]      # components when all hidden events are possible
M("ShareRed", rh(pri["light"] / tot / 2, 2), f"{FIN}: priors.light / (null + occl_static + occl_ped + light) / 2 (red half of the light worlds)")
# on-device VLM
q = yv["questions"]
M("AucRedVal", rh(q["red_light vs red_light"]["auroc"]), f"{YV}: questions['red_light vs red_light'].auroc")
M("AucRedFam", rh(q["red_light vs red_light"]["by_family"]["ambiguous_light"], 2), f"{YV}: ...red_light.by_family.ambiguous_light")
M("AucPedVal", rh(q["pedestrian vs pedestrian"]["auroc"], 2), f"{YV}: questions['pedestrian vs pedestrian'].auroc")
M("AucHidVal", rh(q["hidden vs hidden"]["auroc"], 2), f"{YV}: questions['hidden vs hidden'].auroc")
M("AucHidValCI", "[" + rh(q["hidden vs hidden"]["ci95"][0], 2) + ", " + rh(q["hidden vs hidden"]["ci95"][1], 2) + "]", f"{YV}: ...hidden.ci95")
M("AucHidFinal", rh(yf["questions"]["hidden vs hidden"]["auroc"], 2), f"{YF}: questions['hidden vs hidden'].auroc")
M("AucRedFinal", rh(yf["questions"]["red_light vs red_light"]["auroc"]), f"{YF}: questions['red_light vs red_light'].auroc")
M("AucPedFinal", rh(yf["questions"]["pedestrian vs pedestrian"]["auroc"], 2), f"{YF}: questions['pedestrian vs pedestrian'].auroc")
M("YesNoN", f"{yv['n']:,}".replace(",", "{,}"), f"{YV}: n")
rp = pr["replies"]
assert rp["query_counts"] == {"none": rp["n"] - rp.get("parse_errors", 0)} or list(rp["query_counts"]) == ["none"], rp["query_counts"]
M("ProbeN", f"{rp['n']:,}".replace(",", "{,}"), f"{PR}: replies.n")
M("ProbeDistinct", str(rp["distinct_replies"]), f"{PR}: replies.distinct_replies")
M("ProbeTemplate", str(rp["template_copies"]), f"{PR}: replies.template_copies")
M("ProbeLightAcc", pct(pr["light"]["accuracy"]), f"{PR}: light.accuracy")
nl = pr["light"]["no_light_families"]
assert nl["answered_green"] == nl["n"]
M("ProbeNoLight", str(nl["n"]), f"{PR}: light.no_light_families.n (all answered green)")
p16, r16 = J("out/vlm_dev/profile.json"), J("out/vlm_probe/report_fp16.json")
M("VlmMemHalf", rh(p16["peak_memory_gb"], 1), "out/vlm_dev/profile.json: peak_memory_gb (float16 vision tower)")
M("NanFrames", str(r16["nan_embeddings"]["n"]), "out/vlm_probe/report_fp16.json: nan_embeddings.n")
M("VlmEmbed", rh(pf["embed"]["mean_s"], 2), f"{PF}: embed.mean_s")
M("VlmAsk", rh(pf["ask"]["mean_s"], 2), f"{PF}: ask.mean_s")
M("VlmMem", rh(pf["peak_memory_gb"], 1), f"{PF}: peak_memory_gb")
lat = dg["latency_s"]
M("LatVoi", rh(lat["VoI selector (per decision, per noise level)"], 2), f"{DG}: latency_s['VoI selector (per decision, per noise level)']")
M("LatMlp", "$" + f"{lat['Learned selector (MLP forward pass)']:.1e}".replace("e-0", "\\times 10^{-") + "}$",
  f"{DG}: latency_s['Learned selector (MLP forward pass)']")

with open(f"{T}/numbers_voi.tex", "w") as f:
    f.write("% generated by paper/gen_voi.py; do not edit\n")
    for k, (v, _) in macros.items():
        f.write(f"\\newcommand{{\\num{k}}}{{{v}}}\n")
with open(f"{R}/paper/numbers_voi_sources.md", "w") as f:
    f.write("# Contribution 2 numbers in the paper\n\nWritten by `paper/gen_voi.py`. Each macro `\\num<name>` in "
            "`paper/tables/numbers_voi.tex` and the file and key it comes from.\n\n| macro | value | source |\n|---|---|---|\n")
    for k, (v, s) in macros.items():
        f.write(f"| `\\num{k}` | {v} | `{s}` |\n")

# ---- Figure: accuracy against calls per decision at mid noise, final split (one column)
plt.rcParams.update({"font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6})
SER = [("signed", "signed (learned)", "#2a78d6", "-", "o"), ("voi", "VoI, abstains at VoI ≤ 0", "#e34948", "-", "s"),
       ("voi_budget", "VoI, budget only", "#e34948", (0, (4, 1.5)), None), ("uncertainty_margin", "ranker margin", "#1baf7a", "-.", "^")]
fig, ax = plt.subplots(figsize=(3.45, 2.25))
style(ax)
per = fin["results"]["final/mid"]
for m, lab, col, ls, mk in SER:
    ax.plot(BUD, per[m]["curve"], color=col, linestyle=ls, linewidth=1.2, marker=mk, markersize=2.5, markevery=2, label=lab)
ax.axhline(per["always_on"]["mean_acc"], color=NEUTRAL, linewidth=0.9, linestyle=":", label="always-on (3 calls)")
ax.set_xlabel("calls per decision (budget)", color=MUTED)
ax.set_ylabel("decision accuracy", color=MUTED)
ax.set_xlim(0, 1.0)
ax.legend(loc="lower right", frameon=False)
fig.tight_layout(pad=0.3)
fig.savefig(f"{F}/voi_pareto_mid_1col.pdf")
plt.close(fig)

# ---- Figure: yes/no detector AUROC, overall with 95% CI and within family (one column)
QS = [("red_light vs red_light", "red or yellow light?", "ambiguous_light"), ("pedestrian vs pedestrian", "pedestrian?", None),
      ("hidden vs hidden", "road hidden behind\na stopped vehicle?", None)]
fig, ax = plt.subplots(figsize=(3.45, 1.6))
style(ax)
ax.grid(axis="x", color="#e6e5e0", linewidth=0.6)
ax.grid(axis="y", visible=False)
for i, (k, lab, _) in enumerate(QS):
    y = len(QS) - 1 - i
    for ev, dy, col, mk, nm in ((yv, 0.13, "#6250d6", "o", "validation"), (yf, -0.13, "#2a78d6", "s", "final split")):
        v = ev["questions"][k]
        ax.errorbar(v["auroc"], y + dy, xerr=[[v["auroc"] - v["ci95"][0]], [v["ci95"][1] - v["auroc"]]], fmt=mk, color=col,
                    markersize=3, elinewidth=1, capsize=1.5, label=nm if i == 0 else None)
    fam = {f: a for f, a in yv["questions"][k]["by_family"].items() if a is not None}
    for j, (f, a) in enumerate(sorted(fam.items())):
        ax.plot(a, y + 0.13, marker="x", color=INK, markersize=3.5, linestyle="none", label="validation, one family" if (k == "hidden vs hidden" and j == 0) else None)
ax.axvline(0.5, color=MUTED, linewidth=0.6, linestyle=":")
ax.set_yticks(range(len(QS)))
ax.set_yticklabels([lab for _, lab, _ in reversed(QS)])
ax.set_xlim(0.38, 1.03)
ax.set_ylim(-0.5, len(QS) - 0.5)
ax.set_xlabel("AUROC of P(Yes) (0.5 = chance)", color=MUTED)
h, l = ax.get_legend_handles_labels()
order = [l.index(x) for x in ("validation", "final split", "validation, one family")]
ax.legend([h[i] for i in order], [l[i] for i in order], loc="upper center", bbox_to_anchor=(0.36, -0.30), ncol=3, frameon=False, handletextpad=0.2, columnspacing=0.9)
fig.tight_layout(pad=0.3)
fig.savefig(f"{F}/vlm_yesno_1col.pdf")
plt.close(fig)
print("macros", len(macros), "->", T, F)
