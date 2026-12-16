"""Pre-registered analysis of the closed-loop final run (PREREG4.md).

    python scripts/closed_loop_analysis.py out/v6_closed/final --l5-margin <metres>
    python scripts/closed_loop_analysis.py out/v6_closed/dev --project-seeds 200

Reads only <run dir>/*.jsonl. Seed-clustered paired bootstrap, 95% percentile, 10,000 resamples, rng seed 20261128.
"""
import argparse
import glob
import json
import os

import numpy as np

LEVELS = ("low", "mid", "high")
FAMILIES = ("ambiguous_light", "lane_blockage", "lead_brake_cutin", "merge_closing_speed", "occluded_cross_traffic", "occluded_pedestrian")
N_BOOT = 10_000
RNG_SEED = 20261128
ALPHA = 0.05
MARGIN_SAFETY = 0.02
CALLS_BAND = (0.55, 0.65)
LATE_S = 1.0


def load(directory):
    paths = sorted(glob.glob(os.path.join(directory, "*.jsonl")))
    if not paths:
        raise SystemExit(f"no *.jsonl in {directory}")
    return [json.loads(line) for p in paths for line in open(p) if line.strip()]


def index(eps):
    idx = {}
    for e in eps:
        k = (e["family"], int(e["seed"]), e["policy"], e["level"])
        if k in idx:
            raise SystemExit(f"duplicate episode row {k}")
        idx[k] = e
    return idx


def bootstrap(pairs, n_boot=N_BOOT, rng_seed=RNG_SEED):
    """pairs: list of (seed, value). Resample seeds with replacement; each draw takes all of that seed's pairs.
    Statistic: mean over the pooled episodes of the drawn seeds. Returns dict(mean, lo, hi, n_seeds, n_episodes)."""
    if not pairs:
        return dict(mean=None, lo=None, hi=None, n_seeds=0, n_episodes=0)
    seeds = sorted({s for s, _ in pairs})
    pos = {s: i for i, s in enumerate(seeds)}
    sums, cnts = np.zeros(len(seeds)), np.zeros(len(seeds))
    for s, v in pairs:
        sums[pos[s]] += v
        cnts[pos[s]] += 1
    rng = np.random.default_rng(rng_seed)
    idx = rng.integers(0, len(seeds), size=(n_boot, len(seeds)))
    dist = sums[idx].sum(1) / cnts[idx].sum(1)
    lo, hi = np.percentile(dist, [100 * ALPHA / 2, 100 * (1 - ALPHA / 2)])
    return dict(mean=float(sums.sum() / cnts.sum()), lo=float(lo), hi=float(hi), n_seeds=len(seeds), n_episodes=int(cnts.sum()))


def diff_pairs(idx, a, b, level, key, family=None):
    """(seed, value_a - value_b) for every (family, seed) present for both policies at the level."""
    out = []
    for (f, s, p, l), e in idx.items():
        if p == a and l == level and (family is None or f == family):
            o = idx.get((f, s, b, level))
            if o is not None:
                out.append((s, float(e[key]) - float(o[key])))
    return out


def rule_upper_below(ci, bound):
    return ci["hi"] is not None and ci["hi"] < bound


def rule_lower_above(ci, bound):
    return ci["lo"] is not None and ci["lo"] > bound


def calls_per_decision(eps):
    n = [len(d["tools"]) for e in eps for d in e["decisions"]]
    return float(np.mean(n)) if n else None


def exclusions(eps):
    """Rows of prefix_ended scenarios: dropped for all policies and levels at once (keyed on family, seed)."""
    dead = {(e["family"], int(e["seed"])) for e in eps if e["end"] == "prefix_ended"}
    kept = [e for e in eps if (e["family"], int(e["seed"])) not in dead]
    return kept, sorted(dead)


def analyse(eps, l5_margin, n_boot=N_BOOT):
    kept, dead = exclusions(eps)
    idx = index(kept)
    present = [lv for lv in LEVELS if any(k[3] == lv for k in idx)]
    res = dict(levels={}, n_boot=n_boot)
    for lv in LEVELS:
        r = {}
        bs = lambda a, b, key, fam=None: bootstrap(diff_pairs(idx, a, b, lv, key, fam), n_boot)
        r["signed_minus_always_on_collision"] = bs("signed", "always_on", "collision")
        r["signed_minus_none_collision"] = bs("signed", "none", "collision")
        r["signed_minus_always_on_any_event"] = bs("signed", "always_on", "any_event")
        r["signed_minus_always_on_odometer_m"] = bs("signed", "always_on", "odometer")
        r["always_on_minus_none_collision"] = bs("always_on", "none", "collision")
        sg = [e for e in kept if e["policy"] == "signed" and e["level"] == lv]
        r["signed_calls_per_decision"] = calls_per_decision(sg)
        r["signed_calls_per_decision_in_window"] = (float(np.mean([len(d["tools"]) for e in sg for d in e["decisions"] if d["in_window"]]))
                                                    if any(d["in_window"] for e in sg for d in e["decisions"]) else None)
        r["d1_by_family"] = {f: bs("signed", "always_on", "collision", f) for f in FAMILIES if any(k[0] == f for k in idx)}
        d3 = {}
        for pol in ("none", "always_on", "signed"):
            g = [e for e in kept if e["policy"] == pol and e["level"] == lv]
            col = [e for e in g if e["collision"]]
            late = [e for e in col if e["t_collision"] is not None and e["t_collision"] > e["t_hi"] + LATE_S]
            d3[pol] = dict(n=len(g), red_light_n=sum(bool(e["red_light"]) for e in g), off_road_n=sum(bool(e["off_road"]) for e in g),
                           red_light_rate=float(np.mean([e["red_light"] for e in g])) if g else None,
                           off_road_rate=float(np.mean([e["off_road"] for e in g])) if g else None,
                           collisions=len(col), collisions_late=len(late), late_share=(len(late) / len(col)) if col else None)
        r["d3"] = d3
        res["levels"][lv] = r
    H = {}

    def over_levels(name, key, rule):
        per = {lv: (rule(res["levels"][lv][key]) if lv in present else False) for lv in LEVELS}
        H[name] = dict(passed=all(per.values()), per_level=per)
    over_levels("L1", "signed_minus_always_on_collision", lambda c: rule_upper_below(c, MARGIN_SAFETY))
    over_levels("L2", "signed_minus_none_collision", lambda c: rule_upper_below(c, 0.0))
    over_levels("L4", "signed_minus_always_on_any_event", lambda c: rule_upper_below(c, MARGIN_SAFETY))
    over_levels("L5", "signed_minus_always_on_odometer_m", lambda c: rule_lower_above(c, -l5_margin))
    per3 = {lv: (res["levels"][lv]["signed_calls_per_decision"] is not None and CALLS_BAND[0] <= res["levels"][lv]["signed_calls_per_decision"] <= CALLS_BAND[1]) for lv in LEVELS}
    H["L3"] = dict(passed=all(per3.values()), per_level=per3)
    H["L1"]["rule"] = f"upper 95% bound of collision diff signed - always_on < +{MARGIN_SAFETY}, all levels"
    H["L2"]["rule"] = "upper 95% bound of collision diff signed - none < 0, all levels"
    H["L3"]["rule"] = f"pooled signed calls/decision in [{CALLS_BAND[0]}, {CALLS_BAND[1]}], all levels"
    H["L4"]["rule"] = f"upper 95% bound of any_event diff signed - always_on < +{MARGIN_SAFETY}, all levels"
    H["L5"]["rule"] = f"lower 95% bound of odometer_m diff signed - always_on > -{l5_margin}, all levels"
    res["hypotheses"] = H
    res["verdict"] = dict(primary_H1=H["L2"]["passed"])  # PREREG4 H1 is script key L2
    res["exclusions"] = dict(prefix_ended_family_seed=[list(x) for x in dead], n_prefix_ended_scenarios=len(dead),
                             n_rows_total=len(eps), n_rows_analysed=len(kept),
                             n_seeds_analysed=len({k[1] for k in idx}), n_episodes_analysed_by_policy_level={f"{p}/{l}": sum(1 for k in idx if k[2] == p and k[3] == l) for p in ("none", "always_on", "signed") for l in LEVELS})
    bad = [dict(family=e["family"], seed=int(e["seed"]), policy=e["policy"], level=e["level"], end=e["end"], harness_suspect=bool(e["harness_suspect"]))
           for e in kept if e["end"] == "harness_error" or e["harness_suspect"]]
    res["exclusions"]["harness_error_or_suspect_kept_in_primary"] = bad
    res["exclusions"]["end_reasons_simulated"] = {r: sum(1 for e in kept if e["end"] == r and not (e["shared_with_levels"] and e["level"] != LEVELS[0])) for r in sorted({e["end"] for e in kept})}
    return res


def full(eps, l5_margin, n_boot=N_BOOT):
    res = analyse(eps, l5_margin, n_boot)
    bad = {(b["family"], b["seed"]) for b in res["exclusions"]["harness_error_or_suspect_kept_in_primary"]}
    sens = analyse([e for e in eps if (e["family"], int(e["seed"])) not in bad], l5_margin, n_boot)
    res["sensitivity_drop_harness_family_seeds"] = dict(
        dropped_family_seeds=sorted([list(x) for x in bad]),
        passed={h: sens["hypotheses"][h]["passed"] for h in sens["hypotheses"]},
        robust={h: sens["hypotheses"][h]["passed"] == res["hypotheses"][h]["passed"] for h in sens["hypotheses"]})
    res["l5_margin_m"] = l5_margin
    res["n_intervals_computed"] = sum(1 for lv in LEVELS for k, v in res["levels"][lv].items() if isinstance(v, dict) and "lo" in v) + \
        sum(len(res["levels"][lv]["d1_by_family"]) for lv in LEVELS)
    return res


def project(eps, n_target):
    """Expected half-widths at n_target seeds from the SD of per-seed mean differences (as closed_loop.py summarize)."""
    kept, _ = exclusions(eps)
    idx = index(kept)
    out = {}
    for lv in LEVELS:
        r = {}
        for name, a, b, key in (("collision_signed_minus_always_on", "signed", "always_on", "collision"),
                                ("any_event_signed_minus_always_on", "signed", "always_on", "any_event"),
                                ("odometer_m_signed_minus_always_on", "signed", "always_on", "odometer"),
                                ("collision_signed_minus_none", "signed", "none", "collision")):
            pairs = diff_pairs(idx, a, b, lv, key)
            by = {}
            for s, v in pairs:
                by.setdefault(s, []).append(v)
            sm = np.array([np.mean(v) for v in by.values()])
            if len(sm) < 2:
                continue
            sd = float(sm.std(ddof=1))
            r[name] = dict(n_seeds=len(sm), mean_diff=float(np.mean([v for _, v in pairs])), sd_seed_mean=sd, halfwidth_at_target=1.96 * sd / np.sqrt(n_target))
        out[lv] = r
    return dict(target_seeds=n_target, levels=out)


def fmt(c, d=4):
    return "n/a" if c["mean"] is None else f"{c['mean']:+.{d}f} [{c['lo']:+.{d}f}, {c['hi']:+.{d}f}]"


def table(res):
    L = ["| Hypothesis | Rule | low | mid | high | Result |", "|---|---|---|---|---|---|"]
    keys = dict(L1="signed_minus_always_on_collision", L2="signed_minus_none_collision", L4="signed_minus_always_on_any_event", L5="signed_minus_always_on_odometer_m")
    for h in ("L1", "L2", "L3", "L4", "L5"):
        H = res["hypotheses"][h]
        cells = []
        for lv in LEVELS:
            r = res["levels"][lv]
            v = f"{r['signed_calls_per_decision']:.3f}" if h == "L3" and r["signed_calls_per_decision"] is not None else (fmt(r[keys[h]]) if h in keys else "n/a")
            cells.append(f"{v} {'ok' if H['per_level'][lv] else 'FAIL'}")
        L.append(f"| {h} | {H['rule']} | " + " | ".join(cells) + f" | {'PASS' if H['passed'] else 'FAIL'} |")
    L += ["", "Descriptive (difference, 95% CI):", "", "| | low | mid | high |", "|---|---|---|---|"]
    L.append("| D2 always_on - none, collision | " + " | ".join(fmt(res["levels"][lv]["always_on_minus_none_collision"]) for lv in LEVELS) + " |")
    for f in FAMILIES:
        if f in res["levels"]["low"]["d1_by_family"]:
            L.append(f"| D1 {f}, signed - always_on, collision | " + " | ".join(fmt(res["levels"][lv]["d1_by_family"][f]) if f in res["levels"][lv]["d1_by_family"] else "n/a" for lv in LEVELS) + " |")
    for pol in ("none", "always_on", "signed"):
        L.append(f"| D3 {pol}: red_light n / off_road n / late collisions | " + " | ".join(
            f"{d['red_light_n']} / {d['off_road_n']} / {d['collisions_late']} of {d['collisions']}" for d in (res["levels"][lv]["d3"][pol] for lv in LEVELS)) + " |")
    ex = res["exclusions"]
    s = res["sensitivity_drop_harness_family_seeds"]
    L += ["", f"Seeds analysed {ex['n_seeds_analysed']}; prefix_ended scenarios dropped {ex['n_prefix_ended_scenarios']}; "
              f"harness error/suspect rows kept {len(ex['harness_error_or_suspect_kept_in_primary'])}; sensitivity not robust for: "
              f"{[h for h, ok in s['robust'].items() if not ok] or 'none'}.",
          f"Primary H1 (script L2, signed - none collision): {'PASS' if res['verdict']['primary_H1'] else 'FAIL'}; intervals computed: {res['n_intervals_computed']}."]
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dir", help="run directory with <family>_<seed>.jsonl files")
    p.add_argument("--l5-margin", type=float, default=None, help="L5 margin in metres (the frozen value); required except with --project-seeds")
    p.add_argument("--project-seeds", type=int, default=None, help="only print expected half-widths at this many seeds (dev run)")
    p.add_argument("--json-out", default=None, help="default: <dir>/closed_loop_analysis.json")
    a = p.parse_args(argv)
    eps = load(a.dir)
    if a.project_seeds is not None:
        res = project(eps, a.project_seeds)
        path = a.json_out or os.path.join(a.dir, f"closed_loop_projection_{a.project_seeds}.json")
        json.dump(res, open(path, "w"), indent=1)
        print(f"| level | quantity | n seeds | mean diff | SD seed-mean | half-width at {a.project_seeds} seeds |\n|---|---|---|---|---|---|")
        for lv, r in res["levels"].items():
            for k, v in r.items():
                print(f"| {lv} | {k} | {v['n_seeds']} | {v['mean_diff']:+.4f} | {v['sd_seed_mean']:.4f} | {v['halfwidth_at_target']:.4f} |")
        return res
    if a.l5_margin is None:
        p.error("--l5-margin is required")
    res = full(eps, a.l5_margin)
    json.dump(res, open(a.json_out or os.path.join(a.dir, "closed_loop_analysis.json"), "w"), indent=1)
    print(table(res))
    return res


if __name__ == "__main__":
    main()
