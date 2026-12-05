"""X35b (POST HOC, labelled; from the second-instance red team): (a) real arm with a hurt gate; (b) candidate without health-aware pricing (memory only);
(c) candidate with misspecified knowledge: prior x0.5, multipliers flattened (MULT32**0.5). Worlds 'as X34' and 'moderate'. Fresh seeds 91000-91299. Simulation; assumed rates."""
import os, json, numpy as np
import x35_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
CAND = dict(bayes=BP, indiv="CTS", reevid=True, price="real", no_map=True, gossip_trips=True, storm_rule=True, dusk_rule=True, style=0.3)
ARMS = {"real": ("real", {}), "real+hurt_gate": ("real", dict(hurt_gate=True)), "candidate": ("bayes", CAND), "cand no health price": ("bayes", dict(CAND, no_q=True)),
        "cand wrong priors+mults": ("bayes", dict(CAND, prior=S.PRIOR * 0.5, mults=S.MULT32 ** 0.5))}
WORLDS = {"as X34": (0.05, 1.0, 1.0), "moderate": (0.10, 0.5, 0.5)}
rng = np.random.default_rng(0); SEEDS = range(91000, 91300); out = {}
for wn, (S.HEAL, S.PROT, S.ENV) in WORLDS.items():
    for days in (12, 60):
        S.DAYS = days
        A = {k: [(lambda st: (st["yld"], st["deaths"], st["harm"]))(S.run_world(s, a, cfg=c)) for s in SEEDS] for k, (a, c) in ARMS.items()}
        def d(k, base):
            x, y = np.array([v[0] for v in A[k]]), np.array([v[0] for v in A[base]]); i = rng.integers(0, len(x), (2000, len(x)))
            return [round(float((x - y).mean()), 2), [round(float(v), 2) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
        out[f"{wn}, {days} days"] = {k: dict(out=round(float(np.mean([v[0] for v in r])), 2), vs_real=d(k, "real"), vs_real_gate=d(k, "real+hurt_gate"),
                                            deaths=int(sum(v[1] for v in r)), harms_per_village=round(float(np.mean([v[2] for v in r])), 1)) for k, r in A.items()}
        print(wn, days, {k: (v["out"], v["vs_real_gate"], v["deaths"], v["harms_per_village"]) for k, v in out[f"{wn}, {days} days"].items()}, flush=True)
json.dump(out, open(os.path.join(HERE, "x35b.json"), "w"), indent=1)
