import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eval_baselines as E
man = json.load(open("out/v2_dataset/manifest.json")); names = man["feature_names"]
agn = [names.index(k) for k in man["agnostic_features"]]
train, test = E.load("out/v2_dataset", "train"), E.load("out/v2_dataset", "val")
seeds_tr = np.array([r["seed"] for r in train]); uniq = np.unique(seeds_tr)
Xtr_all = np.array([r["features"] for r in train]); Xte = np.array([r["features"] for r in test])
lv = "mid"
a0, u0, at, ut, aa, ua = E.tables(test, lv, "correct")
a0t, _, att, _, _, _ = E.tables(train, lv, "correct")
gain_all = np.clip(att - a0t[:, None], 0, 1)
for frac in (0.1, 0.25, 0.5, 1.0):
    res = []
    for rep in range(3):
        pick = np.random.default_rng(rep).choice(uniq, max(2, int(round(frac * len(uniq)))), replace=False)
        m = np.isin(seeds_tr, pick)
        auc = {}
        for name, cols in (("pd", list(range(Xtr_all.shape[1]))), ("sc", agn)):
            pr = E.predict(E.fit_mlp(Xtr_all[m][:, cols], gain_all[m], seed=rep), Xte[:, cols])
            o, t = E.rank_desc(pr.max(axis=1), np.random.default_rng(rep)), pr.argmax(axis=1)
            auc[name] = np.mean([p[0] for p in E.curve(o, t, a0, u0, at, ut)])
        res.append((m.sum(), auc["pd"], auc["sc"]))
        if frac == 1.0: break
    r = np.array(res)
    print(f"train seeds {frac:.2f}: decisions {int(r[:,0].mean()):5d}  selector {r[:,1].mean():.4f}  scene-only {r[:,2].mean():.4f}  gap {np.mean(r[:,1]-r[:,2]):+.4f}")
