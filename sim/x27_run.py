"""X27 (PREREG_X27.md): learned priors / multipliers / attribution INSIDE the Bayesian counter, vs B*.
Fits from trip outcomes on training worlds 0-399 (no ground-truth rates), then the paired A/B on 20000-20299.
python x27_run.py -> x27_fit.json, x27.json, ../X27_DIGEST.md. Simulation; assumed rates."""
import os, json, ctypes, itertools, time
import numpy as np
import x27_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); rng = np.random.default_rng(0); B = 2000; NC = S.NC; ST = S.C["storm"]
R26 = json.load(open(os.path.join(HERE, "x26.json"))); BP = {k: R26["bayes_tuned"][k] for k in ("s0", "ws", "wt", "kap")}

# ---------- 1. training trip log (behaviour none / coded, outcomes only)
tl = []
for s in range(400): S.run_world(s, "none" if s % 2 == 0 else "coded", cfg=dict(triplog=tl))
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

# ---------- 3. L-prior: empirical Bayes per (biome, cause), with a given multiplier table
def fit_prior(MU):
    m0 = np.zeros((len(S.BNAMES), NC)); s0 = np.full((len(S.BNAMES), NC), 500.0)
    Eg = np.zeros((G, NC)); Yg = np.zeros((G, NC)); np.add.at(Eg, gi, MU[Ki]); np.add.at(Yg, gi, HIT)
    gb = np.zeros(G, int); gb[gi] = Bi
    for b in range(len(S.BNAMES)):
        for c in range(NC):
            sel = (gb == b) & (Eg[:, c] >= 3)
            if not sel.any() or Yg[sel, c].sum() == 0: m0[b, c] = 1e-4; continue
            m = Yg[sel, c].sum() / Eg[sel, c].sum(); th = Yg[sel, c] / Eg[sel, c]
            vt = th.var() - np.mean(m / Eg[sel, c]); m0[b, c] = m
            s0[b, c] = 500.0 if vt <= 0 else float(np.clip(m * (1 - m) / vt - 1, 1, 500))
    return m0, s0
PRI_d = fit_prior(S.MULT32); PRI_l = fit_prior(MUL)        # learned prior under designer vs learned multipliers

# ---------- 4. L-attr: per-cause w_s, w_t by predictive log-likelihood of the next trip
def fit_attr(m0b, s0b, MU):
    ws_c, wt_c, ll = np.ones(NC), np.ones(NC), {}
    for c in range(NC):
        if c == ST: continue
        best = None
        for ws, wt in itertools.product([0, 0.25, 0.5, 1, 1.5, 2], repeat=2):
            H = OH[:, c] + ws * SH[:, c]; Hs = np.maximum(H + wt * TOLD[:, c], MAP[:, c]); m0 = np.clip(m0b[Bi, c], 1e-4, 0.9); s0 = s0b[Bi, c] if np.ndim(s0b) else s0b
            a = s0 * m0 + Hs; bb = s0 * (1 - m0) + np.maximum(0, OCTX @ MU[:, c] + ws * (SCTX @ MU[:, c]) - H)
            p = np.clip(a / (a + bb) * MU[Ki, c], 1e-6, 0.95); L = float(np.sum(HIT[:, c] * np.log(p) + (1 - HIT[:, c]) * np.log(1 - p)))
            if best is None or L > best[0]: best = (L, ws, wt)
        ws_c[c], wt_c[c] = best[1], best[2]; ll[S.CAUSES[c]] = dict(ws=best[1], wt=best[2])
    return ws_c, wt_c, ll
ATT_d = fit_attr(S.PRIOR, BP["s0"], S.MULT32); ATT_l = fit_attr(PRI_l[0], PRI_l[1], MUL)
fit = dict(n_trips=len(tl), beta=beta, mult_learned_vs_designer={S.CAUSES[c]: dict(learned=np.round(MUL[[16 + 0, 8 + 0, 1 * 0 + 4, 2, 1], c], 3).tolist(),
                                                                                   designer=np.round(S.MULT32[[16, 8, 4, 2, 1], c], 3).tolist()) for c in range(NC)},
           mult_rows="[night, storm, armed, gear, group] each alone vs a plain day trip",
           prior_learned_mean=np.round(PRI_l[0], 4).tolist(), prior_designer=np.round(S.PRIOR, 4).tolist(), prior_strength_learned=np.round(PRI_l[1], 1).tolist(),
           attr_designer_base=ATT_d[2], attr_learned_base=ATT_l[2])
json.dump(fit, open(os.path.join(HERE, "x27_fit.json"), "w"), indent=1)

# ---------- 5. paired A/B
BASE = dict(bayes=BP, health_aware=True, indiv="CTS", reevid=True)
ARMS = {"B*": BASE, "L-prior": dict(BASE, prior=PRI_d[0], s0_bc=PRI_d[1]), "L-mult": dict(BASE, mults=MUL), "L-attr": dict(BASE, ws_c=ATT_d[0], wt_c=ATT_d[1]),
        "L-all": dict(BASE, prior=PRI_l[0], s0_bc=PRI_l[1], mults=MUL, ws_c=ATT_l[0], wt_c=ATT_l[1])}
ARMS["B*-own"] = dict(BASE, own_only=True); ARMS["L-all-own"] = dict(ARMS["L-all"], own_only=True)
TEST = range(20000, 20300)


def jd(av):
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan


def run(arm, cfg):
    out = []
    for s in TEST:
        st = S.run_world(s, arm, cfg=cfg); sh = st["sh"]; prof = st["prof"] / np.maximum(st["ntr"], 1)[:, None]
        L1 = float(np.mean([np.abs(prof[a] - prof[b]).sum() / 5 for a in range(S.NS) for b in range(a + 1, S.NS)]))
        out.append(dict(harm=st["harm"] / sh, deaths=st["deaths"], yld=st["yld"] / sh, indiv=np.nanmean([jd(st["avoid"]), L1]), fa=float(np.mean(st["fa"])) if st["fa"] else 0.0,
                        seen_share=st["w_seen"] / max(1, st["w_harms"]), told_share=st["w_told"] / max(1, st["w_harms"]),
                        own_h=float(st["own_h"].mean()), seen_h=float(st["seen_h"].mean()), told_h=float(st["told_h"].mean())))
    return out


def col(r, k): return np.array([x[k] for x in r], float)
def mean(r, k): return float(np.nanmean(col(r, k)))
def dci(a, b, k):
    x, y = col(a, k), col(b, k); i = rng.integers(0, len(x), (B, len(x))); return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
def ratio(a, b, k):
    x, y = col(a, k), col(b, k); i = rng.integers(0, len(x), (B, len(x))); return [round(float(x.mean() / y.mean()), 3), [round(float(v), 3) for v in np.percentile(x[i].mean(1) / y[i].mean(1), [2.5, 97.5])]]


res = dict(label="X27; simulation, assumed rates", fit_file="x27_fit.json", settings={})
for setting in ("base", "visible"):
    vis = setting == "visible"; names = list(ARMS) if not vis else ["B*", "B*-own", "L-all", "L-all-own"]
    co = run("coded", dict(visible=vis)); A = {k: run("bayes", dict(ARMS[k], visible=vis)) for k in names}; b = A["B*"]; bh = mean(b, "harm")
    tab = {}
    for k, r in A.items():
        d = dci(r, b, "harm"); dd = dci(r, b, "deaths"); yr = ratio(r, b, "yld")
        tab[k] = dict(harm=round(mean(r, "harm"), 5), deaths=round(mean(r, "deaths"), 3), yld=round(mean(r, "yld"), 4), indiv=round(mean(r, "indiv"), 3), fa=round(mean(r, "fa"), 3),
                      vs_Bstar=d, deaths_vs_Bstar=dd, yld_ratio_vs_Bstar=yr,
                      beats=(d[1][1] < 0 and not dd[1][0] > 0 and not yr[1][1] < 0.95), matches=(d[1][0] >= -0.1 * bh and d[1][1] <= 0.1 * bh),
                      vs_coded=dict(harm=dci(r, co, "harm"), deaths=dci(r, co, "deaths"), yld=ratio(r, co, "yld")))
    obs = {f"{a} (own - full)": dci(A[f"{a}-own"], A[a], "harm") for a in ("B*", "L-all")}
    wit = {k: round(mean(A["B*"], k), 3) for k in ("seen_share", "told_share", "own_h", "seen_h", "told_h")}
    res["settings"][setting] = dict(table=tab, observation=obs, observation_helps={k: v[1][0] > 0 for k, v in obs.items()}, witness_Bstar=wit,
                                    coded=dict(harm=round(mean(co, "harm"), 5), deaths=round(mean(co, "deaths"), 3), yld=round(mean(co, "yld"), 4)))
res["elapsed_s"] = round(time.time() - T0, 1)
json.dump(res, open(os.path.join(HERE, "x27.json"), "w"), indent=1, default=str)

md = ["# X27 digest: learned parts inside the structured counter (scripted; x27_run.py). Simulation; assumed rates.",
      f"Fitted from {len(tl)} training trips (outcomes only). Test: 300 paired worlds. B* = bayes + health-aware + CTS + two-source, designer priors and multipliers.", ""]
for setting, S_ in res["settings"].items():
    md += [f"## {setting}", f"Coded: harm {S_['coded']['harm']}, deaths {S_['coded']['deaths']}, yield {S_['coded']['yld']}.", "",
           "| arm | harm/sh | vs B* [CI] | deaths | yield ratio vs B* | individuality | false aversion | beats B* | matches B* (±10%) | vs coded: harm / deaths / yield |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, t in S_["table"].items():
        vc = t["vs_coded"]; md.append(f"| {k} | {t['harm']} | {t['vs_Bstar']} | {t['deaths']} {t['deaths_vs_Bstar']} | {t['yld_ratio_vs_Bstar']} | {t['indiv']} | {t['fa']} | {t['beats']} | {t['matches']} | {vc['harm'][0]} {vc['harm'][1]} / {vc['deaths'][0]} / {vc['yld'][0]} |")
    md += ["", f"Observation (own-only minus full, harm; > 0 means observing helps): {S_['observation']}", f"Witness stats under B*: {S_['witness_Bstar']}", ""]
md += ["## Fitted components", "```", json.dumps({k: fit[k] for k in ("beta", "mult_learned_vs_designer", "attr_designer_base", "attr_learned_base")}, indent=0)[:6000], "```", "",
       "_Analysis (VS learned-AI track):_", ""]
open(os.path.join(os.path.dirname(HERE), "X27_DIGEST.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("done", res["elapsed_s"])
