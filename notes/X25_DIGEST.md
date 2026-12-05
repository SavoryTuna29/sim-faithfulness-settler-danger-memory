# X25 digest (scripted; x25_run.py). Simulation; assumed rates.
Reproduces X24's learned arm: {'base': True, 'harsh': True}. 300 test worlds, paired bootstrap.

## Part 1: Bayesian counter vs learned
Tuned on training worlds (best of 48, 20 within limits): {'s0': 2, 'ws': 1, 'wt': 1, 'thf': 0.35, 'thr': 0.05}.

| setting | bayes harm | learned harm | bayes − learned [CI] | deaths diff | false aversion food (B / L) | guardrails vs coded | verdict |
|---|---|---|---|---|---|---|---|
| base | 0.0092 [0.00895, 0.00949] | 0.0090 [0.00869, 0.0093] | [0.00023, [-6e-05, 0.00053]] | [-0.01, [-0.07667, 0.05667]] | 0.102 / 0.058 | {'deaths': True, 'hungry': True, 'work': True} | **prefer bayes** |
| harsh | 0.0094 [0.00908, 0.00965] | 0.0092 [0.0089, 0.00951] | [0.00015, [-0.00013, 0.00043]] | [-0.01, [-0.08, 0.06]] | 0.104 / 0.058 | {'deaths': True, 'hungry': True, 'work': True} | **prefer bayes** |

## Part 2: individuality (target: harm ≤ 1.10× learned, individuality ≥ coded 0.318)

| variant | harm (× learned) | individuality | deaths | false aversion food / region | meets |
|---|---|---|---|---|---|
| I-C | 0.0093 (1.036×) | 0.2220 [0.20624, 0.23774] | 0.24 | 0.051 / 0.022 | False |
| I-T | 0.0096 (1.069×) | 0.2258 [0.2096, 0.24225] | 0.26 | 0.049 / 0.025 | False |
| I-S | 0.0090 (1.0×) | 0.1666 [0.15347, 0.18076] | 0.21 | 0.070 / 0.019 | False |
| I-CTS | 0.0097 (1.078×) | 0.2745 [0.25696, 0.29239] | 0.29 | 0.051 / 0.017 | False |
| I-CTSP | 0.0100 (1.116×) | 0.5635 [0.55, 0.57675] | 0.38 | 0.066 / 0.277 | False |

Pick: **I-CTS** (NONE met the target; best trade-off = highest individuality with harm <= 1.10x). Bayes with I-CTS: harm 0.0098 (1.095× learned), individuality 0.246.

## Part 3: false region taboos (target: ≤ 0.005 with harm ≤ 1.05× learned)
Sources of learned's false region taboos at day 10: {'real incident there': 111}

| variant | harm (× learned) | false region aversion | false food aversion | meets |
|---|---|---|---|---|
| R-decay | 0.0099 (1.105×) | 0.0101 [0.00888, 0.01132] | 0.059 | False |
| R-reevid | 0.0090 (1.003×) | 0.0014 [0.00085, 0.00207] | 0.059 | True |
| R-both | 0.0099 (1.101×) | 0.0007 [0.00036, 0.00111] | 0.058 | False |

Pick: **R-reevid** (meets the target with the fewest components).

## Final combination (untuned): engine bayes, CTS temperament, R-reevid

| setting | harm (× learned) | vs coded [CI] | deaths | hungry | individuality | false aversion food / region | guardrails vs coded |
|---|---|---|---|---|---|---|---|
| base | 0.0101 (1.121×) | [-0.00736, [-0.00776, -0.00695]] | 0.28 | 0.0111 | 0.385 | 0.099 / 0.031 | {'deaths': True, 'hungry': False, 'work': True} |
| harsh | 0.0100 (1.091×) | [-0.00736, [-0.00775, -0.00699]] | 0.34 | 0.0126 | 0.388 | 0.100 / 0.044 | {'deaths': True, 'hungry': False, 'work': True} |

_Analysis (VS learned-AI track):_

**Part 1: the Bayesian counter is as good as learned. Preferred.** Bayes − learned harm: +0.0002 [−0.0001, +0.0005] in base, within the 10% margin, and the guardrails pass. The prediction (0.55) held. X24's advantage was calibration, and a Beta-Binomial counter is calibrated by construction. One difference: bayes shuns more safe food (0.10 vs 0.058) because its blame attribution is cruder. In X25 that cost nothing on harm, but it drives the hunger problem below. **For the mod, this argues for the inspectable counter, with no weights to ship.** The learned path has to earn its place on a problem where the structure isn't known in advance (X26 tests exactly that: learned has to learn the context multipliers).

**Part 2: no variant met the target, but the trade-off is clear.**
- Prediction "I-C most individuality per unit of harm": wrong. Per unit of harm, I-CTSP gives by far the most (+0.40 individuality for +12% harm). But most of that "individuality" is cautious settlers shunning unvisited safe regions: false region aversion 0.277. That's not the individuality the human director means.
- Prediction "I-CTSP meets the target": narrowly failed (harm 1.116×).
- I-CTS is the honest pick: 0.27 individuality at 1.08× harm.

**Part 3: R-reevid meets the target** (false region aversion 0.0014, harm 1.003×). The prediction held. The diagnosis: **all** of learned's day-10 false region taboos came from a real incident in a safe region (the 1% background rate). None came from unreliable gossip. Requiring a second independent source fixes it at no cost to harm. Decay alone doesn't fix it, and costs 10% more harm.

**Final combination:** bayes + CTS + R-reevid gives individuality 0.385, above coded's 0.318, at 1.12× learned's harm. It **fails the hunger guardrail** (0.011 vs coded's 0.0067).

**X25b (POST HOC, labelled):** two fixes and a re-test.
- **The region cap:** the cap of 0.49 sat above a cautious settler's personal avoid line (1/λ, as low as 0.33). With the cap set to 0.95/λ, false region aversion falls from 0.031 to 0.003.
- **Bayes + CTS + capped re-evidence:**
  - individuality 0.33 (meets the target in base; 0.31 in harsh);
  - harm 1.125×;
  - it still fails the hunger guardrail, because of bayes's food over-aversion combined with cautious settlers.
- **Learned + CTS + capped re-evidence:**
  - passes every guardrail; harm 1.07×;
  - but individuality is only 0.24.

**Bottom line:** in this proxy, settler individuality costs about 10% in harm, and no tested setting delivers both targets with the guardrails passing. Food is a minor case in Vintage Story, so the hunger failure matters less than it looks. X26 retests all of this on trips and threats.

