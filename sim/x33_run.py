"""X33+X34 (PREREG_X33_X34.md): real hand-crafted baseline; combined ship candidate. Simulation; assumed rates."""
import os, json, ctypes, numpy as np
import x33_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
OS = dict(bayes=BP, indiv="CTS", reevid=True, price="real", wt0=True)
RU = dict(OS, storm_rule=True, dusk_rule=True)
CAND = dict(bayes=BP, indiv="CTS", reevid=True, price="real", no_map=True, gossip_trips=True, storm_rule=True, dusk_rule=True, style=0.3)
NOG = {k: v for k, v in CAND.items() if k not in ("gossip_trips", "no_map")}; NOG["wt0"] = True
ARMS = {"real": ("real", {}), "coded (reconstructed)": ("coded", {}), "own+seen": ("bayes", OS), "candidate": ("bayes", CAND),
        "cand-gossip": ("bayes", NOG), "cand-taste": ("bayes", dict(CAND, style=0.0)), "cand-rules": ("bayes", dict(CAND, storm_rule=False, dusk_rule=False))}
def jd(av):
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan
def indiv(st):
    prof = st["prof"] / np.maximum(st["ntr"], 1)[:, None]; L1 = [np.abs(prof[a] - prof[b]).sum() / 5 for a in range(S.NS) for b in range(a + 1, S.NS)]
    ij, ip = jd(st["avoid"]), float(np.mean(L1)); return ij, ip, float(np.nanmean([ij, ip]))
def summ(st):
    ij, ip, im = indiv(st)
    return dict(out=st["yld"], deaths=st["deaths"], storm=st["by_cause"][S.C["storm"]], night=st["night"] / max(1, st["n_trips"]), ij=ij, ip=ip, im=im,
                harm=st["harm"] / st["sh"], fa=float(np.mean(st["fa"])) if st["fa"] else 0.0, armed=st["armed"] / max(1, st["n_trips"]), group=st["group"] / max(1, st["n_trips"]), gear=st["gear"] / max(1, st["n_trips"]))
rng = np.random.default_rng(0); SEEDS = range(80000, 80300); out = {}
for days in (12, 60):
    S.DAYS = days; A = {k: [summ(S.run_world(s, arm, cfg=cfg)) for s in SEEDS] for k, (arm, cfg) in ARMS.items()}
    col = lambda r, m: np.array([x[m] for x in r], float)
    def d(a, b, m):
        x, y = col(a, m), col(b, m); ok = ~(np.isnan(x) | np.isnan(y)); x, y = x[ok], y[ok]; i = rng.integers(0, len(x), (2000, len(x)))
        return [round(float((x - y).mean()), 4), [round(float(v), 4) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
    out[f"{days} days"] = {k: dict(out=round(col(r, "out").mean(), 2), out_vs_real=d(r, A["real"], "out"), deaths_vs_real=d(r, A["real"], "deaths"), harm_vs_real=d(r, A["real"], "harm"), out_vs_ownseen=d(r, A["own+seen"], "out"), out_vs_cand=d(r, A["candidate"], "out"), harm=round(col(r, "harm").mean(), 5), harm_vs_ownseen=d(r, A["own+seen"], "harm"), false_aversion=round(col(r, "fa").mean(), 3),
        deaths_total=int(col(r, "deaths").sum()), deaths_vs_ownseen=d(r, A["own+seen"], "deaths"), storm_harms_total=int(col(r, "storm").sum()),
        evening_share=round(col(r, "night").mean(), 3), armed=round(col(r, "armed").mean(), 3), gear=round(col(r, "gear").mean(), 3), group=round(col(r, "group").mean(), 3),
        indiv_avoidJ=round(float(np.nanmean(col(r, "ij"))), 3), indiv_profL1=round(col(r, "ip").mean(), 4), indiv_mean=round(float(np.nanmean(col(r, "im"))), 3),
        profL1_vs_ownseen=d(r, A["own+seen"], "ip")) for k, r in A.items()}
    print(days, "done", flush=True)
json.dump(out, open(os.path.join(HERE, "x33_x34.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
