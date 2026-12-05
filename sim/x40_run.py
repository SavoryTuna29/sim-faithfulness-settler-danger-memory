"""X40 (PREREG_X40.md): cause-aware danger memory under assumed spawn/residency dynamics. Moderate world. Fresh seeds 120000-120299. Simulation; assumed rates."""
import os, json, numpy as np
import x40_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
B = dict(dayjobs=True, dyn=True)
CDJ = dict(bayes=BP, indiv="CTS", reevid=True, price="real", wt0=True, storm_rule=True, dusk_rule=True, dayjobs=True, dyn=True)
ARMS = {"shipped": ("real", B), "memo3": ("real", dict(B, memo3=True)), "causemem": ("real", dict(B, causemem=True)),
        "causemem+gossip": ("real", dict(B, causemem=True, cm_gossip=True)),
        "cm+g short (0.5,2)": ("real", dict(B, causemem=True, cm_gossip=True, tau={"ter": 20.0, "tra": 0.5, "res": 2.0})),
        "cm+g long (3,10)": ("real", dict(B, causemem=True, cm_gossip=True, tau={"ter": 20.0, "tra": 3.0, "res": 10.0})),
        "counter+dj": ("bayes", CDJ)}
def vis(seq):
    h, u = [], []
    for tr in seq:
        for j, (r, hit) in enumerate(tr[:-4]): (h if hit else u).append(all(r2 != r for r2, _ in tr[j + 1:j + 5]))
    return (np.mean(h) - np.mean(u)) if h and u else np.nan
S.HEAL, S.PROT, S.ENV = 0.10, 0.5, 0.5
rng = np.random.default_rng(0); SEEDS = range(120000, 120300); out = {}
for days in (12, 60):
    S.DAYS = days
    A = {k: [(lambda st: dict(out=st["yld"], harms=st["harm"], deaths=st["deaths"], fa=float(np.mean(st["fa"])) if st["fa"] else np.nan, vis=vis(st["seq"])))(S.run_world(s, a, cfg=c)) for s in SEEDS] for k, (a, c) in ARMS.items()}
    col = lambda k, m: np.array([x[m] for x in A[k]], float)
    def d(k, b, m):
        x, y = col(k, m), col(b, m); ok = ~(np.isnan(x) | np.isnan(y)); x, y = x[ok], y[ok]; i = rng.integers(0, len(x), (2000, len(x)))
        return [round(float((x - y).mean()), 4), [round(float(v), 4) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
    R = {k: dict(out=round(col(k, "out").mean(), 2), harms=round(col(k, "harms").mean(), 2), deaths=int(col(k, "deaths").sum()), fa_longrun=round(float(np.nanmean(col(k, "fa"))), 4), vis=round(float(np.nanmean(col(k, "vis"))), 3)) for k in ARMS}
    R["cmp"] = {f"{k} vs {b}: {m}": d(k, b, m) for k, b in (("causemem+gossip", "memo3"), ("causemem", "memo3"), ("causemem+gossip", "shipped"), ("cm+g short (0.5,2)", "memo3"), ("cm+g long (3,10)", "memo3")) for m in ("out", "harms", "fa")}
    out[f"moderate, {days} days"] = R; print(days, json.dumps(R), flush=True)
json.dump(out, open(os.path.join(HERE, "x40.json"), "w"), indent=1)
