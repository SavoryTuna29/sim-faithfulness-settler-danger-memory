"""X25b (POST HOC, labelled): the final combination with the re-evidence cap set below each settler's personal avoid line."""
import json, os, numpy as np
import x25_run_lib as L
r25 = json.load(open(os.path.join(L.HERE, "x25.json"))); BP = {k: r25["part1"]["tuned"][k] for k in ("s0", "ws", "wt", "thf", "thr")}
out = {}
for st_ in ("base", "harsh"):
    h = st_ == "harsh"; C = L.run("coded", L.TEST, harsh=h)[0]; LR = L.run("learned", L.TEST, harsh=h)[0]
    for name, eng, cfg in (("bayes+CTS+reevid_personal", "bayes", dict(bayes=BP, indiv="CTS", reevid=True, reevid_personal=True)),
                           ("learned+CTS+reevid_personal", "learned", dict(indiv="CTS", reevid=True, reevid_personal=True))):
        r = L.run(eng, L.TEST, cfg, harsh=h)[0]
        out[f"{st_} {name}"] = dict(summ=L.summ(r), harm_ratio=round(L.mean(r, "harm") / L.mean(LR, "harm"), 3), hungry_diff_vs_coded=L.dci(r, C, "hungry"),
                                    guard=L.guard(r, C), coded_indiv=round(L.mean(C, "indiv"), 3))
json.dump(out, open(os.path.join(L.HERE, "x25b.json"), "w"), indent=1)
for k, v in out.items():
    s = v["summ"]; print(k, "| harm", s["harm"][0], f"({v['harm_ratio']}x)", "| indiv", s["indiv"][0], "| fa food/reg", round(s["fa_food"][0], 3), round(s["fa_reg"][0], 3), "| hungry", s["hungry"][0], v["hungry_diff_vs_coded"], "| deaths", round(s["deaths"][0], 2), "|", v["guard"])
