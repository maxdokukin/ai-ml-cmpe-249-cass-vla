"""Pre-registered 2026-11-06 07:30 PST, before the expected-gain labels existed.
Q1: what does a selector reach if it knows each tool's expected gain over the noise (8 draws), but not this
    decision's draw? That is a fair ceiling, since no selector can foresee the draw.
Q2: does training the MLP on expected-gain targets beat training on the single-draw targets?
Both are evaluated on the original single-draw labels of val and test, levels low/mid/high, 3 init seeds,
mean accuracy over budgets 0-1. The final split is not used.
Decision rule: adopt expected-gain targets as the default if Q2's difference is positive on both val and test
at all three levels."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eval_baselines as E
eg = {(r["family"], r["seed"], r["t_dec"]): r for r in map(json.loads, open("out/v2_expgain.jsonl"))}
train = E.load("out/v2_dataset", "train")
Xtr = np.array([r["features"] for r in train])
def expt(rows, lv):
    return np.array([[eg[r["family"], r["seed"], r["t_dec"]][lv][t] for t in E.TOOLS] for r in rows])
for split in ("val", "test"):
    test = E.load("out/v2_dataset", split); Xte = np.array([r["features"] for r in test])
    for lv in ("low", "mid", "high"):
        a0, u0, at, ut, _, _ = E.tables(test, lv, "correct")
        a0t, _, att, _, _, _ = E.tables(train, lv, "correct")
        g_single = np.clip(att - a0t[:, None], 0, 1)
        g_exp = np.clip(expt(train, lv) - a0t[:, None], 0, 1)
        ge = expt(test, lv) - a0[:, None]
        res = {"single": [], "expected": [], "ceiling_expected": [], "oracle": []}
        for s in range(3):
            rng = np.random.default_rng(s)
            for name, g in (("single", g_single), ("expected", g_exp)):
                pr = E.predict(E.fit_mlp(Xtr, g, seed=s), Xte)
                res[name].append(np.mean([p[0] for p in E.curve(E.rank_desc(pr.max(axis=1), rng), pr.argmax(axis=1), a0, u0, at, ut)]))
            # fair ceiling: call where the expected gain is largest, never where it is not positive
            best_e, gmax = ge.argmax(axis=1), ge.max(axis=1)
            o = E.rank_desc(gmax, rng); npos = int((gmax > 0).sum())
            res["ceiling_expected"].append(np.mean([E.apply_policy(o[:npos], best_e, a0, u0, at, ut, min(b, npos / len(a0)))[0].mean() for b in E.BUDGETS]))
            fixes = at.max(axis=1) > a0; ob = E.rank_desc(fixes.astype(float), rng); nf = int(fixes.sum())
            res["oracle"].append(np.mean([E.apply_policy(ob[:nf], at.argmax(axis=1), a0, u0, at, ut, min(b, nf / len(a0)))[0].mean() for b in E.BUDGETS]))
        d = np.array(res["expected"]) - np.array(res["single"])
        print(f"{split:4s} {lv:4s} single {np.mean(res['single']):.4f}  expected {np.mean(res['expected']):.4f}  diff {d.mean():+.4f} (min {d.min():+.4f})  "
              f"fair ceiling {np.mean(res['ceiling_expected']):.4f}  noise-seeing oracle {np.mean(res['oracle']):.4f}", flush=True)
