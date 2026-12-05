"""X36 (PREREG_X36.md): 'go by day' as a property of jobs. Fresh seeds 100000-100299. Simulation; assumed rates."""
import os, json, numpy as np
import x36_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
RU = dict(bayes=BP, indiv="CTS", reevid=True, price="real", wt0=True, storm_rule=True, dusk_rule=True)
ARMS = {"real": ("real", {}), "real+dayjobs": ("real", dict(dayjobs=True)), "+rules": ("bayes", RU), "+rules+dayjobs": ("bayes", dict(RU, dayjobs=True))}
BASE = {"real+dayjobs": "real", "+rules+dayjobs": "+rules"}
WORLDS = {"as X34": (0.05, 1.0, 1.0), "moderate": (0.10, 0.5, 0.5)}
rng = np.random.default_rng(0); SEEDS = range(100000, 100300); out = {}
for wn, (S.HEAL, S.PROT, S.ENV) in WORLDS.items():
    for days in (12, 60):
        S.DAYS = days
        A = {k: [(lambda st: (st["yld"], st["deaths"], st["harm"], st["dj_eve"] / max(1, st["n_trips"])))(S.run_world(s, a, cfg=c)) for s in SEEDS] for k, (a, c) in ARMS.items()}
        def d(k, b, j):
            x, y = np.array([v[j] for v in A[k]], float), np.array([v[j] for v in A[b]], float); i = rng.integers(0, len(x), (2000, len(x)))
            return [round(float((x - y).mean()), 3), [round(float(v), 3) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
        out[f"{wn}, {days} days"] = {k: dict(out=round(float(np.mean([v[0] for v in r])), 2), deaths=int(sum(v[1] for v in r)), harms=round(float(np.mean([v[2] for v in r])), 2),
            dayjob_eve_share=round(float(np.mean([v[3] for v in r])), 3), **({"out_vs_base": d(k, BASE[k], 0), "harm_vs_base": d(k, BASE[k], 2), "deaths_vs_base": d(k, BASE[k], 1)} if k in BASE else {})) for k, r in A.items()}
        print(wn, days, json.dumps(out[f"{wn}, {days} days"]), flush=True)
json.dump(out, open(os.path.join(HERE, "x36.json"), "w"), indent=1)
