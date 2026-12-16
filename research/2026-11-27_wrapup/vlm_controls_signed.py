"""VLM controls on the signed selector (exploratory, second final, seeds 1060-1159).

Trains signed_vlm exactly as final.py does (Ctx from exp2.py), changing only the VLM block of the train and test
rows. Controls follow scripts/eval_vlm.py: the train block and the test block are each changed on their own, with
rng = default_rng(len(rows)). Run from anywhere:  python vlm_controls_signed.py
"""
import json
import os
import sys

import numpy as np

ROOT = "/home/user/CASS-VLA"
sys.path.insert(0, ROOT + "/research/2026-11-19_learned_selector/run2/experiments")
import exp2 as M  # noqa: E402

X, E = M.X, M.E
LEVELS = M.LEVELS
D = ROOT + "/out/"
VARIANTS = ("real", "shuffle", "shuffle_family", "family")


def control(V, rows, kind, families):
    V = V.copy()
    fam = np.array([r["family"] for r in rows])
    rng = np.random.default_rng(len(rows))
    if kind == "shuffle":
        V = V[rng.permutation(len(V))]
    elif kind == "shuffle_family":
        for f in families:
            i = np.flatnonzero(fam == f)
            V[i] = V[rng.permutation(i)]
    elif kind == "family":
        V = (fam[:, None] == np.array(families)[None, :]).astype(float)
    return V


def main():
    ctx = M.Ctx(("v2_dataset", "v2_extra_ds", "v3_extra_ds"), ("v2_expgain.jsonl", "v2_extra_expgain.jsonl", "v3_extra_expgain.jsonl", "v4_final_expgain.jsonl"),
                vlm=[D + "vlm_main/embed.npz", D + "vlm_extra/embed.npz", D + "vlm_v3/embed.npz"], test_dir="v4_final_ds",
                split_names=("final",), strict_vlm=True)
    assert len(ctx.train) == 34718 and len(ctx.splits["final"]) == 4922
    man = json.load(open(D + "v2_dataset/manifest.json"))
    ctx.margin = man["feature_names"].index("margin")
    realV = ctx.V
    families = sorted({r["family"] for r in ctx.train})
    out = dict(label="exploratory, on the second final (seeds 1060-1159, seen); not pre-registered", n_train=len(ctx.train),
               controls_follow="scripts/eval_vlm.py: train and test blocks changed separately, rng=default_rng(len(rows))", results={})

    def run(fs, tag, cache, lv, egt):
        runs = {"final": []}
        for sd in X.SEEDS:
            o, _ = M.mk_signed(fs)(ctx, lv, egt, sd, cache)
            runs["final"].append(o["final"])
        r = X.evaluate(ctx.cells[("final", lv)], runs["final"])
        print(lv, tag, r["mean_acc"], flush=True)
        return r["mean_acc"], r["_dec"]

    for lv in LEVELS:
        egt = ctx.gains(lv)
        seeds = ctx.cells[("final", lv)].seeds
        acc0, dec0 = run("plandiscrim", "signed", {}, lv, egt)
        cell = {"signed": dict(mean_acc=round(float(acc0), 4))}
        for v in VARIANTS:
            ctx.V = (lambda rows, v=v: control(realV(rows), rows, v, families)) if v != "real" else realV
            if hasattr(ctx, "_gv"):
                del ctx._gv
            acc, dec = run("geom_vlm", v, {}, lv, egt)
            d = dec - dec0
            cell[v] = dict(mean_acc=round(float(acc), 4), diff_vs_signed=round(float(d.mean()), 4),
                           ci95=E.seed_boot(d, seeds, np.random.default_rng(0)))
        out["results"][f"final/{lv}"] = cell
    ref = json.load(open(D + "v4_eval/final_vlm.json"))["results"]
    out["reproduction"] = {}
    for lv in LEVELS:
        c = out["results"][f"final/{lv}"]
        r = ref[f"final/{lv}"]
        out["reproduction"][lv] = dict(signed=(c["signed"]["mean_acc"], r["signed"]["mean_acc"]), real=(c["real"]["mean_acc"], r["signed_vlm"]["mean_acc"]),
                                       ok=bool(abs(c["signed"]["mean_acc"] - r["signed"]["mean_acc"]) <= 1e-4 and abs(c["real"]["mean_acc"] - r["signed_vlm"]["mean_acc"]) <= 1e-4))
    os.makedirs(D + "v6_wrapup", exist_ok=True)
    json.dump(out, open(D + "v6_wrapup/vlm_controls_signed.json", "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print(json.dumps(out["reproduction"]))


if __name__ == "__main__":
    main()
