"""X27b (POST HOC, labelled): headroom. B*'s decision rule fed the TRUE per-(region, cause) rates (oracle), and the oracle
with own-only... (identical: the oracle needs no evidence). If oracle ~ B*, no amount of observation can help."""
import os, json, numpy as np, x27_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
BASE = dict(bayes=BP, health_aware=True, indiv="CTS", reevid=True); rng = np.random.default_rng(0)
def run(cfg): return [(lambda st: (st["harm"] / st["sh"], st["deaths"], st["yld"] / st["sh"]))(S.run_world(s, "bayes", cfg=cfg)) for s in range(20000, 20300)]
b, o, ow = np.array(run(BASE)), np.array(run(dict(BASE, oracle=True))), np.array(run(dict(BASE, own_only=True)))
def d(x, y): i = rng.integers(0, len(x), (2000, len(x))); return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
out = dict(Bstar=b.mean(0).round(5).tolist(), oracle=o.mean(0).round(5).tolist(), own_only=ow.mean(0).round(5).tolist(),
           oracle_minus_Bstar_harm=d(o[:, 0], b[:, 0]), own_minus_Bstar_harm=d(ow[:, 0], b[:, 0]), oracle_minus_Bstar_yield=d(o[:, 2], b[:, 2]),
           headroom_share=round(float(1 - o[:, 0].mean() / b[:, 0].mean()), 3), note="columns: harm/sh, deaths/world, yield/sh")
json.dump(out, open(os.path.join(HERE, "x27b.json"), "w"), indent=1); print(json.dumps(out, indent=1))
