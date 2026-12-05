"""X26b (POST HOC, labelled): (1) a health-aware harm cost (lambda + 20 when one more harm would kill);
(2) does learned use its evidence at all? learned with ALL evidence inputs zeroed (prior + context only)."""
import os, json, numpy as np
import x26_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(os.path.join(HERE, "x26_weights.json"))); R26 = json.load(open(os.path.join(HERE, "x26.json")))
BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}; rng = np.random.default_rng(0); B = 2000
def mk(w, zero_ev=False):
    mu, sd, W1, b1, W2, b2 = (np.array(w[k]) for k in ("mu", "sd", "W1", "b1", "W2", "b2")); ev = slice(S.NC + len(S.BNAMES), S.NC + len(S.BNAMES) + 11)
    def f(X):
        X = np.array(X, float)
        if zero_ev: X[:, ev] = 0.0
        return 1 / (1 + np.exp(-(np.tanh(((X - mu) / sd) @ W1 + b1) @ W2 + b2)))
    return f
LM, LZ = mk(W["learned"]), mk(W["learned"], True)
TEST = range(20000, 20300)
def run(arm, model=None, cfg=None):
    out = []
    for s in TEST:
        st = S.run_world(s, arm, model, cfg); out.append(dict(harm=st["harm"] / st["sh"], deaths=st["deaths"], yld=st["yld"] / st["sh"], home=st["home"] / (st["home"] + st["n_trips"])))
    return out
def col(r, k): return np.array([x[k] for x in r], float)
def dci(a, b, k):
    x, y = col(a, k), col(b, k); i = rng.integers(0, len(x), (B, len(x))); return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
co = run("coded"); arms = {
    "learned": run("learned", LM), "learned, evidence zeroed": run("learned", LZ),
    "bayes": run("bayes", None, dict(bayes=BP)),
    "learned + health-aware": run("learned", LM, dict(health_aware=True)), "bayes + health-aware": run("bayes", None, dict(bayes=BP, health_aware=True)),
    "bayes+CTS+reevid + health-aware": run("bayes", None, dict(bayes=BP, indiv="CTS", reevid=True, health_aware=True)),
    "learned+CTS+reevid + health-aware": run("learned", LM, dict(indiv="CTS", reevid=True, health_aware=True))}
res = {"coded": {k: round(float(col(co, k).mean()), 5) for k in ("harm", "deaths", "yld", "home")}}
for k, r in arms.items():
    x, y = col(r, "yld"), col(co, "yld"); i = rng.integers(0, len(x), (B, len(x)))
    res[k] = dict({m: round(float(col(r, m).mean()), 5) for m in ("harm", "deaths", "yld", "home")}, harm_vs_coded=dci(r, co, "harm"), deaths_vs_coded=dci(r, co, "deaths"),
                  yld_ratio=[round(float(x.mean() / y.mean()), 3), [round(float(v), 3) for v in np.percentile(x[i].mean(1) / y[i].mean(1), [2.5, 97.5])]])
res["learned - learned_zeroed (harm)"] = dci(arms["learned"], arms["learned, evidence zeroed"], "harm")
json.dump(res, open(os.path.join(HERE, "x26b.json"), "w"), indent=1)
lines = ["", "## X26b (POST HOC, labelled): health-aware harm cost; does learned use its evidence?", "",
         "| arm | harm/sh | vs coded [CI] | deaths | deaths vs coded [CI] | yield ratio vs coded | home share |", "|---|---|---|---|---|---|---|",
         f"| coded | {res['coded']['harm']} | | {res['coded']['deaths']} | | 1 | {res['coded']['home']} |"]
for k in arms:
    v = res[k]; lines.append(f"| {k} | {v['harm']} | {v['harm_vs_coded']} | {v['deaths']} | {v['deaths_vs_coded']} | {v['yld_ratio']} | {v['home']} |")
lines += ["", f"learned − learned with evidence zeroed, harm: {res['learned - learned_zeroed (harm)']}", ""]
open(os.path.join(os.path.dirname(HERE), "X26_DIGEST.md"), "a", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
