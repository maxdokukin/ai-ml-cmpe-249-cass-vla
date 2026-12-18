"""Val split only. Split the gap between the selector MLP and the oracle selector into 'when to call' and
'which tool': swap in the oracle's order or the oracle's tool, one at a time. Trained on the 210 train seeds."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eval_baselines as E
train = E.load("out/v2_dataset", "train"); val = E.load("out/v2_dataset", "val")
Xtr = np.array([r["features"] for r in train]); Xte = np.array([r["features"] for r in val])
fams = np.array([r["family"] for r in val])
for lv in ("low", "mid", "high"):
    a0, u0, at, ut, _, _ = E.tables(val, lv, "correct")
    a0t, _, att, _, _, _ = E.tables(train, lv, "correct")
    gain = np.clip(att - a0t[:, None], 0, 1)
    best = at.argmax(axis=1); fixes = at.max(axis=1) > a0
    _, _, atp, _, _, _ = E.tables(val, "perfect", "correct")
    res = {k: [] for k in ("mlp", "mlp_order+perfect_tool", "mlp_order+best_tool", "oracle_order+mlp_tool", "noise_free_oracle", "oracle")}
    half = {k: [] for k in res}
    for s in range(3):
        pr = E.predict(E.fit_mlp(Xtr, gain, seed=s), Xte)
        rng = np.random.default_rng(s)
        mo, mt = E.rank_desc(pr.max(axis=1), rng), pr.argmax(axis=1)
        pt = np.where(atp.max(axis=1, keepdims=True) > 0, pr + 10 * atp, pr).argmax(axis=1)
        fo = E.rank_desc((atp.max(axis=1) > a0).astype(float), rng)
        oo = E.rank_desc(fixes.astype(float), rng)
        for k, (o, t) in dict(mlp=(mo, mt), **{"mlp_order+perfect_tool": (mo, pt), "mlp_order+best_tool": (mo, best), "oracle_order+mlp_tool": (oo, mt), "noise_free_oracle": (fo, pt), "oracle": (oo, best)}).items():
            c = E.curve(o, t, a0, u0, at, ut)
            res[k].append(np.mean([p[0] for p in c])); half[k].append(c[int(np.where(E.BUDGETS == 0.5)[0][0])][0])
        # how often the MLP's tool is one that fixes the decision, among decisions some tool fixes
        tool_ok = (at[np.arange(len(a0)), mt] > a0)[fixes].mean()
    print(f"{lv:5s} fixable at zero noise {(atp.max(axis=1) > a0).mean():.3f} fixable {fixes.mean():.3f}  mlp tool fixes a fixable decision {tool_ok:.3f}")
    for k in res:
        print(f"   {k:24s} mean over budgets {np.mean(res[k]):.4f}   at 0.5 calls {np.mean(half[k]):.4f}")
