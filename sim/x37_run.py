"""X37-X39 (PREREG_X37_X39.md): shipped bundle (+gossip on the counter), individuality/owls, cheap memory visibility. Fresh seeds 110000-110299. Simulation; assumed rates."""
import os, json, numpy as np
import x37_sim as S
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
CDJ = dict(bayes=BP, indiv="CTS", reevid=True, price="real", wt0=True, storm_rule=True, dusk_rule=True, dayjobs=True)
CDJG = {k: v for k, v in CDJ.items() if k != "wt0"}; CDJG.update(no_map=True, gossip_trips=True)
ARMS = {"real (no day jobs)": ("real", {}), "shipped": ("real", dict(dayjobs=True)), "shipped+owl_exempt": ("real", dict(dayjobs=True, owl_exempt=True)),
        "shipped+memo3": ("real", dict(dayjobs=True, memo3=True)), "counter+dj": ("bayes", CDJ), "counter+dj+gossip": ("bayes", CDJG)}
def jd(av):
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan
def vis(seq):
    h, u = [], []
    for tr in seq:
        for j, (r, hit) in enumerate(tr[:-4]):
            (h if hit else u).append(all(r2 != r for r2, _ in tr[j + 1:j + 5]))
    return (np.mean(h) - np.mean(u)) if h and u else np.nan
def summ(st):
    prof = st["prof"] / np.maximum(st["ntr"], 1)[:, None]; L1 = np.mean([np.abs(prof[a] - prof[b]).sum() / 5 for a in range(S.NS) for b in range(a + 1, S.NS)])
    trips = np.maximum(st["ntr"] - st["prof"][:, 4], 1); eve = st["prof"][:, 3] / trips
    owl = float(np.corrcoef(st["sty"][:, 3], eve)[0, 1]) if eve.std() > 0 else np.nan
    return dict(out=st["yld"], deaths=st["deaths"], harms=st["harm"], fa=float(np.mean(st["fa"])) if st["fa"] else 0.0, L1=L1, owl=owl,
                dj_eve=st["dj_eve"] / max(1, st["n_trips"]), vis=vis(st["seq"]))
rng = np.random.default_rng(0); SEEDS = range(110000, 110300); out = {}
for wn, (S.HEAL, S.PROT, S.ENV) in {"moderate": (0.10, 0.5, 0.5), "as X34": (0.05, 1.0, 1.0)}.items():
    for days in (12, 60):
        S.DAYS = days; A = {k: [summ(S.run_world(s, a, cfg=c)) for s in SEEDS] for k, (a, c) in ARMS.items()}
        col = lambda k, m: np.array([x[m] for x in A[k]], float)
        def d(k, b, m):
            x, y = col(k, m), col(b, m); ok = ~(np.isnan(x) | np.isnan(y)); x, y = x[ok], y[ok]; i = rng.integers(0, len(x), (2000, len(x)))
            return [round(float((x - y).mean()), 4), [round(float(v), 4) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
        R = {k: dict(out=round(col(k, "out").mean(), 2), deaths=int(col(k, "deaths").sum()), harms=round(col(k, "harms").mean(), 2), fa=round(col(k, "fa").mean(), 3),
                     L1=round(col(k, "L1").mean(), 4), owl=round(float(np.nanmean(col(k, "owl"))), 3), dj_eve=round(col(k, "dj_eve").mean(), 3), vis=round(float(np.nanmean(col(k, "vis"))), 3)) for k in ARMS}
        R["cmp"] = {"gossip: out": d("counter+dj+gossip", "counter+dj", "out"), "gossip: fa": d("counter+dj+gossip", "counter+dj", "fa"),
                    "dj: owl (shipped-real)": d("shipped", "real (no day jobs)", "owl"), "owl_exempt: owl (vs shipped)": d("shipped+owl_exempt", "shipped", "owl"),
                    "owl_exempt: harms (vs shipped)": d("shipped+owl_exempt", "shipped", "harms"), "dj: harms (shipped-real)": d("shipped", "real (no day jobs)", "harms"),
                    "memo3: vis": d("shipped+memo3", "shipped", "vis"), "memo3: out": d("shipped+memo3", "shipped", "out"), "memo3: harms": d("shipped+memo3", "shipped", "harms")}
        out[f"{wn}, {days} days"] = R; print(wn, days, json.dumps(R), flush=True)
json.dump(out, open(os.path.join(HERE, "x37_x39.json"), "w"), indent=1)
