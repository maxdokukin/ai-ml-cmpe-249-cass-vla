import importlib.util
import os

import numpy as np
import pytest

_spec = importlib.util.spec_from_file_location("cla", os.path.join(os.path.dirname(__file__), "..", "scripts", "closed_loop_analysis.py"))
cla = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cla)


def ep(fam, seed, pol, lv, collision=False, any_event=None, odo=100.0, tools=0, end="time_limit", t_col=None):
    return dict(family=fam, seed=seed, policy=pol, level=lv, end=end, collision=collision, red_light=False, off_road=False,
                any_event=collision if any_event is None else any_event, odometer=odo, t_hi=4.5, t_collision=t_col,
                harness_suspect=False, shared_with_levels=(pol == "none"), decisions=[dict(tools=["roi"] * tools, in_window=True)] * 3)


def synth(n_seeds=40, p_signed=0.10, p_always=0.10, p_none=0.40, tools=2, odo_signed=100.0):
    """Deterministic: collision iff (seed * 7 + fam index) % 100 < 100 * p."""
    eps = []
    for s in range(n_seeds):
        for fi, f in enumerate(cla.FAMILIES):
            u = ((s * 6 + fi) * 37 % 100) / 100
            for lv in cla.LEVELS:
                eps.append(ep(f, s, "none", lv, collision=u < p_none))
                eps.append(ep(f, s, "always_on", lv, collision=u < p_always, tools=3))
                eps.append(ep(f, s, "signed", lv, collision=u < p_signed, odo=odo_signed, tools=tools))
    return eps


def test_known_difference_recovered():
    pairs = [(s, 1.0 if s % 2 else 0.0) for s in range(50) for _ in range(6)]
    ci = cla.bootstrap(pairs, 2000)
    assert ci["mean"] == pytest.approx(0.5) and ci["lo"] < 0.5 < ci["hi"] and ci["n_seeds"] == 50 and ci["n_episodes"] == 300
    res = cla.analyse(synth(), 5.0, 2000)
    c = res["levels"]["mid"]["signed_minus_none_collision"]
    assert -0.45 < c["mean"] < -0.15 and c["hi"] < 0
    assert res["levels"]["low"]["signed_minus_always_on_collision"]["mean"] == 0.0


def test_deterministic():
    pairs = [(s, (s * 0.37) % 1.0) for s in range(30)]
    assert cla.bootstrap(pairs, 1000) == cla.bootstrap(pairs, 1000)
    assert cla.bootstrap(pairs, 1000) != cla.bootstrap(pairs, 1000, rng_seed=1)
    a, b = cla.analyse(synth(), 5.0, 500), cla.analyse(synth(), 5.0, 500)
    assert a == b


def test_boundaries():
    ci = lambda lo, hi: dict(mean=0.0, lo=lo, hi=hi)
    assert cla.rule_upper_below(ci(-1, 0.0199), 0.02)
    assert not cla.rule_upper_below(ci(-1, 0.02), 0.02)
    assert cla.rule_upper_below(ci(-1, -1e-9), 0.0) and not cla.rule_upper_below(ci(-1, 0.0), 0.0)
    assert cla.rule_lower_above(ci(-4.9, 1), -5.0) and not cla.rule_lower_above(ci(-5.0, 1), -5.0)
    assert not cla.rule_upper_below(dict(mean=None, lo=None, hi=None), 0.02)


def test_hypotheses_pass_and_fail():
    ok = cla.analyse(synth(), 5.0, 500)["hypotheses"]
    assert ok["L1"]["passed"] and ok["L2"]["passed"] and ok["L5"]["passed"] and ok["L4"]["passed"]
    assert not ok["L3"]["passed"]          # 2 calls per decision, outside 0.55-0.65
    assert cla.analyse(synth(tools=0, p_signed=0.1), 5.0, 200)["hypotheses"]["L3"]["passed"] is False
    worse = cla.analyse(synth(p_signed=0.5), 5.0, 500)["hypotheses"]
    assert not worse["L1"]["passed"] and not worse["L2"]["passed"]
    slow = cla.analyse(synth(odo_signed=80.0), 5.0, 500)["hypotheses"]
    assert not slow["L5"]["passed"]
    assert cla.analyse(synth(odo_signed=80.0), 25.0, 500)["hypotheses"]["L5"]["passed"]


def test_l3_band_edges():
    def at(k):                      # k of 20 decisions called a tool
        e = ep("lane_blockage", 0, "signed", "low")
        e["decisions"] = [dict(tools=["roi"] if i < k else [], in_window=True) for i in range(20)]
        return cla.calls_per_decision([e])
    assert at(11) == pytest.approx(0.55) and at(13) == pytest.approx(0.65)


def test_exclusions_and_missing_level():
    eps = synth(10)
    eps += [ep("lane_blockage", 99, p, lv, end="prefix_ended") for p in ("none", "always_on", "signed") for lv in cla.LEVELS]
    res = cla.analyse(eps, 5.0, 200)
    assert res["exclusions"]["n_prefix_ended_scenarios"] == 1 and res["exclusions"]["n_seeds_analysed"] == 10
    only_low = [e for e in synth(10) if e["level"] == "low"]
    assert not cla.analyse(only_low, 5.0, 200)["hypotheses"]["L1"]["passed"]


def test_projection_and_cli(tmp_path):
    import json
    eps = synth(20, p_signed=0.2)
    pr = cla.project(eps, 200)
    v = pr["levels"]["low"]["collision_signed_minus_always_on"]
    assert v["halfwidth_at_target"] == pytest.approx(1.96 * v["sd_seed_mean"] / np.sqrt(200))
    d = tmp_path / "run"
    d.mkdir()
    with open(d / "x_0.jsonl", "w") as f:
        for e in eps:
            f.write(json.dumps(e) + "\n")
    with pytest.raises(SystemExit):
        cla.main([str(d)])
    out = cla.main([str(d), "--l5-margin", "5", "--json-out", str(tmp_path / "o.json")])
    assert os.path.exists(tmp_path / "o.json") and "hypotheses" in out
