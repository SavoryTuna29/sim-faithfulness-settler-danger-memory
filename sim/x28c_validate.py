"""X28c (POST HOC validation, labelled; prompted by the independent red-team review):
(1) FRESH test seeds 30000-30299, never used before, for the recommended arms only, run once;
(2) a long game (60 days) to see whether the counter's safety fades as its counts pile up.
Arms: coded, B*-old, full (real price), own+seen (real price, no gossip/map). Raw death counts reported. Simulation; assumed rates."""
import os, json, ctypes, numpy as np
import x28_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
BASE = dict(bayes=BP, indiv="CTS", reevid=True)
ARMS = {"coded": ("coded", {}), "B*-old": ("bayes", dict(BASE, health_aware=True)), "full": ("bayes", dict(BASE, price="real")), "own+seen": ("bayes", dict(BASE, price="real", wt0=True))}
rng = np.random.default_rng(0); SEEDS = range(30000, 30300); out = {}
for days in (12, 60):
    S.DAYS = days; A = {}
    for k, (arm, cfg) in ARMS.items():
        A[k] = [(lambda st: dict(out=st["yld"], harm=st["harm"] / st["sh"], deaths=st["deaths"], storm=st["by_cause"][S.C["storm"]], night=st["night"] / max(1, st["n_trips"]),
                                 fa=float(np.mean(st["fa"])) if st["fa"] else 0.0))(S.run_world(s, arm, cfg=cfg)) for s in SEEDS]
    col = lambda r, m: np.array([x[m] for x in r], float)
    def d(a, b, m):
        x, y = col(a, m), col(b, m); i = rng.integers(0, len(x), (2000, len(x))); return [round(float((x - y).mean()), 4), [round(float(v), 4) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
    out[f"{days} days"] = {k: dict(out=round(col(r, "out").mean(), 1), out_vs_coded=d(r, A["coded"], "out"), harm=round(col(r, "harm").mean(), 5), harm_vs_coded=d(r, A["coded"], "harm"),
                                   deaths_total=int(col(r, "deaths").sum()), deaths_vs_coded=d(r, A["coded"], "deaths"), storm_harms_total=int(col(r, "storm").sum()),
                                   evening_share=round(col(r, "night").mean(), 3), false_aversion=round(col(r, "fa").mean(), 3)) for k, r in A.items()}
json.dump(out, open(os.path.join(HERE, "x28c.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
