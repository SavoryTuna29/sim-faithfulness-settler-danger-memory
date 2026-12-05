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


res = dict(label="X25, registered in PREREG_X25.md; simulation, assumed rates")
ref = {st_: {a: run(a, TEST, harsh=(st_ == "harsh"))[0] for a in ("coded", "learned")} for st_ in ("base", "harsh")}
res["reproduces_x24"] = {st_: abs(mean(ref[st_]["learned"], "harm") - X24["arms"][st_]["learned"]["primary"][0]) < 1e-5 for st_ in ref}
LH = mean(ref["base"]["learned"], "harm"); CI_IND = mean(ref["base"]["coded"], "indiv")

# ---- Part 1: Bayesian counter, tuned on training worlds
ctr = run("coded", TRAIN)[0]; grid = []
for s0, ws, wt, thf, thr in itertools.product([1, 2, 4], [0.5, 1], [0.5, 1], [0.2, 0.35], [0.05, 0.1]):
    bp = dict(s0=s0, ws=ws, wt=wt, thf=thf, thr=thr); r = run("bayes", TRAIN, dict(bayes=bp))[0]
    ok = mean(r, "deaths") <= mean(ctr, "deaths") and mean(r, "hungry") <= mean(ctr, "hungry") + 0.005
    grid.append(dict(bp, harm=round(mean(r, "harm"), 5), deaths=mean(r, "deaths"), hungry=round(mean(r, "hungry"), 4), ok=ok))
okg = [g for g in grid if g["ok"]]; best = min(okg or grid, key=lambda g: g["harm"])
BP = {k: best[k] for k in ("s0", "ws", "wt", "thf", "thr")}
p1 = dict(tuned=best, n_ok=len(okg), test={})
for st_ in ("base", "harsh"):
    b = run("bayes", TEST, dict(bayes=BP), st_ == "harsh")[0]; L = ref[st_]["learned"]; d = dci(b, L, "harm"); lh = mean(L, "harm")
    verdict = ("prefer bayes" if d[1][1] <= 0.10 * lh and all(guard(b, ref[st_]["coded"]).values()) else
               "learned clearly wins" if d[1][0] > 0.10 * lh else "inconclusive at the 10% margin")
    p1["test"][st_] = dict(bayes=summ(b), learned=summ(L), bayes_minus_learned=dci(b, L, "harm"), deaths_diff=dci(b, L, "deaths"),
                           fa_food_diff=dci(b, L, "fa_food"), guard_vs_coded=guard(b, ref[st_]["coded"]), verdict=verdict)
res["part1"] = p1; ENGINE = "bayes" if p1["test"]["base"]["verdict"] == "prefer bayes" else "learned"

# ---- Part 2: individuality variants (on learned; the chosen one also on bayes)
p2 = {}
for name, ind in (("I-C", "C"), ("I-T", "T"), ("I-S", "S"), ("I-CTS", "CTS"), ("I-CTSP", "CTSP")):
    r = run("learned", TEST, dict(indiv=ind))[0]; hr = mean(r, "harm") / LH
    p2[name] = dict(summ(r), harm_ratio=round(hr, 3), meets=hr <= 1.10 and mean(r, "indiv") >= CI_IND, n_comp=len(ind), ind=ind)
meet = [k for k, v in p2.items() if v["meets"]]
if meet: pick2, why2 = min(meet, key=lambda k: (p2[k]["n_comp"], p2[k]["harm_ratio"])), "meets the target with the fewest components"
else:
    under = [k for k, v in p2.items() if v["harm_ratio"] <= 1.10]
    pick2 = max(under, key=lambda k: p2[k]["indiv"][0]) if under else min(p2, key=lambda k: p2[k]["harm_ratio"])
    why2 = "NONE met the target; best trade-off = highest individuality with harm <= 1.10x" if under else "NONE met the target; lowest harm"
br = run("bayes", TEST, dict(bayes=BP, indiv=p2[pick2]["ind"]))[0]
res["part2"] = dict(variants=p2, coded_indiv=CI_IND, pick=pick2, why=why2, bayes_with_pick=dict(summ(br), harm_ratio=round(mean(br, "harm") / LH, 3)))

# ---- Part 3: region taboos
_, diag = run("learned", TEST)
p3 = dict(diagnosis_learned=diag, variants={})
for name, cfg in (("R-decay", dict(decay=72)), ("R-reevid", dict(reevid=True)), ("R-both", dict(decay=72, reevid=True))):
    r, dg = run("learned", TEST, cfg); hr = mean(r, "harm") / LH
    p3["variants"][name] = dict(summ(r), harm_ratio=round(hr, 3), meets=mean(r, "fa_reg") <= 0.005 and hr <= 1.05, cfg=cfg, n_comp=len(cfg), diagnosis=dg)
m3 = [k for k, v in p3["variants"].items() if v["meets"]]
pick3 = min(m3, key=lambda k: (p3["variants"][k]["n_comp"], p3["variants"][k]["fa_reg"][0])) if m3 else min(p3["variants"], key=lambda k: p3["variants"][k]["fa_reg"][0])
p3["pick"] = pick3; p3["why"] = "meets the target with the fewest components" if m3 else "NONE met the target; lowest false region aversion"
res["part3"] = p3

# ---- Final combination (untuned)
cfg = dict(p3["variants"][pick3]["cfg"], indiv=p2[pick2]["ind"]); cfg.update(bayes=BP) if ENGINE == "bayes" else None
fin = {}
for st_ in ("base", "harsh"):
    r = run(ENGINE, TEST, cfg, st_ == "harsh")[0]
    fin[st_] = dict(combo=summ(r), vs_learned=dci(r, ref[st_]["learned"], "harm"), vs_coded=dci(r, ref[st_]["coded"], "harm"),
                    harm_ratio=round(mean(r, "harm") / mean(ref[st_]["learned"], "harm"), 3), guard_vs_coded=guard(r, ref[st_]["coded"]),
                    coded=summ(ref[st_]["coded"]), learned=summ(ref[st_]["learned"]))
res["final"] = dict(engine=ENGINE, cfg={k: v for k, v in cfg.items()}, results=fin); res["elapsed_s"] = round(time.time() - T0, 1)
json.dump(res, open(os.path.join(HERE, "x25.json"), "w"), indent=1, default=str)

# ---- scripted digest
f = lambda v: f"{v[0]:.4f} {v[1]}"
md = ["# X25 digest (scripted; x25_run.py). Simulation; assumed rates.", f"Reproduces X24's learned arm: {res['reproduces_x24']}. 300 test worlds, paired bootstrap.", "",
      "## Part 1: Bayesian counter vs learned", f"Tuned on training worlds (best of 48, {len(okg)} within limits): {BP}.", "",
      "| setting | bayes harm | learned harm | bayes − learned [CI] | deaths diff | false aversion food (B / L) | guardrails vs coded | verdict |", "|---|---|---|---|---|---|---|---|"]
for st_, t in p1["test"].items():
    md.append(f"| {st_} | {f(t['bayes']['harm'])} | {f(t['learned']['harm'])} | {t['bayes_minus_learned']} | {t['deaths_diff']} | {t['bayes']['fa_food'][0]:.3f} / {t['learned']['fa_food'][0]:.3f} | {t['guard_vs_coded']} | **{t['verdict']}** |")
md += ["", f"## Part 2: individuality (target: harm ≤ 1.10× learned, individuality ≥ coded {CI_IND:.3f})", "",
       "| variant | harm (× learned) | individuality | deaths | false aversion food / region | meets |", "|---|---|---|---|---|---|"]
for k, v in p2.items():
    md.append(f"| {k} | {v['harm'][0]:.4f} ({v['harm_ratio']}×) | {f(v['indiv'])} | {v['deaths'][0]:.2f} | {v['fa_food'][0]:.3f} / {v['fa_reg'][0]:.3f} | {v['meets']} |")
bw = res["part2"]["bayes_with_pick"]
md += ["", f"Pick: **{pick2}** ({why2}). Bayes with {pick2}: harm {bw['harm'][0]:.4f} ({bw['harm_ratio']}× learned), individuality {bw['indiv'][0]:.3f}.", "",
       "## Part 3: false region taboos (target: ≤ 0.005 with harm ≤ 1.05× learned)", f"Sources of learned's false region taboos at day 10: {diag}", "",
       "| variant | harm (× learned) | false region aversion | false food aversion | meets |", "|---|---|---|---|---|"]
for k, v in p3["variants"].items():
    md.append(f"| {k} | {v['harm'][0]:.4f} ({v['harm_ratio']}×) | {f(v['fa_reg'])} | {v['fa_food'][0]:.3f} | {v['meets']} |")
md += ["", f"Pick: **{pick3}** ({p3['why']}).", "", f"## Final combination (untuned): engine {ENGINE}, {p2[pick2]['ind']} temperament, {pick3}", "",
       "| setting | harm (× learned) | vs coded [CI] | deaths | hungry | individuality | false aversion food / region | guardrails vs coded |", "|---|---|---|---|---|---|---|---|"]
for st_, t in fin.items():
    c = t["combo"]; md.append(f"| {st_} | {c['harm'][0]:.4f} ({t['harm_ratio']}×) | {t['vs_coded']} | {c['deaths'][0]:.2f} | {c['hungry'][0]:.4f} | {c['indiv'][0]:.3f} | {c['fa_food'][0]:.3f} / {c['fa_reg'][0]:.3f} | {t['guard_vs_coded']} |")
md += ["", "_Analysis (VS learned-AI track):_", ""]
open(os.path.join(os.path.dirname(HERE), "X25_DIGEST.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md)); print("elapsed", res["elapsed_s"])
