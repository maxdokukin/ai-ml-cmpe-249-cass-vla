"""Record one closed-loop episode per policy for the demo video (top-down geometry, decisions, tool calls).

    .venv/bin/python research/2026-11-19_learned_selector/deliverables/video/record_demo.py occluded_pedestrian 370 mid out.json
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import closed_loop as cl  # noqa: E402


def lanes_of(env):
    out = []
    for lane in env.current_map.road_network.get_all_lanes():
        L, w = float(lane.length), float(lane.width)
        ss = np.linspace(0, L, max(2, int(L / 2) + 1))
        left = [list(map(float, lane.position(s, -w / 2))) for s in ss]
        right = [list(map(float, lane.position(s, w / 2))) for s in ss]
        out.append(dict(left=left, right=right))
    return out


def snapshot(env):
    from metadrive.component.traffic_light.base_traffic_light import BaseTrafficLight
    from cassvla.planning.oracle import _poly
    ego = env.agent
    actors, lights = [], []
    for o in env.engine.get_objects().values():
        if o is ego:
            continue
        if isinstance(o, BaseTrafficLight):
            lights.append(dict(xy=list(map(float, o.position[:2])), status=str(getattr(o, "status", ""))))
            continue
        actors.append(dict(kind=type(o).__name__, poly=_poly(o).round(2).tolist()))
    return dict(ego=_poly(ego).round(2).tolist(), ego_xy=list(map(float, ego.position[:2])),
                speed=round(float(ego.speed), 2), actors=actors, lights=lights)


def record(family, seed, level, policy, selector):
    from cassvla.planning import Oracle
    oracle = Oracle(family, start_seed=seed, num_scenarios=1)
    env = oracle.env
    frames, cand_log = [], []
    step0, reset0 = env.step, env.reset

    def step(a):
        r = step0(a)
        frames.append(snapshot(env))
        return r

    def reset(*a, **k):
        r = reset0(*a, **k)
        frames.clear()
        frames.append(snapshot(env))
        return r

    env.step, env.reset = step, reset
    br0 = cl.build_record

    def build_record(*a, **k):
        rec, cands = br0(*a, **k)
        cand_log.append(dict(step=len(frames) - 1, cands={c.name: np.round(c.xy, 1).tolist() for c in cands}))
        return rec, cands

    cl.build_record = build_record
    try:
        ep = cl.run_episode(oracle, family, seed, level, policy, selector)
        lanes = lanes_of(env)
    finally:
        cl.build_record = br0
        oracle.close()
    for d, c in zip(ep["decisions"], cand_log):
        d["step"] = c["step"]
        d["cands"] = c["cands"]
    return dict(family=family, seed=seed, level=level, policy=policy, lanes=lanes, frames=frames, episode=ep)


def main():
    family, seed, level, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    selector = cl.Selector()
    res = {p: record(family, seed, level, p, selector) for p in ("none", "signed", "always_on")}
    for p, r in res.items():
        e = r["episode"]
        print(p, e["end"], "collision", e["collision"], "calls", e["calls"], "decisions", e["n_decisions"], "frames", len(r["frames"]))
    json.dump(res, open(out, "w"))


if __name__ == "__main__":
    main()
