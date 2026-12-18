"""Pre-registered 2026-11-06 07:45 PST, before the extra sweep's expected-gain labels existed.
With both changes that helped (510 training seeds, expected-gain targets), how far is the selector MLP from the
fair ceiling, and does its lead over the scene-only MLP grow? Val and test, low/mid/high, 3 init seeds, mean
accuracy over budgets 0-1. Per family at mid noise: selector, scene-only and fair ceiling. Final split unused."""
import json, sys
import numpy as np
sys.path.insert(0, "scripts")
import eval_baselines as E
eg = {}
for path in ("out/v2_expgain.jsonl", "out/v2_extra_expgain.jsonl"):
    eg.update({(r["family"], r["seed"], r["t_dec"]): r for r in map(json.loads, open(path))})
man = json.load(open("out/v2_dataset/manifest.json")); agn = [man["feature_names"].index(k) for k in man["agnostic_features"]]
base = E.load("out/v2_dataset", "train"); big = base + E.load("out/v2_extra_ds", "train")
def expt(rows, lv):
    return np.array([[eg[r["family"], r["seed"], r["t_dec"]][lv][t] for t in E.TOOLS] for r in rows])
def acc(o, t, a0, u0, at, ut, m=None):
    return np.mean([(x if m is None else x[m]).mean() for x in (E.apply_policy(o, t, a0, u0, at, ut, b)[0] for b in E.BUDGETS)])
for split in ("val", "test"):
    test = E.load("out/v2_dataset", split); Xte = np.array([r["features"] for r in test]); fams = np.array([r["family"] for r in test])
    for lv in ("low", "mid", "high"):
        a0, u0, at, ut, _, _ = E.tables(test, lv, "correct")
        ge = expt(test, lv) - a0[:, None]; gmax = ge.max(axis=1); npos = int((gmax > 0).sum())
        res, fam = {}, {}
        for arm, train, target in (("210 single", base, "single"), ("510 expected", big, "expected")):
            Xtr = np.array([r["features"] for r in train]); a0t, _, att, _, _, _ = E.tables(train, lv, "correct")
            g = np.clip((att if target == "single" else expt(train, lv)) - a0t[:, None], 0, 1)
            for name, cols in (("sel", list(range(Xtr.shape[1]))), ("scene", agn)):
                v, pf = [], []
                for s in range(3):
                    pr = E.predict(E.fit_mlp(Xtr[:, cols], g, seed=s), Xte[:, cols]); rng = np.random.default_rng(s)
                    o, t = E.rank_desc(pr.max(axis=1), rng), pr.argmax(axis=1)
                    v.append(acc(o, t, a0, u0, at, ut)); pf.append({f: acc(o, t, a0, u0, at, ut, fams == f) for f in np.unique(fams)})
                res[arm, name] = np.mean(v); fam[arm, name] = {f: np.mean([p[f] for p in pf]) for f in pf[0]}
        o = E.rank_desc(gmax, np.random.default_rng(0)); be = ge.argmax(axis=1)
        ceil = np.mean([E.apply_policy(o[:npos], be, a0, u0, at, ut, min(b, npos / len(a0)))[0].mean() for b in E.BUDGETS])
        cf = {f: np.mean([E.apply_policy(o[:npos], be, a0, u0, at, ut, min(b, npos / len(a0)))[0][fams == f].mean() for b in E.BUDGETS]) for f in np.unique(fams)}
        line = "  ".join(f"{a}: sel {res[a, 'sel']:.4f} scene {res[a, 'scene']:.4f} lead {res[a, 'sel'] - res[a, 'scene']:+.4f}" for a in ("210 single", "510 expected"))
        print(f"{split:4s} {lv:4s} {line}  fair ceiling {ceil:.4f}", flush=True)
        if lv == "mid":
            for f in sorted(cf):
                print(f"     {f:24s} no tool {a0[fams == f].mean():.3f}  scene {fam['510 expected', 'scene'][f]:.3f}  sel {fam['510 expected', 'sel'][f]:.3f}  fair ceiling {cf[f]:.3f}", flush=True)
