"""Flatten every result file in ../sim/*.json into labels "<file>/<key>/<key>..." -> paper_numbers.json, plus a few derived percentages.
Numeric lists (e.g. [mean, [lo, hi]]) are kept as lists, so {{label[0]}} and {{label[1]}} work in paper_src.md."""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "..", "sim"); N = {}
def walk(pre, v):
    if isinstance(v, dict):
        for k, x in v.items():
            if not str(k).startswith("_"): walk(f"{pre}/{k}", x)
    elif isinstance(v, (int, float, str, bool)) or (isinstance(v, list) and len(v) <= 4 and all(isinstance(x, (int, float, list)) for x in v)):
        N[pre] = v
for f in sorted(glob.glob(os.path.join(S, "*.json"))):
    name = os.path.basename(f)[:-5]
    if "weights" in name or "testvectors" in name or name.endswith("_fit"): continue
    walk(name, json.load(open(f, encoding="utf-8")))
pct = lambda a, b: round(100.0 * (N[a] - N[b]) / N[b], 1)
D = {"pct/x34_cand_vs_real_12": ("x33_x34/12 days/candidate/out", "x33_x34/12 days/real/out"),
     "pct/x34_cand_vs_real_60": ("x33_x34/60 days/candidate/out", "x33_x34/60 days/real/out"),
     "pct/x35_mod_cand_vs_real_12": ("x35/moderate, 12 days/candidate/out", "x35/moderate, 12 days/real/out"),
     "pct/x35_mod_cand_vs_real_60": ("x35/moderate, 60 days/candidate/out", "x35/moderate, 60 days/real/out"),
     "pct/x35_strong_cand_vs_real_12": ("x35/strong, 12 days/candidate/out", "x35/strong, 12 days/real/out"),
     "pct/x35_strong_cand_vs_real_60": ("x35/strong, 60 days/candidate/out", "x35/strong, 60 days/real/out"),
     "pct/x36_mod_real_dj_out_60": ("x36/moderate, 60 days/real+dayjobs/out", "x36/moderate, 60 days/real/out"),
     "pct/x36_mod_real_dj_harms_60": ("x36/moderate, 60 days/real+dayjobs/harms", "x36/moderate, 60 days/real/harms"),
     "pct/x37_counter_vs_shipped_60": ("x37_x39/moderate, 60 days/counter+dj/out", "x37_x39/moderate, 60 days/shipped/out"),
     "pct/x37_counter_vs_shipped_harms_60": ("x37_x39/moderate, 60 days/counter+dj/harms", "x37_x39/moderate, 60 days/shipped/harms"),
     "pct/x39_memo_out_60": ("x37_x39/moderate, 60 days/shipped+memo3/out", "x37_x39/moderate, 60 days/shipped/out"),
     "pct/x30_rules_style015_vs_ownseen_12": ("x30/12 days/+rules+style0.15/out", "x30/12 days/own+seen/out")}
for k, (a, b) in D.items(): N[k] = pct(a, b)
json.dump(N, open(os.path.join(H, "paper_numbers.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(len(N), "labels")
