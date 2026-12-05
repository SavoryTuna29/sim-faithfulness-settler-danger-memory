"""X28 (PREREG_X28.md): learned priors / multipliers / attribution INSIDE the Bayesian counter, vs B*.
Fits from trip outcomes on training worlds 0-399 (no ground-truth rates), then the paired A/B on 20000-20299.
python x27_run.py -> x27_fit.json, x27.json, ../X27_DIGEST.md. Simulation; assumed rates."""
import os, json, ctypes, itertools, time
import numpy as np
import x28_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); rng = np.random.default_rng(0); B = 2000; NC = S.NC; ST = S.C["storm"]
R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}

# ---------- 1. training trip log (behaviour none / coded, outcomes only)
tl = []
for s in range(400): S.run_world(s, "none" if s % 2 == 0 else "coded", cfg=dict(triplog=tl, explore=0.3))
Wd = np.array([t[0] for t in tl]); Rg = np.array([t[1] for t in tl]); Bi = np.array([t[2] for t in tl]); Ki = np.array([t[3] for t in tl])
OH, SH, TOLD, MAP = (np.array([t[j] for t in tl], float) for j in (4, 5, 6, 7)); OCTX, SCTX = (np.array([t[j] for t in tl], float) for j in (8, 9)); HIT = np.array([t[10] for t in tl], float)
X5 = np.array([[n, s_, a, g, gp] for n, s_, a, g, gp in S.CTX32], float)      # 32 x 5 context bits
grp = Wd * S.R + Rg; ug, gi = np.unique(grp, return_inverse=True); G = len(ug)

# ---------- 2. L-mult: conditional (multinomial) log-linear fit per cause, within (world, region)
Ngk = np.zeros((G, 32)); np.add.at(Ngk, (gi, Ki), 1)
MUL = S.MULT32.copy(); beta = {}
for c in range(NC):
    if c == ST: beta[S.CAUSES[c]] = "designer (storm only in storms)"; continue
    Y = np.zeros((G, 32)); np.add.at(Y, (gi, Ki), HIT[:, c]); keep = Y.sum(1) > 0; Yg, Ng = Y[keep], Ngk[keep]
    b = np.zeros(5)
    for it in range(3000):
        eta = np.exp(X5 @ b); P = Ng * eta[None]; P /= np.maximum(P.sum(1, keepdims=True), 1e-12)
        grad = (Yg @ X5).sum(0) - (Yg.sum(1)[:, None] * (P @ X5)).sum(0) - 0.01 * b
        b += 0.5 * grad / max(1.0, Yg.sum())
    beta[S.CAUSES[c]] = np.round(b, 3).tolist(); MUL[:, c] = np.exp(X5 @ b)


CELLS = {"wolf": "armed", "bear": "armed", "hyena": "armed", "drifter": "armed", "cold": "gear", "heat": "gear"}
row = {"armed": 4, "gear": 2}; rec = {}
for c, k in CELLS.items():
    ci = S.C[c]; L, D = float(MUL[row[k], ci]), float(S.MULT32[row[k], ci]); rec[f"{c} {k}"] = dict(learned=round(L, 3), designer=D, within30=bool(abs(L / D - 1) <= 0.30))
fit = dict(n_trips=len(tl), beta=beta, recovery=rec, all_six_within30=all(v["within30"] for v in rec.values()),
           mult_learned_vs_designer={S.CAUSES[c]: dict(learned=np.round(MUL[[16, 8, 4, 2, 1], c], 3).tolist(), designer=np.round(S.MULT32[[16, 8, 4, 2, 1], c], 3).tolist()) for c in range(NC)})
json.dump(fit, open(os.path.join(HERE, "x28_fit.json"), "w"), indent=1)

BASE = dict(bayes=BP, indiv="CTS", reevid=True)
ARMS = {"coded": ("coded", {}), "B*-old": ("bayes", dict(BASE, health_aware=True)), "full": ("bayes", dict(BASE, price="real")),
        "own+seen": ("bayes", dict(BASE, price="real", wt0=True)), "own": ("bayes", dict(BASE, price="real", own_only=True)),
        "oracle": ("bayes", dict(BASE, price="real", oracle=True)), "L-mult-x": ("bayes", dict(BASE, price="real", mults=MUL))}
TEST = range(20000, 20300); A = {}
for k, (arm, cfg) in ARMS.items():
    A[k] = []
    for s in TEST:
        st = S.run_world(s, arm, cfg=cfg); A[k].append(dict(out=st["yld"], harm=st["harm"] / st["sh"], deaths=st["deaths"]))
def col(r, k): return np.array([x[k] for x in r], float)
def dci(a, b, k):
    x, y = col(a, k), col(b, k); i = rng.integers(0, len(x), (B, len(x))); return [round(float((x - y).mean()), 4), [round(float(v), 4) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
co = A["coded"]; tab = {}
for k, r in A.items():
    g = dict(deaths=not dci(r, co, "deaths")[1][0] > 0, harm=not dci(r, co, "harm")[1][0] > 0)
    tab[k] = dict(out=round(col(r, "out").mean(), 2), harm=round(col(r, "harm").mean(), 5), deaths=round(col(r, "deaths").mean(), 3), out_vs_coded=dci(r, co, "out"), guard=g)
ladder = {"own+seen - own": dci(A["own+seen"], A["own"], "out"), "full - own+seen": dci(A["full"], A["own+seen"], "out"), "oracle - full": dci(A["oracle"], A["full"], "out"),
          "full - own": dci(A["full"], A["own"], "out"), "oracle - own": dci(A["oracle"], A["own"], "out")}
fo = col(A["full"], "out").mean(); lm = dci(A["L-mult-x"], A["full"], "out")
res = dict(label="X28; simulation, assumed rates", fit=fit, table=tab, ladder=ladder, full_vs_old=dci(A["full"], A["B*-old"], "out"),
           deaths_full_vs_old=dci(A["full"], A["B*-old"], "deaths"), lmult_vs_full=lm,
           lmult_matches=bool(lm[1][0] >= -0.05 * fo and lm[1][1] <= 0.05 * fo), elapsed_s=round(time.time() - T0, 1))
json.dump(res, open(os.path.join(HERE, "x28.json"), "w"), indent=1, default=str)
md = ["# X28 digest (scripted; x28_run.py). Simulation; assumed rates.", "Primary: total village output per world (300 paired worlds). Guardrails vs coded: deaths, harm.", "",
      "| arm | output/world | vs coded [CI] | harm/sh | deaths/world | guardrails |", "|---|---|---|---|---|---|"]
for k, t in tab.items(): md.append(f"| {k} | {t['out']} | {t['out_vs_coded']} | {t['harm']} | {t['deaths']} | {t['guard']} |")
md += ["", "Value-of-information ladder (output differences): " + json.dumps(ladder), "",
       f"full minus B*-old: output {res['full_vs_old']}, deaths {res['deaths_full_vs_old']}", f"L-mult-x minus full: {lm} (matches within 5%: {res['lmult_matches']})", "",
       "Exploration recovery (learned vs designer; target within 30%): " + json.dumps(rec), "", "_Analysis (VS learned-AI track):_", ""]
open(os.path.join(os.path.dirname(HERE), "X28_DIGEST.md"), "w", encoding="utf-8").write(chr(10).join(md) + chr(10))
print("done", res["elapsed_s"])
