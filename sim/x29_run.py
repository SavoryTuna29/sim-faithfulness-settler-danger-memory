"""X29 (PREREG_X29.md): MAP-Elites over per-settler genomes {caution, health, trust, seen} in the X28 own+seen engine,
then an elite village vs coded / B* homogeneous / CTS random on fresh seeds 40000-40299 (12- and 60-day games).
python x29_run.py -> x29.json, X29_RESULTS.md. Simulation; assumed rates."""
import os, sys, json, ctypes, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import x28_sim as S0
import x29_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); B = 2000
R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}
OWNSEEN = dict(bayes=BP, indiv="CTS", reevid=True, price="real", wt0=True)          # X28 own+seen (CTS), as x28c_validate
KEYS4 = ("caution", "health", "trust", "seen")
BSTAR = dict(caution=0.5, health=0.5, trust=0.0, seen=0.5)
GCFG = lambda gens: dict(bayes=BP, reevid=True, price="real", genomes=gens)       # genome arm (no CTS; kt, ks off)
N_EVAL_WORLDS = int(os.environ.get("X29_NWORLDS", "20"))
def log(*a): print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ---------- 0. reproduction check: x29_sim without genomes == x28_sim; B* genomes == own+seen without CTS
def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, (set, frozenset)): return a == b
    return bool(np.array_equal(np.asarray(a), np.asarray(b)))


def repro():
    out = {}
    for days in (12, 60):
        S0.DAYS = S.DAYS = days
        for name, arm, cfg in (("own+seen", "bayes", OWNSEEN), ("coded", "coded", {})):
            ok = True
            for s in range(20000, 20020):
                a, b = S0.run_world(s, arm, cfg=dict(cfg)), S.run_world(s, arm, cfg=dict(cfg))
                ok &= same(a, {k: b[k] for k in a})          # every x28 output key, exactly
            out[f"{name} {days}d x29==x28 (seeds 20000-20019)"] = ok
        noCTS = dict(OWNSEEN, indiv="")
        ok = all(same({k: v for k, v in S.run_world(s, "bayes", cfg=GCFG([BSTAR] * S.NS)).items() if k not in ("ws_eff", "wt_eff")},
                      {k: v for k, v in S.run_world(s, "bayes", cfg=noCTS).items() if k not in ("ws_eff", "wt_eff")}) for s in range(20000, 20020))
        out[f"B* genomes == own+seen without CTS {days}d (seeds 20000-20019)"] = ok
    S0.DAYS = S.DAYS = 12
    return out


REPRO = repro()
for k, v in REPRO.items(): print("CHECK", k, "PASS" if v else "FAIL")
if not all(REPRO.values()): sys.exit("reproduction check FAILED")


# ---------- helpers
def social(st):
    num = st["ws_eff"] * st["ev_seen"] + st["wt_eff"] * st["ev_told"]; tot = st["ev_own"] + num
    return np.where(tot > 0, num / np.where(tot > 0, tot, 1), 0.0)


def bold(st): return st["risk_taken"] / np.maximum(st["slots_alive"], 1)


def evaluate(g, worlds):
    o, d, bo, so = [], [], [], []
    for s in worlds:
        st = S.run_world(int(s), "bayes", cfg=GCFG([g] * S.NS)); o.append(st["yld"]); d.append(st["deaths"]); bo.append(bold(st).mean()); so.append(social(st).mean())
    return dict(fit=float(np.mean(o)), deaths=float(np.mean(d)), bold=float(np.mean(bo)), social=float(np.mean(so)))


# ---------- 1. MAP-Elites (training seeds 0-999)
SR = np.random.default_rng(29)                                   # the one fixed search seed
WORLDS = sorted(SR.choice(1000, N_EVAL_WORLDS, replace=False).tolist())
coded_tr = [S.run_world(s, "coded") for s in WORLDS]
CODED_D = float(np.mean([st["deaths"] for st in coded_tr])); CODED_O = float(np.mean([st["yld"] for st in coded_tr])); FEAS = CODED_D + 0.05
log(f"training worlds {WORLDS}; coded deaths {CODED_D:.3f} out {CODED_O:.2f}; feasibility deaths <= {FEAS:.3f}")
rand_g = [dict(zip(KEYS4, map(float, SR.random(4)))) for _ in range(200)]
rand_e = []
for k, g in enumerate(rand_g):
    rand_e.append(evaluate(g, WORLDS))
    if k % 50 == 49: log(f"random {k + 1}/200")
bv = np.array([e["bold"] for e in rand_e]); sv = np.array([e["social"] for e in rand_e])
EDGES = {"bold": np.linspace(*np.percentile(bv, [2.5, 97.5]), 9).tolist(), "social": np.linspace(*np.percentile(sv, [2.5, 97.5]), 9).tolist()}
def cell(e):
    f = lambda v, ed: int(np.clip(np.searchsorted(ed[1:-1], v, side="right"), 0, 7))
    return f(e["bold"], EDGES["bold"]), f(e["social"], EDGES["social"])
ARCH = {}; n_feas = 0
def insert(g, e):
    global n_feas
    if e["deaths"] > FEAS: return
    n_feas += 1; c = cell(e)
    if c not in ARCH or e["fit"] > ARCH[c]["fit"]: ARCH[c] = dict(e, genome=g, cell=list(c))
for g, e in zip(rand_g, rand_e): insert(g, e)
log(f"after 200 random: {len(ARCH)} cells")
for k in range(1800):
    keys = list(ARCH.keys()); par = ARCH[keys[int(SR.integers(len(keys)))]]["genome"]
    g = {q: float(np.clip(par[q] + SR.normal(0, 0.1), 0, 1)) for q in KEYS4}
    insert(g, evaluate(g, WORLDS))
    if k % 200 == 199: log(f"mutation {k + 1}/1800: {len(ARCH)} cells")
ELITES = sorted(ARCH.values(), key=lambda e: tuple(e["cell"]))
coverage = len(ELITES) / 64; qd = float(sum(e["fit"] for e in ELITES))
log(f"coverage {coverage:.3f} QD {qd:.1f} feasible evals {n_feas}/2000")

# ---------- 2. elite village: fitness >= median elite fitness, farthest-point sampling of 8 from the best
med = float(np.median([e["fit"] for e in ELITES])); pool = [e for e in ELITES if e["fit"] >= med]
span = np.array([EDGES["bold"][-1] - EDGES["bold"][0], EDGES["social"][-1] - EDGES["social"][0]])
P = np.array([[e["bold"], e["social"]] for e in pool]) / np.where(span > 0, span, 1)
chosen = [int(np.argmax([e["fit"] for e in pool]))]
while len(chosen) < min(8, len(pool)):
    dist = np.min(np.linalg.norm(P[:, None] - P[chosen][None], axis=2), axis=1); dist[chosen] = -1; chosen.append(int(np.argmax(dist)))
VILLAGE = [pool[i] for i in chosen]
while len(VILLAGE) < 8: VILLAGE.append(VILLAGE[len(VILLAGE) % len(chosen)])   # only if fewer than 8 qualify (logged)
VGEN = [v["genome"] for v in VILLAGE]
log("village genomes", [{k: round(x, 3) for k, x in g.items()} for g in VGEN])


# ---------- 3. final A/B, seeds 40000-40299, run once
def jd(av):        # copied from x26_run.py
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan


def indiv(st):     # x26_run.py: mean of avoid-set Jaccard distance and response-profile L1
    prof = st["prof"] / np.maximum(st["ntr"], 1)[:, None]; L1 = [np.abs(prof[a] - prof[b]).sum() / 5 for a in range(S.NS) for b in range(a + 1, S.NS)]
    ij, ip = jd(st["avoid"]), float(np.mean(L1)); return ij, ip, float(np.nanmean([ij, ip]))


ARMS = {"coded": ("coded", {}), "B* homogeneous": ("bayes", GCFG([BSTAR] * S.NS)), "CTS random": ("bayes", dict(OWNSEEN)), "elite village": ("bayes", GCFG(VGEN))}
TEST = range(40000, 40300); A = {}
for days in (12, 60):
    S.DAYS = days
    for k, (arm, cfg) in ARMS.items():
        rows = []
        for s in TEST:
            st = S.run_world(s, arm, cfg=cfg); ij, ip, iv = indiv(st)
            r = dict(out=st["yld"], harm=st["harm"] / st["sh"], deaths=st["deaths"], indiv=iv, indiv_j=ij, indiv_p=ip, bold=float(bold(st).mean()))
            if arm == "bayes": r["social"] = float(social(st).mean())
            rows.append(r)
        A[(k, days)] = rows
    log(f"final {days}-day done")
S.DAYS = 12

BR = np.random.default_rng(0)
def col(r, m): return np.array([x[m] for x in r], float)
def dci(a, b, m):
    x, y = col(a, m), col(b, m); ok = ~(np.isnan(x) | np.isnan(y)); x, y = x[ok], y[ok]; i = BR.integers(0, len(x), (B, len(x)))
    return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
tab = {}
for k in ARMS:
    a12, a60, c12, c60 = A[(k, 12)], A[(k, 60)], A[("coded", 12)], A[("coded", 60)]
    tab[k] = dict(out12=round(col(a12, "out").mean(), 3), out12_vs_coded=dci(a12, c12, "out"), deaths12=round(col(a12, "deaths").mean(), 4),
                  deaths12_total=int(col(a12, "deaths").sum()), deaths12_vs_coded=dci(a12, c12, "deaths"), harm12=round(col(a12, "harm").mean(), 6),
                  harm12_vs_coded=dci(a12, c12, "harm"), out60=round(col(a60, "out").mean(), 3), out60_vs_coded=dci(a60, c60, "out"),
                  deaths60_total=int(col(a60, "deaths").sum()), deaths60_vs_coded=dci(a60, c60, "deaths"),
                  indiv12=round(float(np.nanmean(col(a12, "indiv"))), 4), indiv12_j=round(float(np.nanmean(col(a12, "indiv_j"))), 4),
                  indiv12_p=round(float(np.nanmean(col(a12, "indiv_p"))), 4), indiv60=round(float(np.nanmean(col(a60, "indiv"))), 4),
                  bold12=round(col(a12, "bold").mean(), 5), social12=(round(col(a12, "social").mean(), 4) if "social" in a12[0] else None))
EV, CT, BS = A[("elite village", 12)], A[("CTS random", 12)], A[("B* homogeneous", 12)]
contr = {"elite - CTS random: indiv (12d)": dci(EV, CT, "indiv"), "elite - CTS random: indiv (60d)": dci(A[("elite village", 60)], A[("CTS random", 60)], "indiv"),
         "elite - B* homogeneous: output (12d)": dci(EV, BS, "out"), "elite - CTS random: output (12d)": dci(EV, CT, "out"),
         "B* homogeneous - CTS random: indiv (12d)": dci(BS, CT, "indiv")}
te = tab["elite village"]; tc = tab["coded"]
crit = {"1. elite output CI vs coded lies above 0 (12d)": te["out12_vs_coded"][1][0] > 0,
        "2a. elite deaths CI vs coded does not lie above 0 (12d)": not te["deaths12_vs_coded"][1][0] > 0,
        "2b. elite 60-day raw death total <= coded's": te["deaths60_total"] <= tc["deaths60_total"],
        "3. elite individuality >= CTS random's (paired CI does not lie below 0, 12d)": not contr["elite - CTS random: indiv (12d)"][1][1] < 0}
success = all(crit.values())

# prediction 4: high-trust (>= 0.5) vs low-trust (<= 0.1, 'trust-0') elites within the same boldness row
rows4 = []
for r in range(8):
    hi = [e["fit"] for e in ELITES if e["cell"][0] == r and e["genome"]["trust"] >= 0.5]; lo = [e["fit"] for e in ELITES if e["cell"][0] == r and e["genome"]["trust"] <= 0.1]
    if hi and lo: rows4.append(dict(row=r, hi_mean=round(float(np.mean(hi)), 3), lo_mean=round(float(np.mean(lo)), 3), hi_lower=bool(np.mean(hi) < np.mean(lo))))
n_hi = sum(e["genome"]["trust"] >= 0.5 for e in ELITES)
p4 = bool(n_hi > 0 and rows4 and sum(x["hi_lower"] for x in rows4) > len(rows4) / 2)
pred = {"1. MAP-Elites fills >= 50% of niches (0.6)": coverage >= 0.5,
        "2. elite village beats coded on output with death guardrails passing (0.65)": crit["1. elite output CI vs coded lies above 0 (12d)"] and crit["2a. elite deaths CI vs coded does not lie above 0 (12d)"] and crit["2b. elite 60-day raw death total <= coded's"],
        "3a. elite individuality >= CTS random's (0.55)": crit["3. elite individuality >= CTS random's (paired CI does not lie below 0, 12d)"],
        "3b. elite output >= B* homogeneous minus 3% (0.5)": te["out12"] >= 0.97 * tab["B* homogeneous"]["out12"],
        "4. high-trust elites exist but at lower fitness than trust-0 elites in the same niche row (0.6)": p4}

res = dict(label="X29; simulation, assumed rates", reproduction_check=REPRO, n_eval_worlds=N_EVAL_WORLDS, train_worlds=WORLDS,
           coded_train=dict(deaths=CODED_D, out=CODED_O, feasibility_max_deaths=FEAS), bin_edges=EDGES,
           random_init=[dict(e, genome=g) for g, e in zip(rand_g, rand_e)], n_feasible_evals=n_feas, coverage=coverage, qd_score=qd, elite_map=ELITES,
           median_elite_fitness=med, n_pool=len(pool), village=VILLAGE, village_genomes=VGEN, table=tab, contrasts=contr, success_criteria=crit, success=success,
           predictions=pred, pred4_rows=rows4, pred4_n_high_trust_elites=int(n_hi), elapsed_s=round(time.time() - T0, 1))
json.dump(res, open(os.path.join(HERE, "x29.json"), "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))

# ---------- X29_RESULTS.md
f = lambda c: f"{c[0]:+.4g} [{c[1][0]:+.4g}, {c[1][1]:+.4g}]"
yn = lambda b: "**held**" if b else "**failed**"
md = ["# X29 results (scripted; x29_run.py). Simulation; assumed rates.", "",
      "Reproduction check: " + "; ".join(f"{k}: {'PASS' if v else 'FAIL'}" for k, v in REPRO.items()), "",
      f"MAP-Elites: {N_EVAL_WORLDS} training worlds (seeds {WORLDS}); coded mean deaths {CODED_D:.3f}, feasibility deaths <= {FEAS:.3f}; 2000 evaluations, {n_feas} feasible; search seed 29.",
      f"Bin edges (2.5th-97.5th pct of 200 random genomes, 8 equal bins): boldness {np.round(EDGES['bold'], 5).tolist()}; social reliance {np.round(EDGES['social'], 4).tolist()}.",
      f"**Coverage {coverage:.3f} ({len(ELITES)}/64), QD-score {qd:.1f}.** Median elite fitness {med:.2f}; {len(pool)} elites in the pool.", "",
      "Elite map (fitness; rows = boldness bin 0-7 low to high, columns = social-reliance bin 0-7):", "", "| bold \\ social | " + " | ".join(map(str, range(8))) + " |", "|---" * 9 + "|"]
for r in range(8): md.append(f"| {r} | " + " | ".join(f"{ARCH[(r, c)]['fit']:.1f}" if (r, c) in ARCH else "" for c in range(8)) + " |")
md += ["", "Elite village (farthest-point order, settler 0 = best elite):", "", "| settler | cell | caution | health | trust | seen | fitness | deaths | boldness | social |", "|---|---|---|---|---|---|---|---|---|---|"]
for i, v in enumerate(VILLAGE): md.append(f"| {i} | {tuple(v['cell'])} | " + " | ".join(f"{v['genome'][q]:.3f}" for q in KEYS4) + f" | {v['fit']:.2f} | {v['deaths']:.3f} | {v['bold']:.5f} | {v['social']:.4f} |")
md += ["", "## Final A/B, seeds 40000-40299 (300 paired worlds)", "", "12-day games:", "",
       "| arm | output/world | vs coded [95% CI] | deaths/world | deaths total | deaths vs coded | harm/sh | harm vs coded | individuality (avoid / profile / mean) |", "|---|---|---|---|---|---|---|---|---|"]
for k, t in tab.items():
    md.append(f"| {k} | {t['out12']:.2f} | {f(t['out12_vs_coded'])} | {t['deaths12']:.3f} | {t['deaths12_total']} | {f(t['deaths12_vs_coded'])} | {t['harm12']:.5f} | {f(t['harm12_vs_coded'])} | {t['indiv12_j']:.3f} / {t['indiv12_p']:.3f} / {t['indiv12']:.3f} |")
md += ["", "60-day games:", "", "| arm | output/world | vs coded [95% CI] | deaths total | deaths vs coded | individuality |", "|---|---|---|---|---|---|"]
for k, t in tab.items(): md.append(f"| {k} | {t['out60']:.2f} | {f(t['out60_vs_coded'])} | {t['deaths60_total']} | {f(t['deaths60_vs_coded'])} | {t['indiv60']:.3f} |")
md += ["", "Contrasts (paired bootstrap, 2000 resamples):", ""] + [f"- {k}: {f(v)}" for k, v in contr.items()]
md += ["", "## Success criteria", ""] + [f"- {k}: {yn(v)}" for k, v in crit.items()] + [f"- **Overall success: {'yes' if success else 'no'}**", "",
       "Guardrail (reported, not a success criterion): elite harm/sh vs coded " + f(te["harm12_vs_coded"]) + (" (CI not above 0)" if not te["harm12_vs_coded"][1][0] > 0 else " (CI above 0)") + ". Hunger: n/a (not modelled).", "",
       "## Predictions", ""] + [f"- {k}: {yn(v)}" for k, v in pred.items()]
md += ["", f"Prediction 4 detail: {n_hi} elites with trust >= 0.5; rows with both high-trust (>= 0.5) and trust-0 (<= 0.1) elites: {rows4}", "",
       f"Elapsed {res['elapsed_s']} s."]
open(os.path.join(HERE, "X29_RESULTS.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
log("done", json.dumps({k: bool(v) for k, v in crit.items()}), json.dumps({k: bool(v) for k, v in pred.items()}))
