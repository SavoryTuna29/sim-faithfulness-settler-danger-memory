# X27 digest: learned parts inside the structured counter (scripted; x27_run.py). Simulation; assumed rates.
Fitted from 66869 training trips (outcomes only). Test: 300 paired worlds. B* = bayes + health-aware + CTS + two-source, designer priors and multipliers.

## base
Coded: harm 0.00973, deaths 0.063, yield 0.0746.

| arm | harm/sh | vs B* [CI] | deaths | yield ratio vs B* | individuality | false aversion | beats B* | matches B* (±10%) | vs coded: harm / deaths / yield |
|---|---|---|---|---|---|---|---|---|---|
| B* | 0.00823 | [0.0, [0.0, 0.0]] | 0.08 [0.0, [0.0, 0.0]] | [1.0, [1.0, 1.0]] | 0.148 | 0.282 | False | True | -0.0015 [-0.00177, -0.00124] / 0.01667 / 1.063 |
| L-prior | 0.00995 | [0.00172, [0.00144, 0.00197]] | 0.143 [0.06333, [0.01333, 0.11667]] | [1.002, [0.993, 1.011]] | 0.28 | 0.04 | False | False | 0.00022 [-6e-05, 0.00051] / 0.08 / 1.065 |
| L-mult | 0.00835 | [0.00012, [-0.00011, 0.00036]] | 0.103 [0.02333, [-0.02333, 0.07]] | [1.009, [0.999, 1.019]] | 0.154 | 0.276 | False | True | -0.00138 [-0.00164, -0.00112] / 0.04 / 1.072 |
| L-attr | 0.00823 | [1e-05, [-0.00023, 0.00025]] | 0.1 [0.02, [-0.02333, 0.06667]] | [1.035, [1.027, 1.043]] | 0.159 | 0.229 | False | True | -0.0015 [-0.00176, -0.00126] / 0.03667 / 1.1 |
| L-all | 0.01039 | [0.00216, [0.00189, 0.00242]] | 0.14 [0.06, [0.01667, 0.11]] | [1.003, [0.993, 1.013]] | 0.293 | 0.037 | False | False | 0.00066 [0.00039, 0.00093] / 0.07667 / 1.066 |
| B*-own | 0.008 | [-0.00023, [-0.00046, 1e-05]] | 0.097 [0.01667, [-0.03, 0.06333]] | [1.031, [1.022, 1.039]] | 0.192 | 0.146 | False | True | -0.00173 [-0.002, -0.00147] / 0.03333 / 1.095 |
| L-all-own | 0.01025 | [0.00203, [0.00179, 0.00226]] | 0.157 [0.07667, [0.02667, 0.13]] | [1.019, [1.011, 1.028]] | 0.306 | 0.014 | False | False | 0.00052 [0.00025, 0.0008] / 0.09333 / 1.083 |

Observation (own-only minus full, harm; > 0 means observing helps): {'B* (own - full)': [-0.00023, [-0.00046, 2e-05]], 'L-all (own - full)': [-0.00013, [-0.00039, 0.00012]]}
Witness stats under B*: {'seen_share': 0.542, 'told_share': 0.992, 'own_h': 2.36, 'seen_h': 2.575, 'told_h': 16.31}

## visible
Coded: harm 0.00955, deaths 0.07, yield 0.0752.

| arm | harm/sh | vs B* [CI] | deaths | yield ratio vs B* | individuality | false aversion | beats B* | matches B* (±10%) | vs coded: harm / deaths / yield |
|---|---|---|---|---|---|---|---|---|---|
| B* | 0.00789 | [0.0, [0.0, 0.0]] | 0.067 [0.0, [0.0, 0.0]] | [1.0, [1.0, 1.0]] | 0.141 | 0.286 | False | True | -0.00166 [-0.00193, -0.00141] / -0.00333 / 1.05 |
| B*-own | 0.00782 | [-7e-05, [-0.00028, 0.00016]] | 0.067 [0.0, [-0.04008, 0.04]] | [1.041, [1.032, 1.049]] | 0.195 | 0.147 | False | True | -0.00173 [-0.00199, -0.00148] / -0.00333 / 1.092 |
| L-all | 0.00998 | [0.0021, [0.00184, 0.00235]] | 0.127 [0.06, [0.01333, 0.10667]] | [1.014, [1.005, 1.023]] | 0.282 | 0.053 | False | False | 0.00043 [0.00014, 0.00072] / 0.05667 / 1.064 |
| L-all-own | 0.01012 | [0.00224, [0.00197, 0.00251]] | 0.183 [0.11667, [0.06333, 0.16675]] | [1.029, [1.019, 1.039]] | 0.307 | 0.013 | False | False | 0.00057 [0.00028, 0.00086] / 0.11333 / 1.08 |

Observation (own-only minus full, harm; > 0 means observing helps): {'B* (own - full)': [-7e-05, [-0.0003, 0.00015]], 'L-all (own - full)': [0.00014, [-0.00011, 0.0004]]}
Witness stats under B*: {'seen_share': 0.533, 'told_share': 0.994, 'own_h': 2.266, 'seen_h': 10.34, 'told_h': 15.707}

## Fitted components
```
{
"beta": {
"wolf": [
1.022,
-0.02,
0.0,
0.0,
-1.005
],
"bear": [
1.138,
0.094,
0.0,
0.0,
-1.023
],
"hyena": [
1.169,
0.016,
0.0,
0.0,
-1.183
],
"drifter": [
1.287,
1.368,
0.0,
0.0,
-0.623
],
"storm": "designer (storm only in storms)",
"cold": [
0.271,
0.138,
0.0,
0.0,
0.256
],
"heat": [
-0.086,
-0.228,
0.0,
0.0,
-0.88
],
"fall": [
0.873,
-0.048,
0.0,
0.0,
0.082
],
"drown": [
0.726,
-0.236,
0.0,
0.0,
-0.13
]
},
"mult_learned_vs_designer": {
"wolf": {
"learned": [
2.78,
0.98,
1.0,
1.0,
0.366
],
"designer": [
3.0,
1.0,
0.5,
1.0,
0.35
]
},
"bear": {
"learned": [
3.119,
1.099,
1.0,
1.0,
0.359
],
"designer": [
3.0,
1.0,
0.5,
1.0,
0.35
]
},
"hyena": {
"learned": [
3.219,
1.017,
1.0,
1.0,
0.306
],
"designer": [
3.0,
1.0,
0.5,
1.0,
0.35
]
},
"drifter": {
"learned": [
3.62,
3.929,
1.0,
1.0,
0.536
],
"designer": [
4.0,
5.0,
0.5,
1.0,
0.6
]
},
"storm": {
"learned": [
0.0,
1.0,
0.0,
0.0,
0.0
],
"designer": [
0.0,
1.0,
0.0,
0.0,
0.0
]
},
"cold": {
"learned": [
1.311,
1.148,
1.0,
1.0,
1.291
],
"designer": [
1.5,
1.0,
1.0,
0.15,
1.0
]
},
"heat": {
"learned": [
0.918,
0.796,
1.0,
1.0,
0.415
],
"designer": [
1.0,
1.0,
1.0,
0.15,
1.0
]
},
"fall": {
"learned": [
2.394,
0.953,
1.0,
1.0,
1.085
],
"designer": [
2.5,
1.0,
1.0,
1.0,
1.0
]
},
"drown": {
"learned": [
2.067,
0.79,
1.0,
1.0,
0.878
],
"designer": [
2.0,
1.0,
1.0,
1.0,
1.0
]
}
},
"attr_designer_base": {
"wolf": {
"ws": 2,
"wt": 0
},
"bear": {
"ws": 2,
"wt": 0
},
"hyena": {
"ws": 2,
"wt": 0
},
"drifter": {
"ws": 2,
"wt": 0
},
"cold": {
"ws": 2,
"wt": 0
},
"heat": {
"ws": 2,
"wt": 0
},
"fall": {
"ws": 2,
"wt": 0
},
"drown": {
"ws": 2,
"wt": 0
}
},
"attr_learned_base": {
"wolf": {
"ws": 2,
"wt": 0
},
"bear": {
"ws": 2,
"wt": 0
},
"hyena": {
"ws": 2,
"wt": 0
},
"drifter": {
"ws": 2,
"wt": 0
},
"cold": {
"ws": 2,
"wt": 0
},
"heat": {
"ws": 2,
"wt": 0
},
"fall": {
"ws": 1,
"wt": 0
},
"drown": {
"ws": 1.5,
"wt": 0
}
}
}
```

_Analysis (VS learned-AI track). Simulation; assumed rates._

**Registered results (base setting):** no learned component *beats* B*.
- **L-attr matches B*:** harm +0.00001 [−0.0002, +0.0002], with yield +3.5% and false aversion 0.23 vs 0.28.
- **L-mult matches B*:** harm +0.0001 [−0.0001, +0.0004].
- **L-prior and L-all are worse,** by about 21% and 26% more harm.

**Predictions:**
1. **Failed.** L-mult recovered night, storm and group effects (for example, wolf night ×2.8 vs 3; group ×0.37 vs 0.35; drifter storm ×3.9 vs 5). But it could **not identify armed or gear at all**: it learned ×1.0 against the true ×0.5 and ×0.15. Under the training policies (none: never; coded: always armed at the cave, gear on mountain and savanna), those responses never vary within a region, so the outcomes carry no information about them. It also learned spurious "group" effects for heat (×0.42) and cold (×1.29). It still matched B* on harm.
2. **Failed.** L-prior recovered the prior *means* well (for example, the cave drifter rate 0.094 vs 0.12; mountain cold 0.068 vs 0.10). But its per-cause strengths are statistically right and decision-wrong. B*'s weak tuned prior (s0 = 4, with κ = 1) is deliberately over-cautious: false aversion 0.28, against 0.04 for L-prior. That caution buys lower harm. The empirical-Bayes prior is better calibrated and individuality nearly doubles (0.28 vs 0.15), but harm rises.
3. **Held:** L-attr matches B*. The fit says **w_s = 2, w_t = 0 for every cause**: what a settler *saw* deserves double weight, while gossip has no predictive value. Gossip reports harms without exposure, so it inflates estimates, and the fit drops it.
4. **Failed:** L-all is worse.
5. **Failed:** observing others doesn't help the structured estimator either. Own-only minus full: −0.0002 [−0.0005, +0.00001]. Own-only is, if anything, slightly better, with 3% more yield and more individuality (0.19 vs 0.15).
6. **Failed, which is informative:** 54% of harms are seen by another settler, gossip reaches 99%, and each settler saw 2.6 harms and was told of 16, against 2.4 of its own. **The observation null is not an artefact of the witness rate.** Visible injuries (10 seen per settler) change nothing.

**Why: X27b (POST HOC, labelled), a headroom check.** I fed B*'s decision rule the *true* rates (an oracle). The result is *more* harm: +31% [+28%, +34%], deaths 0.26 vs 0.08, and +5% yield.
- So better information doesn't lower harm under this decision rule. The rule spends it on going out more, because the price of harm (λ = 2.5, plus the death cost only at one hit from death) is lower than what harm really costs, including deaths and lost future work.
- B* wins on harm partly *because* its estimates are biased upward.
- **The binding constraint is the harm price in the decision rule, not the estimator.** Until that price is right, better information (observation, learned parts) can't show up as less harm. X26b's health-aware fix was the first step in this direction.

**What this means for the "learned brain" direction:**
- Learning inside the structure works where the data identifies the parameter: attribution weights, night, storm and group multipliers, prior means.
- It fails where behaviour never varied (armed, gear). **A learned module needs exploration, or designer structure, for responses the settlers don't vary.**
- And the decision objective has to be right before estimator quality can matter.

**For the colony mod, proxy only:**
- B*, i.e. bayes + health-aware + CTS + two-source, remains the candidate.
- Two cheap improvements are supported by the fits:
  - weight what a settler saw above its own (w_s ≈ 2), and drop or heavily discount gossip in the risk estimate (gossip can still drive *talk*);
  - consider own-plus-seen only, for more individuality at no cost.
- **The next study, if wanted:** set the harm price from the real cost of harm (deaths × remaining output). Use total village output per world as the objective, not harm per settler-hour. Then re-test whether information has value.

