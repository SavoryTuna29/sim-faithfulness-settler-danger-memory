"""X24: pre-train the food/danger module in the proxy village, export JSON weights, run the offline A/B (PREREG_X24.md).
python x24_run.py [pilot]  -> x24.json, x24_weights.json, ../X24_DIGEST.md. Simulation; assumed rates."""
import os, sys, json, time, ctypes
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import x24_sim as S

try:   # modest share: below-normal priority, one thread
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception:
    pass
PILOT = len(sys.argv) > 1 and sys.argv[1] == "pilot"
N_TR, N_VA, N_TE = (40, 10, 20) if PILOT else (400, 100, 300)
HERE = os.path.dirname(os.path.abspath(__file__)); t00 = time.time()


def collect(seeds):
    log = []
    for s in seeds: S.run_world(s, "none" if s % 2 == 0 else "coded", log=log)
    out = {}
    for kind in ("food", "reg"):
        rows = [r for r in log if r[0] == kind]
        out[kind] = (S.tr([r[1] for r in rows]), S.tr([r[2] for r in rows]), np.array([r[3] for r in rows]))
    return out


class MLP:
    def __init__(s, nin, nh=16, seed=0):
        g = np.random.default_rng(seed)
        s.W1 = g.normal(0, 1 / np.sqrt(nin), (nin, nh)); s.b1 = np.zeros(nh); s.W2 = g.normal(0, 1 / np.sqrt(nh), nh); s.b2 = 0.0

    def __call__(s, X):
        Z = (np.asarray(X) - s.mu) / s.sd
        return 1 / (1 + np.exp(-(np.tanh(Z @ s.W1 + s.b1) @ s.W2 + s.b2)))

    def fit(s, X, y, Xv, yv, lr=3e-3, bs=1024, epochs=40, pat=4):
        s.mu = X.mean(0); s.sd = X.std(0) + 1e-6
        P = ["W1", "b1", "W2", "b2"]; m = {k: 0 for k in P}; v = {k: 0 for k in P}; t = 0; g = np.random.default_rng(1)
        best, bad, keep = 1e9, 0, None; s.hist = []
        for ep in range(epochs):
            idx = g.permutation(len(X))
            for b in range(0, len(X), bs):
                j = idx[b:b + bs]; Z = (X[j] - s.mu) / s.sd; H = np.tanh(Z @ s.W1 + s.b1)
                p = 1 / (1 + np.exp(-(H @ s.W2 + s.b2))); e = (p - y[j]) / len(j)
                gr = {"W2": H.T @ e, "b2": e.sum()}; dH = np.outer(e, s.W2) * (1 - H ** 2)
                gr["W1"] = Z.T @ dH; gr["b1"] = dH.sum(0); t += 1
                for k in P:
                    m[k] = 0.9 * m[k] + 0.1 * gr[k]; v[k] = 0.999 * v[k] + 0.001 * gr[k] ** 2
                    setattr(s, k, getattr(s, k) - lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8))
            pv = np.clip(s(Xv), 1e-6, 1 - 1e-6); L = float(-np.mean(yv * np.log(pv) + (1 - yv) * np.log(1 - pv))); s.hist.append(L)
            if L < best - 1e-5: best, bad, keep = L, 0, {k: np.copy(getattr(s, k)) for k in P}
            else:
                bad += 1
                if bad >= pat: break
        for k in P: setattr(s, k, keep[k])
        s.val_loss = best; return s

    def export(s, names, kind):
        return dict(kind=kind, inputs=names, transform="log1p(max(x,0))", mu=s.mu.tolist(), sd=s.sd.tolist(),
                    W1=s.W1.tolist(), b1=s.b1.tolist(), W2=s.W2.tolist(), b2=float(s.b2), hidden="tanh", output="sigmoid",
                    val_bce=round(s.val_loss, 5))


def auc(p, y):
    p = np.asarray(p); y = np.asarray(y); o = np.argsort(p); r = np.empty(len(p)); r[o] = np.arange(len(p))
    n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 - 1) / 2) / max(1, n1 * n0))


# ---------- training
tr = collect(range(N_TR)); va = collect(range(N_TR, N_TR + N_VA))
models = {}
for kind, names in (("food", S.FOOD_F), ("reg", S.REG_F)):
    Xf, Xo, y = tr[kind]; Vf, Vo, yv = va[kind]
    models[("learned", kind)] = MLP(Xf.shape[1], seed=0).fit(Xf, y, Vf, yv)
    models[("noobs", kind)] = MLP(Xo.shape[1], seed=0).fit(Xo, y, Vo, yv)
train_info = {f"{a}_{k}": dict(n_train=int(len(tr[k][2])), pos_rate=round(float(tr[k][2].mean()), 3), val_bce=round(m.val_loss, 4),
                                epochs=len(m.hist), val_auc=round(auc(m(va[k][0] if a == "learned" else va[k][1]), va[k][2]), 4))
              for (a, k), m in models.items()}
json.dump({f"{a}_{k}": m.export(S.FOOD_F if k == "food" else S.REG_F, k) for (a, k), m in models.items()},
          open(os.path.join(HERE, "x24_weights.json" if not PILOT else "x24_weights_pilot.json"), "w"), indent=1)
x1 = S.tr([[1] * 12]); t = time.perf_counter()
for _ in range(2000): models[("learned", "food")](x1)
fwd_us = (time.perf_counter() - t) / 2000 * 1e6


# ---------- offline A/B
def jacc_div(av):
    ss = list(av.values()); ds = []
    for a in range(len(ss)):
        for b in range(a + 1, len(ss)):
            u = ss[a] | ss[b]; ds.append(0.0 if not u else 1 - len(ss[a] & ss[b]) / len(u))
    return float(np.mean(ds)) if ds else np.nan


ARMS = ["none", "coded", "learned", "noobs"]; per = {}; snaps = {}
for setting in ("base", "harsh"):
    for arm in ARMS:
        mdl = {k: models[(arm, k)] for k in ("food", "reg")} if arm in ("learned", "noobs") else None
        rows = []; sp, sy, sk = [], [], []
        for s in range(10000, 10000 + N_TE):
            st = S.run_world(s, arm, mdl, harsh=(setting == "harsh")); sh = st["sh"]
            lt = [min(st["learn_t"].get(f, S.DAYS * 24 - st["first_tox"][f]), S.DAYS * 24) for f in st["first_tox"]]
            rows.append(dict(primary=st["harm"] / sh, food_sick=st["food_sick"] / sh, incidents=st["incidents"] / sh,
                             tox_eats=st["tox_eats"] / sh, hungry=st["hungry_h"] / sh, work=st["work"] / sh, deaths=st["deaths"],
                             fa_food=float(np.mean(st["fa_food"])) if st["fa_food"] else 0.0, fa_reg=float(np.mean(st["fa_reg"])) if st["fa_reg"] else 0.0,
                             learn_h=float(np.mean(lt)) if lt else np.nan,
                             learned_share=(sum(f in st["learn_t"] for f in st["first_tox"]) / len(st["first_tox"])) if st["first_tox"] else np.nan,
                             indiv=jacc_div(st.get("final_avoid", {}))))
            sp += st["snaps_p"]; sy += st["snaps_y"]; sk += st["snaps_k"]
        per[(setting, arm)] = rows; snaps[(setting, arm)] = (np.array(sp), np.array(sy), np.array(sk))

KEYS = ["primary", "food_sick", "incidents", "tox_eats", "hungry", "work", "deaths", "fa_food", "fa_reg", "learn_h", "learned_share", "indiv"]
rng = np.random.default_rng(0); B = 2000


def arr(setting, arm, k): return np.array([r[k] for r in per[(setting, arm)]], float)


def ci_mean(x):
    x = x[~np.isnan(x)]; bs = [np.mean(rng.choice(x, len(x))) for _ in range(B)]
    return [round(float(np.mean(x)), 5), [round(float(v), 5) for v in np.percentile(bs, [2.5, 97.5])]]


def ci_diff(a, b):
    ok = ~np.isnan(a) & ~np.isnan(b); a, b = a[ok], b[ok]; n = len(a); idx = rng.integers(0, n, (B, n))
    d = (a[idx] - b[idx]).mean(1); return [round(float(np.mean(a - b)), 5), [round(float(v), 5) for v in np.percentile(d, [2.5, 97.5])]]


def ci_ratio(a, b):
    n = len(a); idx = rng.integers(0, n, (B, n)); r = a[idx].mean(1) / b[idx].mean(1)
    return [round(float(a.mean() / b.mean()), 4), [round(float(v), 4) for v in np.percentile(r, [2.5, 97.5])]]


res = dict(pilot=PILOT, n_test_worlds=N_TE, train=train_info, fwd_us_numpy=round(fwd_us, 1), arms={}, diffs={}, guard={}, auc={})
for setting in ("base", "harsh"):
    res["arms"][setting] = {a: {k: ci_mean(arr(setting, a, k)) for k in KEYS} for a in ARMS}
    res["diffs"][setting] = {f"{a}-{b}": {k: ci_diff(arr(setting, a, k), arr(setting, b, k)) for k in KEYS}
                             for a, b in (("learned", "coded"), ("learned", "noobs"), ("noobs", "coded"), ("coded", "none"))}
    D = res["diffs"][setting]["learned-coded"]; wr = ci_ratio(arr(setting, "learned", "work"), arr(setting, "coded", "work"))
    g = dict(deaths=not D["deaths"][1][0] > 0, hungry=not D["hungry"][1][0] > 0, work=not wr[1][1] < 0.9, work_ratio=wr)
    win = D["primary"][1][1] < 0 and g["deaths"] and g["hungry"] and g["work"]
    social = res["diffs"][setting]["learned-noobs"]["primary"][1][1] < 0
    res["guard"][setting] = dict(g, learned_wins=win, social_adds=social)
    for a in ("learned", "noobs"):
        p, y, k = snaps[(setting, a)]
        res["auc"][f"{setting}_{a}"] = {kk: dict(auc=round(auc(p[k == kk], y[k == kk]), 4), brier=round(float(np.mean((p[k == kk] - y[k == kk]) ** 2)), 4),
                                                 n=int((k == kk).sum())) for kk in ("food", "reg")}
res["elapsed_s"] = round(time.time() - t00, 1)
json.dump(res, open(os.path.join(HERE, "x24_pilot.json" if PILOT else "x24.json"), "w"), indent=1, default=str)

# ---------- scripted digest
if not PILOT:
    md = ["# X24 digest: the learned food/danger module vs the coded rules, offline (scripted; x24_run.py)",
          "**Simulation; assumed rates.** Proxy village, PREREG_X24.md. Paired seed bootstrap over %d test worlds per arm." % N_TE, ""]
    for setting in ("base", "harsh"):
        A = res["arms"][setting]; md += [f"## {setting}", "", "| arm | harm/sh (primary) | toxic eats/sh | hungry share | work/sh | deaths/world | false aversion food / region | hours to learn | individuality |", "|---|---|---|---|---|---|---|---|---|"]
        for a in ARMS:
            x = A[a]; md.append(f"| {a} | {x['primary'][0]:.4f} {x['primary'][1]} | {x['tox_eats'][0]:.4f} | {x['hungry'][0]:.4f} | {x['work'][0]:.4f} | {x['deaths'][0]:.2f} | {x['fa_food'][0]:.3f} / {x['fa_reg'][0]:.3f} | {x['learn_h'][0]:.0f} | {x['indiv'][0]:.3f} |")
        md += ["", "| contrast | primary diff [95% CI] | deaths diff | hungry diff | false aversion food diff |", "|---|---|---|---|---|"]
        for c, D in res["diffs"][setting].items():
            md.append(f"| {c} | {D['primary'][0]:.5f} {D['primary'][1]} | {D['deaths'][0]:.2f} {D['deaths'][1]} | {D['hungry'][0]:.5f} {D['hungry'][1]} | {D['fa_food'][0]:.3f} {D['fa_food'][1]} |")
        G = res["guard"][setting]
        md += ["", f"Guardrails (learned vs coded): deaths {'pass' if G['deaths'] else 'FAIL'}, hungry {'pass' if G['hungry'] else 'FAIL'}, work {'pass' if G['work'] else 'FAIL'} (ratio {G['work_ratio']}). "
               f"**Learned wins: {G['learned_wins']}. Social learning adds: {G['social_adds']}.**", ""]
    md += ["## Model", "", "```", json.dumps(res["train"], indent=1), json.dumps(res["auc"], indent=1), "```",
           f"numpy forward pass {res['fwd_us_numpy']} µs per call (Python overhead; the C# sketch is the real budget).", "",
           "_Analysis (VS learned-AI track, filled in after the run):_", ""]
    open(os.path.join(os.path.dirname(HERE), "X24_DIGEST.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print(json.dumps({k: res[k] for k in ("train", "guard", "elapsed_s")}, indent=1, default=str))
print(json.dumps(res["arms"]["base"], default=str))
