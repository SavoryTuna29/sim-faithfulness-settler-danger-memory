"""X24b (POST HOC, labelled): does the learned module beat a hand-written rule given the SAME social inputs?
Also validates the JSON weight format: the learned arm is re-run from x24_weights.json through a plain forward pass
(the same arithmetic as the C# sketch) and must reproduce x24's learned results exactly.
python x24b_posthoc.py -> x24b.json, appended to ../X24_DIGEST.md. Simulation; assumed rates."""
import os, json, ctypes, itertools
import numpy as np
import x24_sim as S
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
OVR = os.environ.get("X24B_OVERRIDE") == "1"; S.HUNGER_OVERRIDE = OVR; TAG = "x24b2" if OVR else "x24b"
W = json.load(open(os.path.join(HERE, "x24_weights.json")))


def from_json(w):
    mu, sd, W1, b1, W2, b2 = (np.array(w[k]) for k in ("mu", "sd", "W1", "b1", "W2", "b2"))
    def f(X):   # X already log1p-transformed (S.tr), exactly as in the C# sketch
        return 1 / (1 + np.exp(-(np.tanh(((np.asarray(X) - mu) / sd) @ W1 + b1) @ W2 + b2)))
    return f


LM = {"food": from_json(W["learned_food"]), "reg": from_json(W["learned_reg"])}


def run(arm, seeds, harsh=False):
    out = []
    for s in seeds:
        st = S.run_world(s, arm, LM if arm == "learned" else None, harsh=harsh); sh = st["sh"]
        out.append(dict(primary=st["harm"] / sh, hungry=st["hungry_h"] / sh, work=st["work"] / sh, deaths=st["deaths"],
                        fa_food=float(np.mean(st["fa_food"])), fa_reg=float(np.mean(st["fa_reg"]))))
    return out


def m(rows, k): return float(np.mean([r[k] for r in rows]))


# 1. tune the hand rule on TRAINING worlds only (seeds 0-99, base): the designer gets to tune, as a real expert system would
TRAIN = range(100); base_tr = run("coded", TRAIN); grid = []
for told, seen in itertools.product([0.75, 1.0, 1.5, 2.0, 3.0, 1e9], [0.5, 1.0, 1.5, 2.0, 1e9]):
    S.TH.update(told=told, seen=seen); r = run("coded_social", TRAIN)
    ok = m(r, "work") >= 0.9 * m(base_tr, "work") and m(r, "deaths") <= m(base_tr, "deaths") and (not OVR or m(r, "hungry") <= m(base_tr, "hungry") + 0.005)
    grid.append(dict(told=told, seen=seen, primary=round(m(r, "primary"), 5), work=round(m(r, "work"), 5), ok=ok))
best = min((g for g in grid if g["ok"]), key=lambda g: g["primary"]); S.TH.update(told=best["told"], seen=best["seen"])

# 2. test on the registered test worlds, paired with the learned arm (re-run from the JSON weights)
rng = np.random.default_rng(0); TEST = range(10000, 10300); res = dict(label="POST HOC", tuned=best, grid=grid, test={})
x24 = json.load(open(os.path.join(HERE, "x24.json")))
for setting in ("base", "harsh"):
    L = run("learned", TEST, setting == "harsh"); C = run("coded_social", TEST, setting == "harsh")
    d = {}
    for k in ("primary", "deaths", "hungry", "work", "fa_food", "fa_reg"):
        a = np.array([r[k] for r in L]); b = np.array([r[k] for r in C]); idx = rng.integers(0, len(a), (2000, len(a)))
        d[k] = [round(float((a - b).mean()), 5), [round(float(v), 5) for v in np.percentile((a[idx] - b[idx]).mean(1), [2.5, 97.5])]]
    res["test"][setting] = dict(learned=dict(primary=round(m(L, "primary"), 5), fa_food=round(m(L, "fa_food"), 3), fa_reg=round(m(L, "fa_reg"), 3), deaths=m(L, "deaths")),
                                coded_social=dict(primary=round(m(C, "primary"), 5), fa_food=round(m(C, "fa_food"), 3), fa_reg=round(m(C, "fa_reg"), 3), deaths=m(C, "deaths"), work=round(m(C, "work"), 5), hungry=round(m(C, "hungry"), 5)),
                                learned_minus_coded_social=d,
                                json_reproduces_x24=abs(m(L, "primary") - x24["arms"][setting]["learned"]["primary"][0]) < 1e-5)
json.dump(res, open(os.path.join(HERE, TAG + ".json"), "w"), indent=1)
md = ["", "## X24b (POST HOC, labelled): learned vs a tuned hand rule with the same social inputs" + (" + a starving-overrides-taboo rule, tuned with the hunger guardrail too" if OVR else ""),
      f"Hand rule: coded + taboo a food or region when reliability-weighted told blame ≥ T_told or seen blame ≥ T_seen. Tuned on training worlds 0–99 (best: T_told={best['told']}, T_seen={best['seen']}), tested on the registered 300 test worlds.", "",
      "| setting | learned primary | coded+social primary | diff [95% CI] | deaths diff | false aversion food (L / C+S) | region (L / C+S) | JSON reproduces x24 |", "|---|---|---|---|---|---|---|---|"]
for s_, t in res["test"].items():
    D = t["learned_minus_coded_social"]
    md.append(f"| {s_} | {t['learned']['primary']} | {t['coded_social']['primary']} | {D['primary'][0]} {D['primary'][1]} | {D['deaths'][0]} {D['deaths'][1]} | {t['learned']['fa_food']} / {t['coded_social']['fa_food']} | {t['learned']['fa_reg']} / {t['coded_social']['fa_reg']} | {t['json_reproduces_x24']} |")
open(os.path.join(os.path.dirname(HERE), "X24_DIGEST.md"), "a", encoding="utf-8").write("\n".join(md) + "\n")
print(json.dumps({k: res[k] for k in ("tuned", "test")}, indent=1))
