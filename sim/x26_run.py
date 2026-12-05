"""X26 (PREREG_X26.md): trips and threats. Train learned/noobs on soft labels, tune bayes, run the paired A/B.
python x26_run.py -> x26.json, x26_weights.json, ../X26_DIGEST.md. Simulation; assumed rates."""
import os, json, ctypes, itertools, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import x26_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); rng = np.random.default_rng(0); B = 2000


class MLP:
    def __init__(s, nin, nh=32, seed=0):
        g = np.random.default_rng(seed); s.W1 = g.normal(0, 1 / np.sqrt(nin), (nin, nh)); s.b1 = np.zeros(nh); s.W2 = g.normal(0, 1 / np.sqrt(nh), nh); s.b2 = -3.0

    def __call__(s, X):
        return 1 / (1 + np.exp(-(np.tanh(((np.asarray(X) - s.mu) / s.sd) @ s.W1 + s.b1) @ s.W2 + s.b2)))

    def fit(s, X, y, Xv, yv, lr=3e-3, bs=2048, epochs=40, pat=4):
        s.mu = X.mean(0); s.sd = X.std(0) + 1e-6; P = ["W1", "b1", "W2", "b2"]; m = {k: 0 for k in P}; v = {k: 0 for k in P}; t = 0; g = np.random.default_rng(1)
        best, bad, keep = 1e9, 0, None
        for ep in range(epochs):
            idx = g.permutation(len(X))
            for b in range(0, len(X), bs):
                j = idx[b:b + bs]; Z = (X[j] - s.mu) / s.sd; H = np.tanh(Z @ s.W1 + s.b1); p = 1 / (1 + np.exp(-(H @ s.W2 + s.b2))); e = (p - y[j]) / len(j)
                gr = {"W2": H.T @ e, "b2": e.sum()}; dH = np.outer(e, s.W2) * (1 - H ** 2); gr["W1"] = Z.T @ dH; gr["b1"] = dH.sum(0); t += 1
                for k in P:
                    m[k] = 0.9 * m[k] + 0.1 * gr[k]; v[k] = 0.999 * v[k] + 0.001 * gr[k] ** 2
                    setattr(s, k, getattr(s, k) - lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8))
            pv = np.clip(s(Xv), 1e-6, 1 - 1e-6); L = float(-np.mean(yv * np.log(pv) + (1 - yv) * np.log(1 - pv)))
            if L < best - 1e-6: best, bad, keep = L, 0, {k: np.copy(getattr(s, k)) for k in P}
            else:
                bad += 1
                if bad >= pat: break
        for k in P: setattr(s, k, keep[k])
        s.val = best; s.epochs = ep + 1; return s

    def export(s):
        return dict(inputs=NAMES, transform="evidence block already log1p; one-hots and context raw", mu=s.mu.tolist(), sd=s.sd.tolist(), W1=s.W1.tolist(),
                    b1=s.b1.tolist(), W2=s.W2.tolist(), b2=float(s.b2), hidden="tanh", output="sigmoid (per-trip harm probability for one cause)", val_bce=s.val)


NAMES = [f"cause_{c}" for c in S.CAUSES] + [f"biome_{b}" for b in S.BNAMES] + ["own_trips", "own_trips_night", "own_harm", "own_harm_night", "own_harm_protected",
         "seen_trips", "seen_trips_night", "seen_harm", "seen_harm_night", "told_harm", "map_harm", "day", "night", "storm", "armed", "gear", "group"]


def collect(seeds):
    log = []
    for s in seeds: S.run_world(s, "none" if s % 2 == 0 else "coded", log=log)
    return np.concatenate([l[0] for l in log]), np.concatenate([l[1] for l in log]), np.concatenate([l[2] for l in log])


Xt, Xot, yt = collect(range(400)); Xv, Xov, yv = collect(range(400, 500))
LM = MLP(S.NF).fit(Xt, yt, Xv, yv); NO = MLP(S.NF).fit(Xot, yt, Xov, yv)
def mae(m, X, y): return round(float(np.mean(np.abs(m(X) - y))), 5)
train = dict(n=len(yt), learned=dict(val_bce=round(LM.val, 5), epochs=LM.epochs, val_mae=mae(LM, Xv, yv)), noobs=dict(val_bce=round(NO.val, 5), epochs=NO.epochs, val_mae=mae(NO, Xov, yv)),
             label_mean=round(float(yt.mean()), 4))
json.dump(dict(learned=LM.export(), noobs=NO.export()), open(os.path.join(HERE, "x26_weights.json"), "w"))


def jd(av):
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan


def run(arm, seeds, cfg=None):
    rows = []
    for s in seeds:
        st = S.run_world(s, arm, LM if arm == "learned" else NO if arm == "noobs" else None, cfg=cfg); sh = st["sh"]; nt = max(1, st["n_trips"])
        prof = st["prof"] / np.maximum(st["ntr"], 1)[:, None]; L1 = [np.abs(prof[a] - prof[b]).sum() / 5 for a in range(S.NS) for b in range(a + 1, S.NS)]
        ij, ip = jd(st["avoid"]), float(np.mean(L1))
        rows.append(dict(harm=st["harm"] / sh, deaths=st["deaths"], yld=st["yld"] / sh, fa=float(np.mean(st["fa"])) if st["fa"] else 0.0,
                         indiv_j=ij, indiv_p=ip, indiv=np.nanmean([ij, ip]), armed=st["armed"] / nt, gear=st["gear"] / nt, group=st["group"] / nt,
                         night=st["night"] / nt, home=st["home"] / (st["home"] + st["n_trips"]),
                         **{f"h_{c}": st["by_cause"][k] / sh for k, c in enumerate(S.CAUSES)}, **{f"d_{c}": st["deaths_by"][k] for k, c in enumerate(S.CAUSES)}))
    return rows


def col(r, k): return np.array([x[k] for x in r], float)
def mean(r, k): return float(np.nanmean(col(r, k)))
def ci(x): x = x[~np.isnan(x)]; i = rng.integers(0, len(x), (B, len(x))); return [round(float(x.mean()), 5), [round(float(v), 5) for v in np.percentile(x[i].mean(1), [2.5, 97.5])]]
def dci(a, b, k):
    x, y = col(a, k), col(b, k); i = rng.integers(0, len(x), (B, len(x)))
    return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]
def guard(a, c):
    d = dci(a, c, "deaths"); x, y = col(a, "yld"), col(c, "yld"); i = rng.integers(0, len(x), (B, len(x))); q = np.percentile(x[i].mean(1) / y[i].mean(1), [2.5, 97.5])
    return dict(deaths=not d[1][0] > 0, yld=not q[1] < 0.9, yld_ratio=[round(float(x.mean() / y.mean()), 3), [round(float(v), 3) for v in q]])
KEYS = ["harm", "deaths", "yld", "fa", "indiv", "indiv_j", "indiv_p", "armed", "gear", "group", "night", "home"]
def summ(r): return {k: ci(col(r, k)) for k in KEYS}


# tune bayes on training worlds
ctr = run("coded", range(100)); grid = []
for s0, ws, wt, kap in itertools.product([1, 2, 4], [0.5, 1], [0.5, 1], [0, 0.5, 1]):
    bp = dict(s0=s0, ws=ws, wt=wt, kap=kap); r = run("bayes", range(100), dict(bayes=bp))
    ok = mean(r, "deaths") <= mean(ctr, "deaths") and mean(r, "yld") >= 0.9 * mean(ctr, "yld")
    grid.append(dict(bp, harm=round(mean(r, "harm"), 5), yld=round(mean(r, "yld"), 4), ok=ok))
best = min([g for g in grid if g["ok"]] or grid, key=lambda g: g["harm"]); BP = {k: best[k] for k in ("s0", "ws", "wt", "kap")}

TEST = range(20000, 20300)
A = {"none": run("none", TEST), "coded": run("coded", TEST), "learned": run("learned", TEST), "noobs": run("noobs", TEST), "bayes": run("bayes", TEST, dict(bayes=BP)),
     "learned+CTS+reevid": run("learned", TEST, dict(indiv="CTS", reevid=True)), "bayes+CTS+reevid": run("bayes", TEST, dict(bayes=BP, indiv="CTS", reevid=True))}
co, le, ba = A["coded"], A["learned"], A["bayes"]; lh = mean(le, "harm")
d_bl = dci(ba, le, "harm")
res = dict(label="X26; simulation, assumed rates", train=train, bayes_tuned=best, bayes_grid=grid,
           arms={k: summ(v) for k, v in A.items()},
           causes={k: {c: round(mean(v, f"h_{c}"), 5) for c in S.CAUSES} for k, v in A.items()},
           deaths_by={k: {c: round(mean(v, f"d_{c}"), 3) for c in S.CAUSES} for k, v in A.items()},
           contrasts={f"{a}-{b}": dci(A[a], A[b], "harm") for a, b in (("learned", "coded"), ("bayes", "coded"), ("bayes", "learned"), ("learned", "noobs"), ("coded", "none"))},
           guard={k: guard(A[k], co) for k in A if k not in ("coded", "none")})
res["verdicts"] = dict(
    learned_beats_coded=res["contrasts"]["learned-coded"][1][1] < 0 and res["guard"]["learned"]["deaths"] and res["guard"]["learned"]["yld"],
    bayes_beats_coded=res["contrasts"]["bayes-coded"][1][1] < 0 and res["guard"]["bayes"]["deaths"] and res["guard"]["bayes"]["yld"],
    bayes_vs_learned=("prefer bayes" if d_bl[1][1] <= 0.10 * lh else "learned clearly wins" if d_bl[1][0] > 0.10 * lh else "inconclusive at the 10% margin"),
    observation_adds=res["contrasts"]["learned-noobs"][1][1] < 0,
    coded_vs_none_reduction=round(1 - mean(co, "harm") / mean(A["none"], "harm"), 3),
    indiv_target={k: dict(harm_ratio=round(mean(A[k], "harm") / mean(A[k.split("+")[0]], "harm"), 3), indiv=round(mean(A[k], "indiv"), 3), coded_indiv=round(mean(co, "indiv"), 3),
                          meets=mean(A[k], "harm") <= 1.10 * mean(A[k.split("+")[0]], "harm") and mean(A[k], "indiv") >= mean(co, "indiv"))
                  for k in ("learned+CTS+reevid", "bayes+CTS+reevid")})
res["elapsed_s"] = round(time.time() - T0, 1)
json.dump(res, open(os.path.join(HERE, "x26.json"), "w"), indent=1, default=str)

f = lambda v, n=4: f"{v[0]:.{n}f}"
md = ["# X26 digest: trips and threats (scripted; x26_run.py). Simulation; assumed rates.", f"300 paired test worlds (seeds 20000–20299). Training: {train}.",
      f"Bayes tuned on training worlds: {BP}.", "",
      "| arm | harm/sh [CI] | deaths | yield/sh | armed | gear | group | evening trips | home | false aversion | individuality (avoid / profile / mean) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for k, v in res["arms"].items():
    md.append(f"| {k} | {v['harm'][0]:.5f} {v['harm'][1]} | {f(v['deaths'], 2)} | {f(v['yld'])} | {f(v['armed'], 2)} | {f(v['gear'], 2)} | {f(v['group'], 2)} | {f(v['night'], 2)} | {f(v['home'], 2)} | {f(v['fa'], 3)} | {f(v['indiv_j'], 3)} / {f(v['indiv_p'], 3)} / {f(v['indiv'], 3)} |")
md += ["", "| contrast | harm diff [95% CI] |", "|---|---|"] + [f"| {k} | {v} |" for k, v in res["contrasts"].items()]
md += ["", "Guardrails vs coded: " + "; ".join(f"{k}: deaths {'pass' if g['deaths'] else 'FAIL'}, yield {'pass' if g['yld'] else 'FAIL'} {g['yld_ratio']}" for k, g in res["guard"].items()), "",
       "**Verdicts:** " + json.dumps(res["verdicts"]), "", "Harm per settler-hour by cause:", "", "| arm | " + " | ".join(S.CAUSES) + " |", "|---" * (len(S.CAUSES) + 1) + "|"]
for k, v in res["causes"].items(): md.append(f"| {k} | " + " | ".join(f"{v[c]:.5f}" for c in S.CAUSES) + " |")
md += ["", "Deaths per world by cause (the harm that took the last health):", "", "| arm | " + " | ".join(S.CAUSES) + " |", "|---" * (len(S.CAUSES) + 1) + "|"]
for k, v in res["deaths_by"].items(): md.append(f"| {k} | " + " | ".join(f"{v[c]:.2f}" for c in S.CAUSES) + " |")
md += ["", "_Analysis (VS learned-AI track):_", ""]
open(os.path.join(os.path.dirname(HERE), "X26_DIGEST.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("done", res["elapsed_s"], json.dumps(res["verdicts"]))
