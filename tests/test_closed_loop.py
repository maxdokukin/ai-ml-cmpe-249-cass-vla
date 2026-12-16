import importlib.util
import os
from types import SimpleNamespace

import numpy as np
import pytest

from cassvla.planning import Oracle, Tracker
from cassvla.planning.tools import TOOLS

_spec = importlib.util.spec_from_file_location("closed_loop", os.path.join(os.path.dirname(__file__), "..", "scripts", "closed_loop.py"))
cl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cl)

HAVE_SELECTOR = os.path.exists(os.path.join(cl.SELECTOR_DIR, "MANIFEST.json"))


@pytest.fixture(scope="module")
def oracle():
    o = Oracle("lane_blockage", start_seed=0, num_scenarios=3)
    yield o
    o.close()


def _same(a, b, tol=0.15):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float, np.floating)) and not isinstance(a, bool):
        return abs(float(a) - float(b)) <= tol
    return a == b


def test_record_without_rollouts_equals_label(oracle):
    full = oracle.label(seed=2, t_dec=1.5)
    actions, ended = oracle._prefix(2, 1.5)
    assert ended is None
    rec, cands = cl.build_record(oracle, 2, 1.5, actions, anchor=False)
    rollout_keys = {"metrics", "oracle_order", "c_star", "n_safe", "retained"}
    assert set(full) - rollout_keys == set(rec)
    for k in rec:
        assert _same(rec[k], full[k]), k
    assert [c.name for c in cands] == [c["name"] for c in rec["candidates"]]


def test_anchoring_starts_at_ego_and_keeps_the_far_end(oracle):
    actions, _ = oracle._prefix(1, 2.0)
    for _ in range(8):                       # push the ego off the lane centre
        oracle.env.step([0.4, 0.3])
    ego = oracle.env.agent
    _, plain = cl.build_record(oracle, 1, 2.0, actions, anchor=False)
    _, anchored = cl.build_record(oracle, 1, 2.0, actions, anchor=True)
    p0 = np.asarray(ego.position, float)[:2]
    assert max(np.linalg.norm(plain[i].xy[0] - p0) for i in range(len(plain))) > 0.2
    for a, p in zip(anchored, plain):
        assert np.linalg.norm(a.xy[0] - p0) < 1e-9
        assert np.allclose(a.xy[-1], p.xy[-1])                  # the shift has decayed by the end of the horizon
        assert np.allclose(a.speed, p.speed) and len(a.heading) == len(a.xy)


def test_tracker_step_moves_the_ego(oracle):
    actions, _ = oracle._prefix(0, 1.0)
    rec, cands = cl.build_record(oracle, 0, 1.0, actions)
    cand = next(c for c in cands if c.name == "keep_fast")
    ego = oracle.env.agent
    p0, v0 = np.asarray(ego.position, float)[:2].copy(), float(ego.speed)
    tr = Tracker(cand, ego)
    for _ in range(cl.STEPS_PER_PLAN):
        oracle.env.step(tr.act(ego))
    assert np.linalg.norm(np.asarray(ego.position, float)[:2] - p0) > 0.5
    assert float(ego.speed) > v0
    err = tr.tracking_error()
    assert err["max_lateral"] < 0.5 and err["max_along"] < 1.5


def test_policy_none_calls_nothing_and_always_on_calls_all(oracle):
    actions, _ = oracle._prefix(0, 2.0)
    rec, _ = cl.build_record(oracle, 0, 2.0, actions)
    tools, gains, ranked, ranked0 = cl.decide(rec, "none", "mid", None)
    assert tools == [] and gains is None and ranked["order"] == ranked0["order"]
    tools, _, _, _ = cl.decide(rec, "always_on", "mid", None)
    assert tools == list(TOOLS)
    ep = cl.run_episode(oracle, "lane_blockage", 0, "mid", "none", None)
    assert ep["calls"] == 0 and all(d["tools"] == [] for d in ep["decisions"])
    assert ep["n_decisions"] >= 5 and ep["end"] in {"time_limit", "collision", "off_road", "arrive_dest", "max_step"}


@pytest.mark.skipif(not HAVE_SELECTOR, reason="out/v6_closed/selector not trained on this machine")
def test_signed_policy_uses_frozen_selector(oracle):
    sel = cl.Selector()
    assert sel.tau["low"] > sel.tau["mid"] > sel.tau["high"] >= 0
    actions, _ = oracle._prefix(0, 2.0)
    rec, _ = cl.build_record(oracle, 0, 2.0, actions)
    tools, gains, ranked, _ = cl.decide(rec, "signed", "mid", sel)
    assert len(gains) == 3 and len(tools) <= 1
    assert tools == ([TOOLS[int(np.argmax(gains))]] if max(gains) > sel.tau["mid"] else [])


def test_final_seeds_are_refused():
    args = SimpleNamespace(seed_list=[1200], start_seed=0, seeds=1, final_run=False, policies=["none"], families=None, out="/nonexistent", chunk=1,
                           levels=["low"], oracle_labels=False, procs=1, min_free_mb=0)
    with pytest.raises(SystemExit):
        cl.run(args)
    for seeds in ([1100], list(range(1260, 1360)), list(range(1260, 1461))):
        args.final_run, args.seed_list = True, seeds
        with pytest.raises(SystemExit):
            cl.run(args)
    assert list(cl.FINAL_SEEDS) == list(range(1260, 1460))


def test_calibration_cut_gives_the_requested_share():
    g = np.random.default_rng(0).normal(0.1, 0.3, 5000)
    assert abs(np.mean(g > cl.cut_for_budget(g, 0.6)) - 0.6) < 0.001


def test_seed_sets_are_disjoint_train_seeds():
    if not os.path.exists(cl.SEED_SETS):
        pytest.skip("seed sets not written")
    import json
    sets = json.load(open(cl.SEED_SETS))
    train = set(json.load(open(os.path.join(cl.ROOT, "out", "v2_dataset", "manifest.json")))["splits"]["train"])
    assert len(sets["calibration"]) == 30 and len(sets["dev"]) == 40
    assert not set(sets["calibration"]) & set(sets["dev"])
    assert set(sets["calibration"]) | set(sets["dev"]) <= train


def _final_args(out, **kw):
    a = dict(seed_list=None, start_seed=1260, seeds=200, final_run=True, policies=list(cl.POLICIES), families=None, out=str(out), chunk=1,
             levels=list(cl.LEVELS), oracle_labels=False, procs=1, min_free_mb=0, selector_dir=None, check_only=False, seed_set=None)
    a.update(kw)
    return SimpleNamespace(**a)


@pytest.fixture
def final_env(tmp_path, monkeypatch):
    sel = tmp_path / "selector"
    sel.mkdir()
    (sel / "models.npz").write_bytes(b"m")
    (sel / "thresholds.json").write_bytes(b"t")
    monkeypatch.setattr(cl, "FINAL_SELECTOR_SHA256", cl.selector_hash(str(sel))[0])
    root = tmp_path / "v6_closed"
    root.mkdir()
    monkeypatch.setattr(cl, "OUT_DIR", str(root))

    class Stop(Exception):
        pass

    def stop(*a, **k):
        raise Stop

    monkeypatch.setattr(cl.mp, "get_context", stop)       # the first thing after the guard and the lock
    monkeypatch.setattr(cl, "Selector", lambda d: SimpleNamespace(sha256=cl.FINAL_SELECTOR_SHA256, tau={}))
    return SimpleNamespace(sel=str(sel), root=root, Stop=Stop)


def _refused(args, env, text):
    with pytest.raises(SystemExit) as e:
        cl.run(args)
    assert text in str(e.value) and e.value.code not in (0, None)
    assert not list(env.root.rglob("*"))                  # nothing written


def test_final_guard_refusals(final_env, tmp_path):
    e, out = final_env, final_env.root / "final"
    ok = dict(selector_dir=e.sel)
    _refused(_final_args(out, seed_list=list(range(1260, 1459)), **ok), e, "seeds")
    _refused(_final_args(out, start_seed=1261, **ok), e, "seeds")
    _refused(_final_args(out, selector_dir=str(tmp_path / "nowhere")), e, "selector_hash")
    (tmp_path / "selector" / "thresholds.json").write_bytes(b"changed")
    _refused(_final_args(out, **ok), e, "selector_hash")
    (tmp_path / "selector" / "thresholds.json").write_bytes(b"t")
    _refused(_final_args(out, policies=["none", "signed"], **ok), e, "policies")
    _refused(_final_args(out, policies=["none", "always_on", "signed", "signed"], **ok), e, "policies")
    _refused(_final_args(out, levels=["low", "mid"], **ok), e, "levels")
    _refused(_final_args(out, families=["lane_blockage"], **ok), e, "families")


def test_final_guard_refuses_existing_results_and_second_run(final_env):
    e = final_env
    (e.root / "final").mkdir()
    (e.root / "final" / "lane_blockage_1260.jsonl").write_text("{}")
    with pytest.raises(SystemExit) as ex:
        cl.run(_final_args(e.root / "final", selector_dir=e.sel))
    assert "out_empty" in str(ex.value)
    (e.root / "other").mkdir()
    (e.root / "other" / cl.FINAL_LOCK).write_text("{}")
    with pytest.raises(SystemExit) as ex:
        cl.run(_final_args(e.root / "final2", selector_dir=e.sel))
    assert "no_other_final_run" in str(ex.value) and not (e.root / "final2").exists()


def test_final_guard_passes_and_locks_before_simulation(final_env):
    e = final_env
    out = e.root / "final"
    with pytest.raises(e.Stop):                            # reaches the pool, i.e. the point just before simulation
        cl.run(_final_args(out, selector_dir=e.sel))
    assert (out / cl.FINAL_LOCK).exists()
    with pytest.raises(SystemExit):                        # a rerun, or a second run elsewhere, is now refused
        cl.run(_final_args(e.root / "again", selector_dir=e.sel))


def test_final_check_only_writes_nothing(final_env):
    e = final_env
    info = cl.run(_final_args(e.root / "final", selector_dir=e.sel, check_only=True))
    assert info["closed_loop_sha256"] == cl._sha(cl.__file__) and "out_empty" in info["checks_passed"]
    assert not list(e.root.rglob("*"))


@pytest.mark.skipif(not HAVE_SELECTOR, reason="out/v6_closed/selector not on this machine")
def test_real_frozen_selector_matches_constant():
    assert cl.selector_hash(cl.SELECTOR_DIR)[0] == cl.FINAL_SELECTOR_SHA256 == "0af5fdc5d6847e376b6d486b28bb35071b841b8d620fc323f9a48c06a9cbf7da"
