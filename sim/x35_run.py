"""X35 (POST HOC robustness, labelled; prompted by the lead's faithfulness worry): the X34 comparison in worlds where the mod's own
protections (flee/fight/armour: creature harms x PROT; pathfinder fall/drown safety: x ENV; bandages/poultices/food: faster HEAL) apply
to EVERY arm. Fresh seeds 90000-90299, run once. Simulation; assumed rates."""
import os, json, ctypes, numpy as np
import x35_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
CAND = dict(bayes=BP, indiv="CTS", reevid=True, price="real", no_map=True, gossip_trips=True, storm_rule=True, dusk_rule=True, style=0.3)
ARMS = {"real": ("real", {}), "candidate": ("bayes", CAND), "cand-taste": ("bayes", dict(CAND, style=0.0))}
WORLDS = {"as X34": (0.05, 1.0, 1.0), "moderate": (0.10, 0.5, 0.5), "strong": (0.20, 0.25, 0.25)}
rng = np.random.default_rng(0); SEEDS = range(90000, 90300); out = {}
for wn, (S.HEAL, S.PROT, S.ENV) in WORLDS.items():
    for days in (12, 60):
        S.DAYS = days
        A = {k: [(lambda st: (st["yld"], st["deaths"], st["harm"] / st["sh"], float(np.mean(st["fa"])) if st["fa"] else 0.0))(S.run_world(s, a, cfg=c)) for s in SEEDS] for k, (a, c) in ARMS.items()}
        def d(k, j):
            x, y = np.array([v[j] for v in A[k]], float), np.array([v[j] for v in A["real"]], float); i = rng.integers(0, len(x), (2000, len(x)))
            return [round(float((x - y).mean()), 3), [round(float(v), 3) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
        out[f"{wn}, {days} days"] = {k: dict(out=round(float(np.mean([v[0] for v in r])), 2), out_vs_real=d(k, 0), deaths_total=int(sum(v[1] for v in r)),
                                            deaths_vs_real=d(k, 1), harm=round(float(np.mean([v[2] for v in r])), 5), fa=round(float(np.mean([v[3] for v in r])), 3)) for k, r in A.items()}
        print(wn, days, {k: (v["out"], v["out_vs_real"], v["deaths_total"]) for k, v in out[f"{wn}, {days} days"].items()}, flush=True)
json.dump(out, open(os.path.join(HERE, "x35.json"), "w"), indent=1)
