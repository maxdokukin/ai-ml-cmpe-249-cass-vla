"""Pre-registered 2026-11-06 ~05:20 PST: does the selector's lead over the scene-only MLP grow when training
data grows from 210 to 510 seeds? Compare on val, test and final, all levels, 3 init seeds each."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eval_baselines as E
man = json.load(open("out/v2_dataset/manifest.json")); names = man["feature_names"]
agn = [names.index(k) for k in man["agnostic_features"]]
base = E.load("out/v2_dataset", "train"); extra = E.load("out/v2_extra_ds", "train")
for split, src in (("val", "out/v2_dataset"), ("test", "out/v2_dataset"), ("final", "out/v2_final_ds")):
    test = E.load(src, split); Xte = np.array([r["features"] for r in test])
    for lv in ("low", "mid", "high", "mid_los"):
        a0, u0, at, ut, aa, ua = E.tables(test, lv, "correct")
        out = {}
        for tag, train in (("210", base), ("510", base + extra)):
            Xtr = np.array([r["features"] for r in train])
            a0t, _, att, _, _, _ = E.tables(train, lv, "correct")
            gain = np.clip(att - a0t[:, None], 0, 1)
            vals = []
            for s in range(3):
                auc = {}
                for name, cols in (("pd", list(range(Xtr.shape[1]))), ("sc", agn)):
                    pr = E.predict(E.fit_mlp(Xtr[:, cols], gain, seed=s), Xte[:, cols])
                    o, t = E.rank_desc(pr.max(axis=1), np.random.default_rng(s)), pr.argmax(axis=1)
                    auc[name] = np.mean([p[0] for p in E.curve(o, t, a0, u0, at, ut)])
                vals.append((auc["pd"], auc["sc"]))
            v = np.array(vals); out[tag] = (v[:, 0].mean(), v[:, 1].mean(), (v[:, 0] - v[:, 1]).mean(), (v[:, 0] - v[:, 1]).min())
        a, b = out["210"], out["510"]
        print(f"{split:5s} {lv:7s} 210 seeds: sel {a[0]:.4f} scene {a[1]:.4f} gap {a[2]:+.4f} | 510 seeds: sel {b[0]:.4f} scene {b[1]:.4f} gap {b[2]:+.4f} (min {b[3]:+.4f})", flush=True)
