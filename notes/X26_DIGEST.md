# X26 digest: trips and threats (scripted; x26_run.py). Simulation; assumed rates.
300 paired test worlds (seeds 20000–20299). Training: {'n': 952174, 'learned': {'val_bce': 0.0603, 'epochs': 32, 'val_mae': 0.00273}, 'noobs': {'val_bce': 0.06038, 'epochs': 14, 'val_mae': 0.00285}, 'label_mean': 0.0174}.
Bayes tuned on training worlds: {'s0': 4, 'ws': 1, 'wt': 1, 'kap': 1}.

| arm | harm/sh [CI] | deaths | yield/sh | armed | gear | group | evening trips | home | false aversion | individuality (avoid / profile / mean) |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 0.01989 [0.01947, 0.02034] | 3.29 | 0.0881 | 0.00 | 0.00 | 0.00 | 0.50 | 0.00 | 0.000 | 0.000 / 0.002 / 0.001 |
| coded | 0.00968 [0.00948, 0.00986] | 0.06 | 0.0748 | 0.07 | 0.27 | 0.06 | 0.48 | 0.12 | 0.096 | 0.008 / 0.055 / 0.032 |
| learned | 0.01131 [0.01102, 0.01159] | 0.71 | 0.0837 | 0.49 | 0.40 | 0.09 | 0.50 | 0.00 | 0.002 | 0.335 / 0.060 / 0.198 |
| noobs | 0.01136 [0.01108, 0.01164] | 0.73 | 0.0839 | 0.49 | 0.39 | 0.08 | 0.50 | 0.00 | 0.000 | 0.160 / 0.060 / 0.110 |
| bayes | 0.00772 [0.0075, 0.00795] | 0.21 | 0.0815 | 0.58 | 0.41 | 0.21 | 0.49 | 0.02 | 0.232 | 0.107 / 0.076 / 0.091 |
| learned+CTS+reevid | 0.01127 [0.011, 0.01155] | 0.75 | 0.0837 | 0.49 | 0.40 | 0.09 | 0.50 | 0.00 | 0.003 | 0.662 / 0.061 / 0.361 |
| bayes+CTS+reevid | 0.00817 [0.00795, 0.00839] | 0.29 | 0.0810 | 0.58 | 0.41 | 0.19 | 0.49 | 0.03 | 0.282 | 0.219 / 0.079 / 0.149 |

| contrast | harm diff [95% CI] |
|---|---|
| learned-coded | [0.00163, [0.00133, 0.00193]] |
| bayes-coded | [-0.00196, [-0.00222, -0.00169]] |
| bayes-learned | [-0.00359, [-0.0039, -0.00328]] |
| learned-noobs | [-5e-05, [-0.00034, 0.00023]] |
| coded-none | [-0.01021, [-0.01066, -0.00979]] |

Guardrails vs coded: learned: deaths FAIL, yield pass [1.118, [1.108, 1.129]]; noobs: deaths FAIL, yield pass [1.121, [1.111, 1.132]]; bayes: deaths FAIL, yield pass [1.089, [1.077, 1.102]]; learned+CTS+reevid: deaths FAIL, yield pass [1.119, [1.109, 1.129]]; bayes+CTS+reevid: deaths FAIL, yield pass [1.082, [1.07, 1.095]]

**Verdicts:** {"learned_beats_coded": false, "bayes_beats_coded": false, "bayes_vs_learned": "prefer bayes", "observation_adds": false, "coded_vs_none_reduction": 0.513, "indiv_target": {"learned+CTS+reevid": {"harm_ratio": 0.997, "indiv": 0.361, "coded_indiv": 0.032, "meets": true}, "bayes+CTS+reevid": {"harm_ratio": 1.058, "indiv": 0.149, "coded_indiv": 0.032, "meets": true}}}

Harm per settler-hour by cause:

| arm | wolf | bear | hyena | drifter | storm | cold | heat | fall | drown |
|---|---|---|---|---|---|---|---|---|---|
| none | 0.00246 | 0.00277 | 0.00163 | 0.00501 | 0.00120 | 0.00180 | 0.00145 | 0.00277 | 0.00080 |
| coded | 0.00158 | 0.00141 | 0.00104 | 0.00235 | 0.00000 | 0.00015 | 0.00017 | 0.00215 | 0.00083 |
| learned | 0.00180 | 0.00120 | 0.00080 | 0.00250 | 0.00113 | 0.00036 | 0.00054 | 0.00196 | 0.00102 |
| noobs | 0.00173 | 0.00117 | 0.00090 | 0.00250 | 0.00114 | 0.00036 | 0.00058 | 0.00191 | 0.00106 |
| bayes | 0.00127 | 0.00056 | 0.00038 | 0.00189 | 0.00104 | 0.00007 | 0.00022 | 0.00152 | 0.00075 |
| learned+CTS+reevid | 0.00178 | 0.00126 | 0.00086 | 0.00251 | 0.00109 | 0.00036 | 0.00058 | 0.00187 | 0.00096 |
| bayes+CTS+reevid | 0.00133 | 0.00063 | 0.00048 | 0.00207 | 0.00091 | 0.00011 | 0.00027 | 0.00161 | 0.00075 |

Deaths per world by cause (the harm that took the last health):

| arm | wolf | bear | hyena | drifter | storm | cold | heat | fall | drown |
|---|---|---|---|---|---|---|---|---|---|
| none | 0.43 | 0.59 | 0.33 | 0.89 | 0.15 | 0.30 | 0.17 | 0.33 | 0.11 |
| coded | 0.01 | 0.01 | 0.01 | 0.01 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 |
| learned | 0.12 | 0.11 | 0.07 | 0.17 | 0.03 | 0.02 | 0.03 | 0.11 | 0.06 |
| noobs | 0.13 | 0.10 | 0.07 | 0.16 | 0.05 | 0.03 | 0.05 | 0.09 | 0.05 |
| bayes | 0.06 | 0.03 | 0.02 | 0.03 | 0.02 | 0.01 | 0.00 | 0.02 | 0.03 |
| learned+CTS+reevid | 0.18 | 0.09 | 0.08 | 0.15 | 0.04 | 0.03 | 0.02 | 0.09 | 0.07 |
| bayes+CTS+reevid | 0.08 | 0.02 | 0.03 | 0.07 | 0.02 | 0.00 | 0.01 | 0.02 | 0.03 |

_Analysis: see the end of this file, after X26b._


## X26b (POST HOC, labelled): health-aware harm cost; does learned use its evidence?

| arm | harm/sh | vs coded [CI] | deaths | deaths vs coded [CI] | yield ratio vs coded | home share |
|---|---|---|---|---|---|---|
| coded | 0.00968 | | 0.06333 | | 1 | 0.12302 |
| learned | 0.01131 | [0.00163, [0.00133, 0.00193]] | 0.70667 | [0.64333, [0.54658, 0.74333]] | [1.118, [1.108, 1.129]] | 0.00158 |
| learned, evidence zeroed | 0.01157 | [0.00189, [0.00159, 0.0022]] | 0.71 | [0.64667, [0.54667, 0.75]] | [1.118, [1.108, 1.129]] | 0.0014 |
| bayes | 0.00772 | [-0.00196, [-0.00222, -0.0017]] | 0.21 | [0.14667, [0.09, 0.20667]] | [1.089, [1.076, 1.102]] | 0.02118 |
| learned + health-aware | 0.01099 | [0.00131, [0.00104, 0.00158]] | 0.36667 | [0.30333, [0.22667, 0.38]] | [1.107, [1.097, 1.118]] | 0.01008 |
| bayes + health-aware | 0.00744 | [-0.00224, [-0.00248, -0.002]] | 0.06 | [-0.00333, [-0.04333, 0.03667]] | [1.08, [1.067, 1.094]] | 0.03152 |
| bayes+CTS+reevid + health-aware | 0.00806 | [-0.00162, [-0.00186, -0.00138]] | 0.08333 | [0.02, [-0.02333, 0.06667]] | [1.064, [1.052, 1.077]] | 0.03999 |
| learned+CTS+reevid + health-aware | 0.01112 | [0.00144, [0.00116, 0.00173]] | 0.43 | [0.36667, [0.28667, 0.45]] | [1.106, [1.096, 1.117]] | 0.01012 |

learned − learned with evidence zeroed, harm: [-0.00026, [-0.00052, 3e-05]]


## Analysis (VS learned-AI track). Simulation; assumed rates.
**Registered results:**
- **The coded expert rules matter:** they cut harm 51% against no rules (prediction 4 held).
- **Neither engine passes as registered.** Bayes cuts harm 20% below coded, with 9% more yield, but fails the deaths guardrail (0.21 vs 0.06 per world). Learned is *worse* than coded on harm (+17%) and also fails on deaths.
- **Prediction 1** holds on harm and yield for bayes, but the guardrail fails.
- **Prediction 2:** bayes is well within the margin; in fact it beats learned by 32%.
- **Prediction 3 failed:** observation adds nothing (learned ≈ noobs).
- **Prediction 5 failed:** deaths rose for every cause against coded.
- **Individuality:** the target is trivially met, because the coded rules make every settler behave alike (0.03). learned+CTS+reevid reaches 0.36 at the same harm as learned. bayes+CTS+reevid reaches 0.15 at 1.06× bayes's harm.

**Why the coded rules win on deaths (X26b, post hoc, labelled):** the coded dusk rule is *health-aware*. A hurt settler stays home. The engines charged the same cost for a harm whether the settler was healthy or one hit from death. Adding that one piece of decision logic (cost + 20 trips when one more harm would kill):
- **bayes + health-aware** cuts harm 23% below coded, **matches coded on deaths** (0.06 vs 0.063, CI spans 0) and earns 8% more yield. That's every guardrail passing.
- **bayes + CTS + reevid + health-aware** cuts harm 17%, with deaths 0.083 (CI spans 0) and yield +6%, *with* individual settlers (0.15 vs coded's 0.03). **This is the candidate.**

**The learned MLP did not learn to use evidence here.** With every evidence input zeroed, its harm is the same (difference −0.0003 [−0.0005, +0.00003]). In practice it's a model of the biome and context prior, which is why observation "adds nothing".
- In X24 the generic MLP worked, because blame-feature evidence maps fairly directly onto harm. Here the signal (a per-region predator scale) has to be pulled out of raw trip counts through context interactions, and a 32-unit MLP trained on soft labels averaging 1.7% didn't find it.
- Bayes was handed the multiplier structure as designer knowledge, and uses the evidence well.

**Lesson for the "learned brain" direction:** learned components should sit *inside* a structured estimator (for example, learn the priors, multipliers or attribution weights of a Bayesian counter) rather than replace it end to end. That's testable next if wanted.

**Recommendation (proxy only):**
- Keep the coded rules as the floor.
- The trip-risk module to take forward is a per-settler Beta-Binomial counter per (region, cause), with the known context multipliers and a health-aware harm cost. Add temperament (caution, trust, self-reliance) and a two-source rule before a region becomes taboo.
- Rates need fitting to the colony mod's real logs first: the read-only question draft, not sent.
