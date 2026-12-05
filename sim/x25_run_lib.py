"""X25 (PREREG_X25.md): Bayesian-counter baseline, individuality variants, region-taboo fixes. Offline; simulation, assumed rates.
python x25_run.py -> x25.json, ../X25_DIGEST.md"""
import os, json, ctypes, itertools, collections, time
import numpy as np
import x24_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
W = json.load(open(os.path.join(HERE, "x24_weights.json"))); X24 = json.load(open(os.path.join(HERE, "x24.json")))


def fj(w):
    mu, sd, W1, b1, W2, b2 = (np.array(w[k]) for k in ("mu", "sd", "W1", "b1", "W2", "b2"))
    return lambda X: 1 / (1 + np.exp(-(np.tanh(((np.asarray(X) - mu) / sd) @ W1 + b1) @ W2 + b2)))


LM = {"food": fj(W["learned_food"]), "reg": fj(W["learned_reg"])}
TRAIN, TEST = range(100), range(10000, 10300); rng = np.random.default_rng(0); B = 2000


def jd(av):
    ss = list(av.values()); d = [0.0 if not (ss[a] | ss[b]) else 1 - len(ss[a] & ss[b]) / len(ss[a] | ss[b]) for a in range(len(ss)) for b in range(a + 1, len(ss))]
    return float(np.mean(d)) if d else np.nan


def run(arm, seeds, cfg=None, harsh=False):
    rows, src = [], collections.Counter()
    for s in seeds:
        st = S.run_world(s, arm, LM if arm == "learned" else None, harsh=harsh, cfg=cfg); sh = st["sh"]
        rows.append(dict(harm=st["harm"] / sh, deaths=st["deaths"], hungry=st["hungry_h"] / sh, work=st["work"] / sh,
                         fa_food=float(np.mean(st["fa_food"])) if st["fa_food"] else 0.0, fa_reg=float(np.mean(st["fa_reg"])) if st["fa_reg"] else 0.0,
                         indiv=jd(st.get("final_avoid", {}))))
        src.update(st.get("fa_reg_src", {}))
    return rows, dict(src)


def col(rows, k): return np.array([r[k] for r in rows], float)
def mean(rows, k): x = col(rows, k); return float(np.nanmean(x))


def ci(x):
    x = x[~np.isnan(x)]; i = rng.integers(0, len(x), (B, len(x))); return [round(float(x.mean()), 5), [round(float(v), 5) for v in np.percentile(x[i].mean(1), [2.5, 97.5])]]


def dci(a, b, k):
    x, y = col(a, k), col(b, k); ok = ~np.isnan(x) & ~np.isnan(y); x, y = x[ok], y[ok]; i = rng.integers(0, len(x), (B, len(x)))
    return [round(float((x - y).mean()), 5), [round(float(v), 5) for v in np.percentile((x[i] - y[i]).mean(1), [2.5, 97.5])]]


def summ(rows): return {k: ci(col(rows, k)) for k in ("harm", "deaths", "hungry", "work", "fa_food", "fa_reg", "indiv")}


def guard(a, c):   # learned-style guardrails vs coded (registered in X24)
    d, h = dci(a, c, "deaths"), dci(a, c, "hungry"); x, y = col(a, "work"), col(c, "work"); i = rng.integers(0, len(x), (B, len(x)))
    wr = float(np.percentile(x[i].mean(1) / y[i].mean(1), 97.5))
    return dict(deaths=not d[1][0] > 0, hungry=not h[1][0] > 0, work=not wr < 0.9)


