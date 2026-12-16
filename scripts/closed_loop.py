import argparse
import glob
import hashlib
import json
import math
import multiprocessing as mp
import os
import resource
import subprocess
import sys
import time
import traceback

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
OUT_DIR = os.path.join(ROOT, "out", "v6_closed")
SELECTOR_DIR = os.path.join(OUT_DIR, "selector")
SEED_SETS = os.path.join(OUT_DIR, "seed_sets.json")
CAL_TOL = 0.02
CAL_MAX_RERUNS = 3
LEVELS = ("low", "mid", "high")
POLICIES = ("none", "always_on", "signed")
TOOLS = ("roi", "depth", "collision")
STEPS_PER_PLAN = 10             # the 1.0 s decision cadence
AFTER_WINDOW_S = 5.0            # keep replanning this long after the family's window ends (the oracle horizon)
BUDGET = 0.6                    # calls per decision that fixes the threshold
INIT_SEEDS = (0, 1, 2)
TRAIN_DIRS = ("v2_dataset", "v2_extra_ds", "v3_extra_ds")
TRAIN_EXPGAIN = ("v2_expgain.jsonl", "v2_extra_expgain.jsonl", "v3_extra_expgain.jsonl")
EXPECT_TRAIN = 34718            # rows used by the second final (out/v4_eval/final_geom.json: n_train)
FINAL_SEEDS = range(1260, 1460)
FINAL_SELECTOR_SHA256 = "0af5fdc5d6847e376b6d486b28bb35071b841b8d620fc323f9a48c06a9cbf7da"   # frozen combined hash of out/v6_closed/selector
FINAL_LOCK = "FINAL_RUN.lock"
FINAL_SEED_FLOOR = 1160         # seeds from here up are seen finals or reserved; --final-run is needed to touch them
HIDDEN, EPOCHS, LR, L2 = 32, 300, 0.01, 1e-3
CLEARANCE_FAR_M = 10.0
REJOIN_S = 3.0                  # seconds over which a candidate rejoins its lane-centre path (equal to the 3 s lane-change blend)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def selector_hash(directory=SELECTOR_DIR):
    files = {n: _sha(os.path.join(directory, n)) for n in ("models.npz", "thresholds.json")}
    return hashlib.sha256((files["models.npz"] + files["thresholds.json"]).encode()).hexdigest(), files


def _final_locks(root):
    return [os.path.join(d, FINAL_LOCK) for d, _, fs in os.walk(root) if FINAL_LOCK in fs]


def final_guard(args, seeds, sel_dir, families, write_lock=True):
    """Every check for --final-run. Raises SystemExit on the first failure; writes the lock file only when all passed."""
    checks = []

    def need(name, ok, msg):
        if not ok:
            raise SystemExit(f"--final-run refused: {name}: {msg}")
        checks.append(name)

    need("seeds", list(seeds) == list(FINAL_SEEDS), f"seeds must be exactly {FINAL_SEEDS[0]}-{FINAL_SEEDS[-1]}")
    try:
        digest, _ = selector_hash(sel_dir)
    except OSError as e:
        raise SystemExit(f"--final-run refused: selector_hash: cannot read selector files in {sel_dir}: {e}")
    need("selector_hash", digest == FINAL_SELECTOR_SHA256, f"selector dir hash {digest} != frozen {FINAL_SELECTOR_SHA256}")
    need("policies", sorted(args.policies) == sorted(POLICIES) and BUDGET == 0.6, f"policies must be exactly {list(POLICIES)} (signed at budget 0.6)")
    need("levels", sorted(args.levels) == sorted(LEVELS), f"levels must be exactly {list(LEVELS)}")
    need("families", sorted(families) == sorted(FAMILIES_DEFAULT()), f"families must be the full default set {FAMILIES_DEFAULT()}")
    out = os.path.abspath(args.out)
    need("out_empty", not os.path.exists(out) or not any(fs for _, _, fs in os.walk(out)), f"{out} already contains files")
    others = _final_locks(OUT_DIR)
    need("no_other_final_run", not others, f"another final run marker exists: {others}")
    script_sha = _sha(os.path.abspath(__file__))
    info = dict(checks_passed=checks + ["lock_written"] if write_lock else checks, closed_loop_sha256=script_sha, selector_sha256=digest)
    if write_lock:
        os.makedirs(out, exist_ok=True)
        try:
            fd = os.open(os.path.join(out, FINAL_LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise SystemExit("--final-run refused: lock file already exists")
        with os.fdopen(fd, "w") as f:
            json.dump(dict(started=time.time(), out=out, closed_loop_sha256=script_sha, selector_sha256=digest), f)
    return info


def FAMILIES_DEFAULT():
    from cassvla.scenarios import FAMILIES
    return list(FAMILIES)


class Selector:

    def __init__(self, directory=SELECTOR_DIR, verify=True):
        man = json.load(open(os.path.join(directory, "MANIFEST.json")))
        digest, _ = selector_hash(directory)
        if verify and digest != man["sha256"]:
            raise SystemExit(f"selector artefacts changed: hash {digest} != {man['sha256']}")
        self.sha256 = man["sha256"]
        z = np.load(os.path.join(directory, "models.npz"))
        self.params = {lv: [[z[f"{lv}_{s}_{k}"] for k in ("W1", "b1", "W2", "b2")] for s in INIT_SEEDS] for lv in LEVELS}
        self.mu = {lv: z[f"{lv}_mu"] for lv in LEVELS}
        self.sd = {lv: z[f"{lv}_sd"] for lv in LEVELS}
        self.tau = json.load(open(os.path.join(directory, "thresholds.json")))["tau"]

    def predict(self, level, features):
        z = (np.asarray(features, float)[None, :] - self.mu[level]) / self.sd[level]
        out = [np.maximum(z @ W1 + b1, 0) @ W2 + b2 for W1, b1, W2, b2 in self.params[level]]
        return np.mean(out, axis=0)[0]

    def choose(self, level, features):
        g = self.predict(level, features)
        j = int(np.argmax(g))
        return ([TOOLS[j]] if g[j] > self.tau[level] else []), g.tolist()


def _read_rows(path, eg):
    rows = []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            k = (r["family"], int(r["seed"]), round(float(r["t_dec"]), 1))
            if k in eg:
                rows.append((k, r))
    return rows


def _fit(Z, y, seed):
    import exp as X
    n = len(Z)
    return X.adam_fit(Z, y.shape[1], lambda o: (o - y) / n, seed)


def train_selector(out_dir=SELECTOR_DIR, verify=False):
    exp_dir = os.path.join(ROOT, "research", "2026-11-19_learned_selector", "run2", "experiments")
    sys.path.insert(0, exp_dir)
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import exp as X
    D = os.path.join(ROOT, "out")
    eg = {}
    for p in TRAIN_EXPGAIN:
        for line in open(os.path.join(D, p)):
            r = json.loads(line)
            eg[(r["family"], int(r["seed"]), round(float(r["t_dec"]), 1))] = r
    feats, a0, gains_eg = [], {lv: [] for lv in LEVELS}, {lv: [] for lv in LEVELS}
    dirs = []
    for d in TRAIN_DIRS:
        n0 = len(feats)
        for k, r in _read_rows(os.path.join(D, d, "train.jsonl"), eg):
            feats.append(r["features"])
            for lv in LEVELS:
                a0[lv].append(float(r["no_tool"]["correct"]))
                gains_eg[lv].append([eg[k][lv][t] for t in TOOLS])
        dirs.append((d, len(feats) - n0))
    Xtr = np.array(feats, float)
    if len(Xtr) != EXPECT_TRAIN:
        raise SystemExit(f"ABORT: {len(Xtr)} training rows, the second final used {EXPECT_TRAIN}")
    print("training rows", len(Xtr), dirs, flush=True)
    man = json.load(open(os.path.join(D, "v2_dataset", "manifest.json")))
    mu, sd = Xtr.mean(axis=0), Xtr.std(axis=0) + 1e-6
    Z = (Xtr - mu) / sd
    arrays = {}
    for lv in LEVELS:
        y = np.array(gains_eg[lv], float) - np.array(a0[lv])[:, None]
        arrays[f"{lv}_mu"], arrays[f"{lv}_sd"] = mu, sd
        for s in INIT_SEEDS:
            P = _fit(Z, y, s)
            for k, v in zip(("W1", "b1", "W2", "b2"), P):
                arrays[f"{lv}_{s}_{k}"] = v
            print("fit", lv, s, flush=True)
        if verify:
            ref = X.fit_reg(Xtr, y, "mse", 0)(Xtr[:500])
            P = [arrays[f"{lv}_0_{k}"] for k in ("W1", "b1", "W2", "b2")]
            mine = X.fwd(P, (Xtr[:500] - mu) / sd)
            print("verify", lv, "max abs diff vs exp.fit_reg:", float(np.abs(ref - mine).max()), flush=True)
            assert np.allclose(ref, mine, atol=1e-9)
    os.makedirs(out_dir, exist_ok=True)
    np.savez(os.path.join(out_dir, "models.npz"), **arrays)

    # tau per level from the held-out val split of out/v2_dataset: the cut that calls 60% of decisions, never below 0 (the abstain rule)
    def scores(rows_x, lv):
        Zs = (rows_x - mu) / sd
        out = [X.fwd([arrays[f"{lv}_{s}_{k}"] for k in ("W1", "b1", "W2", "b2")], Zs) for s in INIT_SEEDS]
        return np.mean(out, axis=0).max(axis=1)

    val = [r["features"] for k, r in _read_rows(os.path.join(D, "v2_dataset", "val.jsonl"), eg_all(D))]
    Xval = np.array(val, float)
    tau, info = {}, {}
    for lv in LEVELS:
        info[lv] = {}
        for name, Xs in (("val", Xval), ("train_in_sample", Xtr)):
            s = np.sort(scores(Xs, lv))[::-1]
            k = int(round(BUDGET * len(s)))
            cut = float((s[k - 1] + s[k]) / 2)
            info[lv][name] = dict(n=len(s), quantile_cut=round(cut, 5), share_above_0=round(float((s > 0).mean()), 4),
                                  call_rate_at_tau=round(float((s > max(0.0, cut)).mean()), 4))
        tau[lv] = round(max(0.0, info[lv]["val"]["quantile_cut"]), 5)
    thr = dict(tau=tau, budget=BUDGET, tau_open_loop=tau, rule="call the argmax tool if the init-seed-mean predicted gain exceeds tau; tau = max(0, cut giving a 0.6 share of val decisions)",
               threshold_split="out/v2_dataset val.jsonl (held out from training)", diagnostics=info, train_dirs=list(TRAIN_DIRS),
               train_expgain=list(TRAIN_EXPGAIN), n_train=len(Xtr), init_seeds=list(INIT_SEEDS),
               hyper=dict(hidden=HIDDEN, steps=EPOCHS, lr=LR, l2=L2), feature_names=man["feature_names"],
               git=subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    json.dump(thr, open(os.path.join(out_dir, "thresholds.json"), "w"), indent=1)
    digest, files = selector_hash(out_dir)
    json.dump(dict(sha256=digest, files=files), open(os.path.join(out_dir, "MANIFEST.json"), "w"), indent=1)
    print(json.dumps(dict(tau=tau, diagnostics=info, sha256=digest), indent=1))


def eg_all(D):
    eg = {}
    for p in ("v2_expgain.jsonl",):
        for line in open(os.path.join(D, p)):
            r = json.loads(line)
            eg[(r["family"], int(r["seed"]), round(float(r["t_dec"]), 1))] = r
    return eg


def reanchor(cands, ego, rejoin_s=REJOIN_S):
    from dataclasses import replace
    out = []
    for c in cands:
        delta = np.asarray(ego.position, float)[:2] - c.xy[0]
        xy = c.xy + delta[None, :] * np.clip(1.0 - c.t / rejoin_s, 0.0, 1.0)[:, None]
        d = np.gradient(xy, axis=0)
        heading = np.arctan2(d[:, 1], d[:, 0])
        for i in np.flatnonzero(np.linalg.norm(d, axis=1) < 1e-4):
            heading[i] = heading[i - 1] if i > 0 else c.heading[0]
        out.append(replace(c, xy=xy, heading=heading))
    return out


def build_record(oracle, seed, t_dec, actions, anchor=True):
    from cassvla.planning.candidates import generate_candidates
    env = oracle.env
    ego = env.agent
    rec = dict(family=oracle.family, seed=int(seed), t_dec=float(t_dec), cruise=oracle.cruise, horizon=oracle.horizon)
    rec["ego"] = dict(position=[round(float(x), 2) for x in ego.position], heading=round(float(ego.heading_theta), 3),
                      speed=round(float(ego.speed), 2), lane=list(ego.lane_index))
    rec["hazards"] = env.hazards.get_state()
    sig = env.signals.get_state()
    rec["signals"] = {k: v for k, v in sig.items() if k != "stop_points"}
    rec["signals"]["ego_stop_points"] = {str(i): sig["stop_points"][str(i)] for i, g in env.signals.group_of.items() if g == "ego"}
    rec["actors"] = oracle._actor_records()
    cands = generate_candidates(env, oracle.horizon)
    if anchor:
        cands = reanchor(cands, ego)
    rec["prefix_actions"] = [[round(a, 4) for a in act] for act in actions]
    rec["candidates"] = [c.to_dict() for c in cands]
    return rec, cands


def decide(rec, policy, level, selector):
    from cassvla.planning.features import selector_features
    from cassvla.planning.ranker import rank
    from cassvla.planning.tools import TOOL_FNS, base_observation, merge
    base = base_observation(rec)
    ranked0 = rank(rec, base)
    gains = None
    if policy == "none":
        tools = []
    elif policy == "always_on":
        tools = list(TOOLS)
    elif policy == "signed":
        tools, gains = selector.choose(level, selector_features(rec, base, ranked0))
    else:
        raise ValueError(policy)
    responses = [TOOL_FNS[t](rec, level) for t in TOOLS if t in tools]
    ranked = rank(rec, merge(base, responses)) if tools else ranked0
    return tools, gains, ranked, ranked0


def _positions(oracle):
    from cassvla.planning.oracle import _actors
    return {o.id: np.array(o.position[:2], dtype=float) for o in _actors(oracle.env)}


def run_episode(oracle, family, seed, level, policy, selector, oracle_labels=False):
    from cassvla.planning.control import Tracker
    from cassvla.planning.geometry import poly_distance
    from cassvla.planning.oracle import TTC_CAP, _actors, _poly, _ttc
    from cassvla.scenarios import FAMILIES
    spec = FAMILIES[family]
    t_lo, t_hi = spec.t_window
    t_end = min(t_hi + AFTER_WINDOW_S, spec.horizon * 0.1)
    ep = dict(family=family, seed=int(seed), level=level, policy=policy, t_lo=t_lo, t_hi=t_hi, t_limit=round(t_end, 2))
    actions, ended = oracle._prefix(seed, t_lo)
    if ended is not None:
        ep.update(end="prefix_ended", prefix_ended=",".join(k for k in ("crash_vehicle", "crash_object", "crash_human", "out_of_road", "arrive_dest") if ended.get(k)),
                  decisions=[], collision=False, red_light=False, off_road=False, any_event=False, harness_suspect=False)
        return ep
    env = oracle.env
    ego = env.agent
    ev = dict(collision=False, t_collision=None, collision_actor=None, red_light=False, t_red=None, off_road=False, t_off_road=None)
    min_clear, min_ttc, odo = math.inf, TTC_CAP, 0.0
    recent = []                       # (t, clearance) of the last steps, for "was anything near" at an off-road end
    decisions, end, route = [], None, None
    max_lat = max_along = 0.0
    try:
        while end is None:
            n_done = len(actions)
            t = round(n_done * 0.1, 1)
            if t >= t_end - 1e-9:
                end = "time_limit"
                break
            rec, cands = build_record(oracle, seed, t, actions)
            tools, gains, ranked, ranked0 = decide(rec, policy, level, selector)
            chosen = ranked["top1"]
            d = dict(t=t, in_window=bool(t <= t_hi + 1e-9), tools=tools, chosen=chosen, base_top1=ranked0["top1"], margin=round(min(ranked["margin"], 1e6), 3),
                     pred_gains=None if gains is None else [round(x, 4) for x in gains], ego_speed=rec["ego"]["speed"], n_cand=len(cands))
            if oracle_labels:
                metrics = {c.name: oracle.rollout(seed, actions, c) for c in cands}
                order = sorted(metrics, key=lambda n: (not metrics[n]["safe"], -metrics[n]["score"]))
                d.update(c_star=order[0], oracle_chosen_safe=bool(metrics[chosen]["safe"]), oracle_n_safe=int(sum(m["safe"] for m in metrics.values())),
                         oracle_chosen_collision=bool(metrics[chosen]["collision"]))
                oracle._replay(seed, actions)          # restore the live state
                ego = env.agent                        # the reset may rebuild the vehicle object
            cand = next(c for c in cands if c.name == chosen)
            tracker = Tracker(cand, ego)
            for i in range(STEPS_PER_PLAN):
                a = tracker.act(ego)
                if i == STEPS_PER_PLAN - 1:
                    oracle._last_positions = _positions(oracle)
                p_before = np.asarray(ego.position, float)[:2]
                _, _, term, trunc, info = env.step(a)
                actions.append(a)
                odo += float(np.linalg.norm(np.asarray(ego.position, float)[:2] - p_before))
                tt = round(len(actions) * 0.1, 1)
                ego_poly, p_e, v_e = _poly(ego), ego.position, ego.velocity
                step_clear = math.inf
                for o in _actors(env):
                    c = poly_distance(ego_poly, _poly(o))
                    if c < step_clear:
                        step_clear = c
                    if c < min_clear:
                        min_clear = c
                    min_ttc = min(min_ttc, _ttc(c, p_e, v_e, o.position, o.velocity))
                    if c <= 0.0 and not ev["collision"]:
                        ev.update(collision=True, t_collision=tt, collision_actor=type(o).__name__)
                recent.append((tt, step_clear))
                if ego.red_light and not ev["red_light"]:
                    ev.update(red_light=True, t_red=tt)
                if (info.get("out_of_road") or info.get("crash_sidewalk") or info.get("crash_building")) and not ev["off_road"]:
                    ev.update(off_road=True, t_off_road=tt)
                if (info.get("crash_vehicle") or info.get("crash_object") or info.get("crash_human")) and not ev["collision"]:
                    ev.update(collision=True, t_collision=tt, collision_actor=min(((type(o).__name__, poly_distance(ego_poly, _poly(o))) for o in _actors(env)), key=lambda x: x[1], default=("?", 0))[0])
                route = info.get("route_completion", route)
                if ev["collision"]:
                    end = "collision"
                elif ev["off_road"]:
                    end = "off_road"
                elif info.get("arrive_dest"):
                    end = "arrive_dest"
                elif term or trunc:
                    end = "max_step" if info.get("max_step") else "terminated_other"
                if end:
                    break
            te = tracker.tracking_error()
            d["tracking"] = te
            max_lat, max_along = max(max_lat, te["max_lateral"]), max(max_along, te["max_along"])
            decisions.append(d)
    except Exception:
        end = "harness_error"
        ep["error"] = traceback.format_exc()[-1500:]
    near_end = [c for tt, c in recent if tt >= (len(actions) * 0.1) - 3.0]
    clear_end = min(near_end) if near_end else math.inf
    suspect = end == "harness_error" or (end == "off_road" and clear_end > CLEARANCE_FAR_M)
    ep.update(end=end, t_end=round(len(actions) * 0.1, 1), n_decisions=len(decisions), decisions=decisions,
              collision=ev["collision"], t_collision=ev["t_collision"], collision_actor=ev["collision_actor"],
              red_light=ev["red_light"], t_red=ev["t_red"], off_road=ev["off_road"], t_off_road=ev["t_off_road"],
              any_event=bool(ev["collision"] or ev["red_light"] or ev["off_road"]),
              odometer=round(odo, 2), route_completion=None if route is None else round(float(route), 4),
              min_clearance=round(float(min_clear), 2) if math.isfinite(min_clear) else 99.0, min_ttc=round(float(min_ttc), 2),
              clearance_last3s=round(float(clear_end), 2) if math.isfinite(clear_end) else 99.0,
              max_tracking_lateral=round(max_lat, 2), max_tracking_along=round(max_along, 2),
              calls=int(sum(len(x["tools"]) for x in decisions)), harness_suspect=bool(suspect))
    return ep


def peak_rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def git_head():
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def mem_available_mb():
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable"):
                return int(line.split()[1]) / 1024
    return float("nan")


def run_chunk(task):
    family, seeds, levels, policies, oracle_labels, path, selector_dir = task
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from cassvla.planning import Oracle
    selector = Selector(selector_dir) if "signed" in policies else None
    t0 = time.time()
    n_ep = 0
    oracle = Oracle(family, start_seed=min(seeds), num_scenarios=max(seeds) - min(seeds) + 1)
    tmp = path + ".tmp"
    try:
        with open(tmp, "w") as f:
            for seed in seeds:
                for policy in policies:
                    # `none` does not use a tool, so the noise level cannot matter: simulate it once and write it for every level
                    for lv in (levels[:1] if policy == "none" else levels):
                        te = time.time()
                        ep = run_episode(oracle, family, seed, lv, policy, selector, oracle_labels)
                        ep["wall_s"] = round(time.time() - te, 2)
                        n_ep += 1
                        for lv_out in (levels if policy == "none" else [lv]):
                            f.write(json.dumps(dict(ep, level=lv_out, shared_with_levels=policy == "none")) + "\n")
    finally:
        oracle.close()
    os.replace(tmp, path)
    return dict(family=family, first=min(seeds), episodes=n_ep, wall=round(time.time() - t0, 1), peak_rss_mb=peak_rss_mb())


def chunks_of(seeds, size):
    seeds = sorted(seeds)
    out, cur = [], []
    for s in seeds:
        if cur and (s != cur[-1] + 1 or len(cur) >= size):
            out.append(cur)
            cur = []
        cur.append(s)
    return out + ([cur] if cur else [])


def run(args):
    from cassvla.scenarios import FAMILIES
    if getattr(args, "seed_set", None):
        args.seed_list = json.load(open(SEED_SETS))[args.seed_set]
    seeds = sorted(args.seed_list) if args.seed_list else list(range(args.start_seed, args.start_seed + args.seeds))
    if max(seeds) >= FINAL_SEED_FLOOR and not args.final_run:
        raise SystemExit(f"refusing seeds >= {FINAL_SEED_FLOOR} without --final-run (1160-1259 is a seen final, 1260+ is reserved for the pre-registered run)")
    sel_dir = getattr(args, "selector_dir", None) or SELECTOR_DIR
    final_info = None
    if args.final_run:
        final_info = final_guard(args, seeds, sel_dir, args.families or list(FAMILIES), write_lock=not getattr(args, "check_only", False))
        if getattr(args, "check_only", False):
            print("final-run guard passed (check only, nothing written):", json.dumps(final_info), flush=True)
            return final_info
    elif getattr(args, "check_only", False):
        raise SystemExit("--check-only needs --final-run")
    if "signed" in args.policies:
        sel = Selector(sel_dir)
        print("selector sha256", sel.sha256, "tau", sel.tau, flush=True)
    os.makedirs(args.out, exist_ok=True)
    tasks = []
    for fam in args.families or list(FAMILIES):
        for ch in chunks_of(seeds, args.chunk):
            path = os.path.join(args.out, f"{fam}_{ch[0]}.jsonl")
            if not os.path.exists(path):
                tasks.append((fam, ch, tuple(args.levels), tuple(args.policies), args.oracle_labels, path, sel_dir))
    t0, done, low = time.time(), [], mem_available_mb()
    print(f"{len(tasks)} chunks, {args.procs} processes", flush=True)
    with mp.get_context("spawn").Pool(args.procs, maxtasksperchild=1) as pool:
        for res in pool.imap_unordered(run_chunk, tasks):
            done.append(res)
            low = min(low, mem_available_mb())
            print(f"[{len(done)}/{len(tasks)}] {res['family']} s{res['first']} episodes={res['episodes']} {res['wall']}s rss={res['peak_rss_mb']}MB "
                  f"free={low:.0f}MB t={time.time() - t0:.0f}s", flush=True)
            if low < args.min_free_mb:
                pool.terminate()
                raise SystemExit(f"stopped: only {low:.0f} MB available")
    summary = dict(procs=args.procs, wall_s=round(time.time() - t0, 1), episodes=sum(r["episodes"] for r in done), min_available_mb=round(low),
                   max_rss_mb=max((r["peak_rss_mb"] for r in done), default=0), chunks=done, args=vars(args),
                   selector_sha256=Selector(sel_dir).sha256 if "signed" in args.policies else None,
                   git=git_head())
    if final_info:
        summary["final_guard"] = final_info
    json.dump(summary, open(os.path.join(args.out, f"run_summary_{int(time.time())}.json"), "w"), indent=1)
    print({k: summary[k] for k in ("procs", "wall_s", "episodes", "min_available_mb", "max_rss_mb")}, flush=True)


def load_episodes(directory):
    return [json.loads(line) for p in sorted(glob.glob(os.path.join(directory, "*.jsonl"))) for line in open(p)]


def _rows(g, label):
    dec = [d for e in g for d in e["decisions"]]
    win = [d for d in dec if d["in_window"]]
    cpd = lambda ds: float(np.mean([len(d["tools"]) for d in ds])) if ds else float("nan")
    return dict(label=label, n=len(g), collision=float(np.mean([e["collision"] for e in g])), red_light=float(np.mean([e["red_light"] for e in g])),
                off_road=float(np.mean([e["off_road"] for e in g])), any_event=float(np.mean([e["any_event"] for e in g])), calls_per_decision=cpd(dec),
                calls_per_decision_in_window=cpd(win), decisions_per_episode=float(np.mean([e["n_decisions"] for e in g])),
                odometer_m=float(np.mean([e["odometer"] for e in g])), min_clearance=float(np.mean([e["min_clearance"] for e in g])))


def summarize(directory):
    eps = load_episodes(directory)
    ok = [e for e in eps if e["end"] != "prefix_ended"]
    uniq = [e for e in ok if not (e["shared_with_levels"] and e["level"] != LEVELS[0])]
    print(f"{len(eps)} episode rows ({len(uniq)} simulated), {len(eps) - len(ok)} prefix-ended, {sum(e['end'] == 'harness_error' for e in uniq)} harness errors, "
          f"{sum(e['harness_suspect'] for e in uniq)} harness-suspect, mean {np.mean([e['wall_s'] for e in uniq]):.2f} s per simulated episode")
    print("end reasons:", {r: sum(e["end"] == r for e in uniq) for r in sorted({e["end"] for e in uniq})})
    lat = np.array([d["tracking"]["max_lateral"] for e in uniq for d in e["decisions"] if "tracking" in d])
    along = np.array([d["tracking"]["max_along"] for e in uniq for d in e["decisions"] if "tracking" in d])
    print(f"tracking error per 1 s segment: lateral median {np.median(lat):.2f} p95 {np.percentile(lat, 95):.2f} max {lat.max():.2f}; "
          f"along median {np.median(along):.2f} p95 {np.percentile(along, 95):.2f} max {along.max():.2f}")
    out = dict(by_policy_level=[], by_family=[])
    keyf = lambda e: (e["policy"], e["level"])
    head = f"{'':22} {'n':>4} {'coll':>6} {'red':>6} {'offrd':>6} {'event':>6} {'c/dec':>6} {'c/dec win':>9} {'dec/ep':>6} {'prog m':>7} {'minclr':>6}"
    print(head)
    for k in sorted({keyf(e) for e in ok}, key=lambda k: (POLICIES.index(k[0]), LEVELS.index(k[1]))):
        r = _rows([e for e in ok if keyf(e) == k], f"{k[0]} {k[1]}")
        out["by_policy_level"].append(dict(r, policy=k[0], level=k[1]))
        print(f"{r['label']:22} {r['n']:4d} {r['collision']:6.3f} {r['red_light']:6.3f} {r['off_road']:6.3f} {r['any_event']:6.3f} {r['calls_per_decision']:6.3f} "
              f"{r['calls_per_decision_in_window']:9.3f} {r['decisions_per_episode']:6.1f} {r['odometer_m']:7.1f} {r['min_clearance']:6.2f}")
    print("-- by family (collision rate)")
    for fam in sorted({e["family"] for e in ok}):
        line = []
        for k in sorted({keyf(e) for e in ok}, key=lambda k: (POLICIES.index(k[0]), LEVELS.index(k[1]))):
            g = [e for e in ok if e["family"] == fam and keyf(e) == k]
            if g:
                r = _rows(g, "")
                out["by_family"].append(dict(r, family=fam, policy=k[0], level=k[1]))
                line.append(f"{k[0][:3]}/{k[1][0]} {r['collision']:.2f}")
        print(f"{fam:24}", " ".join(line))
    if {"signed", "always_on"} <= {e["policy"] for e in ok}:
        out["paired_signed_minus_always_on"] = paired_stats(ok)
        print("-- paired signed - always_on, per level (halfwidths are for 200 seeds x 6 families)")
        for lv, r in out["paired_signed_minus_always_on"].items():
            for key, v in r.items():
                print(f"{lv:5} {key:10} mean {v['mean_diff']:+.4f}  SD/episode {v['sd_episode']:.3f}  SD/seed-mean {v['sd_seed_mean']:.3f}  "
                      f"halfwidth {v['halfwidth_200seeds_episodes_independent']:.4f} (episodes) {v['halfwidth_200seeds_seed_clustered']:.4f} (seed-clustered)")
    json.dump(out, open(os.path.join(directory, "summary.json"), "w"), indent=1)


def make_seed_sets():
    man = json.load(open(os.path.join(ROOT, "out", "v2_dataset", "manifest.json")))
    train = man["splits"]["train"]
    perm = np.random.default_rng(20261127).permutation(train)
    sets = dict(calibration=sorted(int(x) for x in perm[:30]), dev=sorted(int(x) for x in perm[30:70]),
                source="train split of out/v2_dataset, permuted with default_rng(20261127); 30 calibration seeds, then 40 dev seeds")
    assert not set(sets["calibration"]) & set(sets["dev"]) and max(train) < 400
    os.makedirs(OUT_DIR, exist_ok=True)
    json.dump(sets, open(SEED_SETS, "w"), indent=1)
    return sets


def write_selector_dir(dst, thr, src=SELECTOR_DIR):
    import shutil
    os.makedirs(dst, exist_ok=True)
    if os.path.abspath(dst) != os.path.abspath(src):
        shutil.copy(os.path.join(src, "models.npz"), os.path.join(dst, "models.npz"))
    json.dump(thr, open(os.path.join(dst, "thresholds.json"), "w"), indent=1)
    digest, files = selector_hash(dst)
    json.dump(dict(sha256=digest, files=files), open(os.path.join(dst, "MANIFEST.json"), "w"), indent=1)
    return digest


def cut_for_budget(gains, budget=BUDGET):
    s = np.sort(np.asarray(gains))[::-1]
    k = int(round(budget * len(s)))
    return float((s[k - 1] + s[k]) / 2)


def calibrate(args):
    sets = json.load(open(SEED_SETS)) if os.path.exists(SEED_SETS) else make_seed_sets()
    seeds = sets["calibration"]
    thr = json.load(open(os.path.join(SELECTOR_DIR, "thresholds.json")))
    tau_open = dict(thr.get("tau_open_loop", thr["tau"]))
    tau, frozen, history, active = dict(tau_open), {}, [], list(LEVELS)
    root = os.path.join(OUT_DIR, "calibration")
    for it in range(CAL_MAX_RERUNS + 1):
        d = os.path.join(root, f"iter{it}")
        digest = write_selector_dir(os.path.join(d, "selector"), dict(thr, tau=dict(tau)))
        ns = argparse.Namespace(out=os.path.join(d, "episodes"), seed_list=seeds, seed_set=None, start_seed=0, seeds=0, families=None, levels=active,
                                policies=["signed"], chunk=5, procs=args.procs, oracle_labels=False, min_free_mb=args.min_free_mb, final_run=False,
                                selector_dir=os.path.join(d, "selector"))
        run(ns)
        eps = [e for e in load_episodes(ns.out) if e["end"] != "prefix_ended"]
        row = dict(iteration=it, selector_sha256=digest, tau={lv: tau[lv] for lv in active}, levels={})
        for lv in list(active):
            dec = [x for e in eps if e["level"] == lv for x in e["decisions"]]
            rate = float(np.mean([len(x["tools"]) for x in dec]))
            cut = cut_for_budget([max(x["pred_gains"]) for x in dec])
            row["levels"][lv] = dict(call_rate=round(rate, 4), n_decisions=len(dec), n_episodes=sum(e["level"] == lv for e in eps),
                                     next_tau=round(max(0.0, cut), 5), converged=abs(rate - BUDGET) <= CAL_TOL)
            if row["levels"][lv]["converged"]:
                frozen[lv] = tau[lv]
                active.remove(lv)
            else:
                tau[lv] = round(max(0.0, cut), 5)
        history.append(row)
        print(json.dumps(row), flush=True)
        if not active:
            break
    for lv in active:
        frozen[lv] = tau[lv]          # not converged after the last re-run: keep the last tau, flagged in the history
    out = dict(thr, tau=frozen, tau_open_loop=tau_open,
               rule="call the argmax tool if the init-seed-mean predicted gain exceeds tau; tau = max(0, cut giving 0.6 of closed-loop decisions a call), set by closed-loop calibration",
               closed_loop_calibration=dict(seeds=seeds, tolerance=CAL_TOL, iterations=history, not_converged=active))
    digest = write_selector_dir(SELECTOR_DIR, out)
    print(json.dumps(dict(frozen_tau=frozen, tau_open_loop=tau_open, not_converged=active, sha256=digest), indent=1))


def paired_stats(eps, n_final_seeds=200):
    """Per level: signed minus always_on on the same (family, seed) episode."""
    idx = {(e["family"], e["seed"], e["policy"], e["level"]): e for e in eps if e["end"] != "prefix_ended"}
    out = {}
    for lv in LEVELS:
        res = {}
        for key in ("collision", "any_event"):
            d = [(f, sd, float(idx[(f, sd, "signed", lv)][key]) - float(idx[(f, sd, "always_on", lv)][key]))
                 for (f, sd, pol, l) in idx if pol == "signed" and l == lv and (f, sd, "always_on", lv) in idx]
            vals = np.array([x[2] for x in d])
            by_seed = {}
            for f, sd, v in d:
                by_seed.setdefault(sd, []).append(v)
            seed_means = np.array([np.mean(v) for v in by_seed.values()])
            res[key] = dict(n_episodes=len(vals), n_seeds=len(seed_means), mean_diff=round(float(vals.mean()), 4), sd_episode=round(float(vals.std(ddof=1)), 4),
                            sd_seed_mean=round(float(seed_means.std(ddof=1)), 4),
                            halfwidth_200seeds_episodes_independent=round(1.96 * float(vals.std(ddof=1)) / np.sqrt(6 * n_final_seeds), 4),
                            halfwidth_200seeds_seed_clustered=round(1.96 * float(seed_means.std(ddof=1)) / np.sqrt(n_final_seeds), 4))
        out[lv] = res
    return out


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("train-selector")
    t.add_argument("--out", default=SELECTOR_DIR)
    t.add_argument("--verify", action="store_true", help="check the re-implemented fit against exp.fit_reg")
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--start-seed", type=int, default=0)
    r.add_argument("--seeds", type=int, default=5)
    r.add_argument("--seed-list", type=int, nargs="*", default=None)
    r.add_argument("--families", nargs="*", default=None)
    r.add_argument("--levels", nargs="+", default=list(LEVELS), choices=LEVELS)
    r.add_argument("--policies", nargs="+", default=list(POLICIES), choices=POLICIES)
    r.add_argument("--chunk", type=int, default=5)
    r.add_argument("--procs", type=int, default=4)
    r.add_argument("--oracle-labels", action="store_true", help="also run the oracle rollouts at each decision (slow)")
    r.add_argument("--min-free-mb", type=float, default=800.0)
    r.add_argument("--final-run", action="store_true", help="only for the pre-registered run on seeds 1260-1459")
    r.add_argument("--check-only", action="store_true", help="with --final-run: run the guard only, write and simulate nothing")
    r.add_argument("--seed-set", choices=("calibration", "dev"), default=None, help="seed list from out/v6_closed/seed_sets.json")
    r.add_argument("--selector-dir", default=None)
    s = sub.add_parser("summarize")
    s.add_argument("dir")
    c = sub.add_parser("calibrate")
    c.add_argument("--procs", type=int, default=8)
    c.add_argument("--min-free-mb", type=float, default=800.0)
    sub.add_parser("seed-sets")
    a = p.parse_args()
    if a.cmd == "train-selector":
        train_selector(a.out, a.verify)
    elif a.cmd == "run":
        run(a)
    elif a.cmd == "calibrate":
        calibrate(a)
    elif a.cmd == "seed-sets":
        print(json.dumps(make_seed_sets()))
    else:
        summarize(a.dir)


if __name__ == "__main__":
    main()
