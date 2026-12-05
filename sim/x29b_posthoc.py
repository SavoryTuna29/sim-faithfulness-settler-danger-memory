"""X29b (POST HOC, labelled; from the second-instance review): paired elite - B* homogeneous deaths at 12 and 60 days (seeds 40000-40299),
and deaths per settler vs its 'health' gene (died = fewer alive slots than the run). Simulation; assumed rates."""
import os, json, numpy as np, x29_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(os.path.join(HERE, "x29.json")))
G = [{k: g[k] for k in ("caution", "health", "trust", "seen")} for g in J["village_genomes"]]; BP = {k: json.load(open(os.path.join(HERE, "x26.json")))["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
BASE = dict(bayes=BP, reevid=True, price="real", wt0=True); HOM = [dict(caution=0.5, health=0.5, trust=0.0, seen=0.5)] * 8
rng = np.random.default_rng(0); out = {}
for days in (12, 60):
    S.DAYS = days; full = days * 2
    E = [S.run_world(s, "bayes", cfg=dict(BASE, genomes=G)) for s in range(40000, 40300)]; H = [S.run_world(s, "bayes", cfg=dict(BASE, genomes=HOM)) for s in range(40000, 40300)]
    de, dh = np.array([x["deaths"] for x in E], float), np.array([x["deaths"] for x in H], float); i = rng.integers(0, 300, (2000, 300))
    died = np.array([[x["slots_alive"][k] < full for k in range(8)] for x in E], float)
    out[f"{days}d"] = dict(elite_deaths=int(de.sum()), hom_deaths=int(dh.sum()), diff_per_world=[round(float((de - dh).mean()), 4), [round(float(v), 4) for v in np.percentile((de[i] - dh[i]).mean(1), [2.5, 97.5])]],
                           per_settler=[dict(health=round(G[k]["health"], 2), caution=round(G[k]["caution"], 2), deaths=int(died[:, k].sum())) for k in range(8)],
                           corr_health_deaths=round(float(np.corrcoef([g["health"] for g in G], died.sum(0))[0, 1]), 3))
json.dump(out, open(os.path.join(HERE, "x29b.json"), "w"), indent=1); print(json.dumps(out, indent=1))
