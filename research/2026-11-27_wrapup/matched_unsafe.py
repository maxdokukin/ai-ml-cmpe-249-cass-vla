"""Matched-budget accuracy and oracle-unsafe rates on the second final (seeds 1060-1159), descriptive.

Re-derives per-decision results with the frozen code of run2/experiments/final.py (same data, init seeds, tie-breaking) and
compares with out/v4_eval/final_{geom,vlm}.json. No hyperparameter is changed.
  python matched_unsafe.py geom|vlm|merge
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEL = os.path.join(HERE, "..", "2026-11-19_learned_selector", "run2", "experiments")
sys.path.insert(0, SEL)
import final as F  # noqa: E402

M, E, T, X, ROOT = F.M, F.E, F.T, F.X, F.ROOT
OUT = ROOT + "/out/v6_wrapup/"
BUDGETS = (0.1, 0.3, 0.6, 1.0)
RUNS = dict(geom=["signed", "frozen", "signed_scene", "uncertainty_margin", "always_on"], vlm=["signed", "signed_vlm"])
EMBED = [ROOT + "/out/" + p for p in ("vlm_main/embed.npz", "vlm_extra/embed.npz", "vlm_v3/embed.npz")]


def derive(kind):
    methods = RUNS[kind]
    D = ROOT + "/out/"
    train_dirs = ("v2_dataset", "v2_extra_ds", "v3_extra_ds")
    expg = ("v2_expgain.jsonl", "v2_extra_expgain.jsonl", "v3_extra_expgain.jsonl", "v4_final_expgain.jsonl")
    vlm = kind == "vlm"
    ctx = M.Ctx(train_dirs, expg, vlm=EMBED if vlm else None, test_dir="v4_final_ds", split_names=("final",), strict_vlm=vlm)
    man = json.load(open(D + "v2_dataset/manifest.json"))
    ctx.margin = man["feature_names"].index("margin")
    stored = json.load(open(D + f"v4_eval/final_{kind}.json"))
    res, maxdev = {}, 0.0
    for lv in F.LEVELS:
        egt = ctx.gains(lv)
        a0t = E.tables(ctx.train, lv, "correct")[0]
        tr_best = int(np.argmax(np.clip(egt, 0, 1).mean(axis=0)))
        cache = {}
        cell = ctx.cells[("final", lv)]
        seeds = cell.seeds
        aa_, ua_ = E.tables(ctx.splits["final"], lv, "correct")[4:6]
        per = {}
        for name in methods:
            if name == "always_on":
                continue
            runs = F.run_method(name, ctx, lv, egt, cache, tr_best)["final"]
            per[name] = {}
            for b in BUDGETS:
                bi = int(np.where(np.isclose(E.BUDGETS, b))[0][0])
                acc, uns, rate = F.at_budget(cell, runs, bi)
                per[name][b] = (acc, uns, rate)
                st = stored["results"][f"final/{lv}"][name]
                maxdev = max(maxdev, abs(round(float(acc.mean()), 4) - st["curve"][bi]), abs(round(float(uns.mean()), 4) - st["unsafe_curve"][bi]))
        tag = f"final/{lv}"
        PAIRS = [("signed", "uncertainty_margin"), ("signed", "signed_scene"), ("signed", "frozen"), ("signed_vlm", "signed")]
        same = {}
        for m1, m2 in PAIRS:
            if m1 in per and m2 in per:
                same[f"{m1}-{m2}"] = {}
                for b in BUDGETS:
                    da, du = per[m1][b][0] - per[m2][b][0], per[m1][b][1] - per[m2][b][1]
                    same[f"{m1}-{m2}"][str(b)] = dict(
                        acc_diff=round(float(da.mean()), 4), acc_diff_ci95=F.ci(da, seeds),
                        unsafe_diff=round(float(du.mean()), 4), unsafe_diff_ci95=F.ci(du, seeds))
        res[lv] = dict(same_budget=same, n_decisions=int(len(seeds)), n_seeds=int(len(set(seeds.tolist()))),
                       always_on=dict(acc=round(float(aa_.mean()), 4), unsafe=round(float(ua_.mean()), 4), calls_per_decision=3), methods={})
        for name, pb in per.items():
            res[lv]["methods"][name] = {}
            for b, (acc, uns, rate) in pb.items():
                da, du = acc - aa_, uns - ua_
                res[lv]["methods"][name][str(b)] = dict(
                    acc=round(float(acc.mean()), 4), unsafe=round(float(uns.mean()), 4), call_rate=round(rate, 4),
                    acc_diff=round(float(da.mean()), 4), acc_diff_ci95=F.ci(da, seeds),
                    unsafe_diff=round(float(du.mean()), 4), unsafe_diff_ci95=F.ci(du, seeds))
        print(kind, lv, "done", flush=True)
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(kind=kind, max_abs_dev_vs_stored_curve=maxdev, levels=res), open(OUT + f"_matched_{kind}.json", "w"), indent=1)
    print("max abs deviation vs stored curves:", maxdev)


def merge():
    g, v = (json.load(open(OUT + f"_matched_{k}.json")) for k in ("geom", "vlm"))
    out = dict(note="descriptive, on the second final (seeds 1060-1159); budgets 0.1/0.3/1.0 not pre-registered, 0.6 is P4's budget",
               budgets=BUDGETS, ci="95% paired seed bootstrap, 1000 resamples (eval_baselines.seed_boot, rng 0), difference to always_on",
               max_abs_dev_vs_stored_curve=dict(geom=g["max_abs_dev_vs_stored_curve"], vlm=v["max_abs_dev_vs_stored_curve"]), levels={})
    for lv in F.LEVELS:
        a = g["levels"][lv]
        sb = dict(a["same_budget"]); sb.update(v["levels"][lv]["same_budget"])
        entry = dict(same_budget=sb, n_decisions=a["n_decisions"], n_seeds=a["n_seeds"], always_on=a["always_on"], methods=dict(a["methods"]))
        for k, val in v["levels"][lv]["methods"].items():
            entry["methods"]["vlm_run/" + k if k in entry["methods"] else k] = val
        out["levels"][lv] = entry
    json.dump(out, open(OUT + "matched_unsafe.json", "w"), indent=1)
    L = ["# Matched-budget unsafe rates, second final (seeds 1060-1159)", "",
         "Descriptive, on the second final. Budget 0.6 is P4's budget (chosen post hoc on the first final); budgets 0.1, 0.3 and 1.0 are not pre-registered.",
         "Budget = fraction of decisions where a tool is called, so 0.6 = 0.6 calls per decision; always-on makes 3 calls per decision. "
         "`unsafe` is the oracle-unsafe rate of the chosen candidate. Differences are method minus always-on; brackets are 95% paired seed-bootstrap CIs (1,000 resamples).",
         "Always-on is the same row in every budget block. `signed (VLM run)` is the same `signed` re-derived in the VLM run (identical to `signed`).", ""]
    names = {"vlm_run/signed": "signed (VLM run)"}
    for lv in F.LEVELS:
        e = out["levels"][lv]
        L += [f"## {lv} noise (always-on: acc {e['always_on']['acc']:.4f}, unsafe {e['always_on']['unsafe']:.4f}, 3 calls)", "",
              "| budget | method | acc | acc diff [CI] | unsafe | unsafe diff [CI] |", "|---|---|---|---|---|---|"]
        for b in BUDGETS:
            for m, d in e["methods"].items():
                r = d[str(b)]
                L.append(f"| {b} | {names.get(m, m)} | {r['acc']:.3f} | {r['acc_diff']:+.3f} [{r['acc_diff_ci95'][0]:+.3f}, {r['acc_diff_ci95'][1]:+.3f}] | "
                         f"{r['unsafe']:.3f} | {r['unsafe_diff']:+.3f} [{r['unsafe_diff_ci95'][0]:+.3f}, {r['unsafe_diff_ci95'][1]:+.3f}] |")
        L.append("")
    def cell(d):
        return f"{d['unsafe_diff']:+.3f} [{d['unsafe_diff_ci95'][0]:+.3f}, {d['unsafe_diff_ci95'][1]:+.3f}]"
    C = ["## Same-budget comparison (compact)", "",
         "Unsafe = oracle-unsafe rate of the chosen candidate; diff = signed minus the other method at the same budget, 95% paired seed-bootstrap CI. Descriptive, second final.", "",
         "| level | budget | signed unsafe | margin unsafe | signed - margin [CI] | scene unsafe | signed - scene [CI] |", "|---|---|---|---|---|---|---|"]
    notlower = []
    for lv in F.LEVELS:
        e = out["levels"][lv]
        for b in BUDGETS:
            ms = e["methods"]
            sg, mg, sc = ms["signed"][str(b)], ms["uncertainty_margin"][str(b)], ms["signed_scene"][str(b)]
            dm, ds = e["same_budget"]["signed-uncertainty_margin"][str(b)], e["same_budget"]["signed-signed_scene"][str(b)]
            C.append(f"| {lv} | {b} | {sg['unsafe']:.3f} | {mg['unsafe']:.3f} | {cell(dm)} | {sc['unsafe']:.3f} | {cell(ds)} |")
            if dm["unsafe_diff_ci95"][1] >= 0:
                notlower.append((lv, b, dm["unsafe_diff"], dm["unsafe_diff_ci95"]))
    C += ["", "## Same-budget comparison (full: unsafe and accuracy, all four pairs)", "",
          "| level | budget | pair | acc diff [CI] | unsafe diff [CI] |", "|---|---|---|---|---|"]
    for lv in F.LEVELS:
        for pr, d in out["levels"][lv]["same_budget"].items():
            for b in BUDGETS:
                r = d[str(b)]
                C.append(f"| {lv} | {b} | {pr.replace('-', ' - ')} | {r['acc_diff']:+.3f} [{r['acc_diff_ci95'][0]:+.3f}, {r['acc_diff_ci95'][1]:+.3f}] | {cell(r)} |")
    C.append("")
    out["signed_not_lower_than_margin_on_unsafe"] = notlower
    json.dump(out, open(OUT + "matched_unsafe.json", "w"), indent=1)
    open(HERE + "/MATCHED_UNSAFE.md", "w").write("\n".join(L[:1] + [""] + ["SUMMARY_PLACEHOLDER", ""] + C + L[1:]))
    print("wrote")


if __name__ == "__main__":
    merge() if sys.argv[1] == "merge" else derive(sys.argv[1])
