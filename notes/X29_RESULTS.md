# X29 results (scripted; x29_run.py). Simulation; assumed rates.

Reproduction check: own+seen 12d x29==x28 (seeds 20000-20019): PASS; coded 12d x29==x28 (seeds 20000-20019): PASS; B* genomes == own+seen without CTS 12d (seeds 20000-20019): PASS; own+seen 60d x29==x28 (seeds 20000-20019): PASS; coded 60d x29==x28 (seeds 20000-20019): PASS; B* genomes == own+seen without CTS 60d (seeds 20000-20019): PASS

MAP-Elites: 20 training worlds (seeds [4, 20, 23, 49, 63, 127, 226, 238, 262, 378, 391, 414, 498, 511, 567, 589, 620, 645, 916, 921]); coded mean deaths 0.000, feasibility deaths <= 0.050; 2000 evaluations, 1545 feasible; search seed 29.
Bin edges (2.5th-97.5th pct of 200 random genomes, 8 equal bins): boldness [0.08196, 0.08462, 0.08727, 0.08992, 0.09257, 0.09522, 0.09788, 0.10053, 0.10318]; social reliance [0.5213, 0.567, 0.6126, 0.6582, 0.7038, 0.7495, 0.7951, 0.8407, 0.8863].
**Coverage 1.000 (64/64), QD-score 11198.7.** Median elite fitness 175.07; 32 elites in the pool.

Elite map (fitness; rows = boldness bin 0-7 low to high, columns = social-reliance bin 0-7):

| bold \ social | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| 0 | 175.1 | 175.9 | 177.6 | 173.4 | 173.6 | 174.0 | 175.4 | 175.1 |
| 1 | 175.8 | 177.4 | 176.8 | 177.4 | 175.8 | 176.2 | 176.3 | 174.8 |
| 2 | 175.4 | 177.2 | 176.2 | 177.0 | 175.7 | 177.2 | 173.8 | 174.7 |
| 3 | 174.4 | 177.8 | 177.5 | 177.3 | 175.3 | 175.0 | 173.1 | 174.9 |
| 4 | 174.9 | 178.5 | 175.1 | 175.5 | 174.4 | 174.1 | 174.5 | 175.1 |
| 5 | 175.6 | 177.3 | 176.6 | 177.9 | 174.5 | 173.4 | 172.2 | 172.6 |
| 6 | 174.7 | 175.3 | 174.2 | 173.3 | 173.3 | 172.1 | 172.7 | 171.2 |
| 7 | 175.4 | 173.6 | 173.6 | 173.4 | 173.3 | 173.7 | 171.4 | 171.9 |

Elite village (farthest-point order, settler 0 = best elite):

| settler | cell | caution | health | trust | seen | fitness | deaths | boldness | social |
|---|---|---|---|---|---|---|---|---|---|
| 0 | (4, 1) | 0.480 | 0.280 | 0.000 | 0.957 | 178.53 | 0.000 | 0.09517 | 0.5708 |
| 1 | (0, 7) | 0.944 | 0.194 | 0.938 | 0.938 | 175.15 | 0.050 | 0.08400 | 0.8951 |
| 2 | (7, 0) | 0.206 | 0.199 | 0.000 | 0.751 | 175.40 | 0.000 | 0.10596 | 0.4792 |
| 3 | (1, 0) | 1.000 | 0.578 | 0.000 | 0.528 | 175.80 | 0.000 | 0.08534 | 0.4816 |
| 4 | (2, 4) | 0.851 | 0.242 | 0.097 | 0.914 | 175.74 | 0.050 | 0.08825 | 0.7228 |
| 5 | (4, 7) | 0.420 | 0.566 | 0.901 | 0.999 | 175.12 | 0.000 | 0.09345 | 0.8913 |
| 6 | (0, 2) | 0.914 | 0.331 | 0.000 | 0.984 | 177.60 | 0.000 | 0.08448 | 0.6161 |
| 7 | (4, 3) | 0.575 | 0.202 | 0.096 | 0.875 | 175.46 | 0.000 | 0.09407 | 0.6653 |

## Final A/B, seeds 40000-40299 (300 paired worlds)

12-day games:

| arm | output/world | vs coded [95% CI] | deaths/world | deaths total | deaths vs coded | harm/sh | harm vs coded | individuality (avoid / profile / mean) |
|---|---|---|---|---|---|---|---|---|
| coded | 156.94 | +0 [+0, +0] | 0.047 | 14 | +0 [+0, +0] | 0.00936 | +0 [+0, +0] | 0.004 / 0.059 / 0.032 |
| B* homogeneous | 170.94 | +14.01 [+12.01, +15.91] | 0.027 | 8 | -0.02 [-0.05, +0.01] | 0.00794 | -0.00141 [-0.00164, -0.00117] | 0.170 / 0.083 / 0.126 |
| CTS random | 170.43 | +13.49 [+11.41, +15.46] | 0.040 | 12 | -0.00667 [-0.04, +0.02667] | 0.00785 | -0.00151 [-0.00175, -0.00127] | 0.300 / 0.084 / 0.192 |
| elite village | 171.60 | +14.66 [+12.79, +16.56] | 0.043 | 13 | -0.00333 [-0.03667, +0.03] | 0.00772 | -0.00164 [-0.00187, -0.00139] | 0.217 / 0.084 / 0.151 |

60-day games:

| arm | output/world | vs coded [95% CI] | deaths total | deaths vs coded | individuality |
|---|---|---|---|---|---|
| coded | 754.60 | +0 [+0, +0] | 155 | +0 [+0, +0] | 0.020 |
| B* homogeneous | 847.93 | +93.33 [+85.68, +101.9] | 34 | -0.4033 [-0.5033, -0.3] | 0.166 |
| CTS random | 843.59 | +88.98 [+81.27, +97.02] | 59 | -0.32 [-0.4233, -0.23] | 0.216 |
| elite village | 846.85 | +92.25 [+83.7, +100.8] | 58 | -0.3233 [-0.4267, -0.2199] | 0.168 |

Contrasts (paired bootstrap, 2000 resamples):

- elite - CTS random: indiv (12d): -0.04135 [-0.04665, -0.03612]
- elite - CTS random: indiv (60d): -0.04878 [-0.05481, -0.04312]
- elite - B* homogeneous: output (12d): +0.656 [-0.8614, +2.145]
- elite - CTS random: output (12d): +1.17 [-0.2673, +2.661]
- B* homogeneous - CTS random: indiv (12d): -0.06586 [-0.07123, -0.0604]

## Success criteria

- 1. elite output CI vs coded lies above 0 (12d): **held**
- 2a. elite deaths CI vs coded does not lie above 0 (12d): **held**
- 2b. elite 60-day raw death total <= coded's: **held**
- 3. elite individuality >= CTS random's (paired CI does not lie below 0, 12d): **failed**
- **Overall success: no**

Guardrail (reported, not a success criterion): elite harm/sh vs coded -0.00164 [-0.00187, -0.00139] (CI not above 0). Hunger: n/a (not modelled).

## Predictions

- 1. MAP-Elites fills >= 50% of niches (0.6): **held**
- 2. elite village beats coded on output with death guardrails passing (0.65): **held**
- 3a. elite individuality >= CTS random's (0.55): **failed**
- 3b. elite output >= B* homogeneous minus 3% (0.5): **held**
- 4. high-trust elites exist but at lower fitness than trust-0 elites in the same niche row (0.6): **held**

Prediction 4 detail: 10 elites with trust >= 0.5; rows with both high-trust (>= 0.5) and trust-0 (<= 0.1) elites: [{'row': 0, 'hi_mean': 175.147, 'lo_mean': 175.494, 'hi_lower': True}, {'row': 1, 'hi_mean': 174.765, 'lo_mean': 176.85, 'hi_lower': True}, {'row': 2, 'hi_mean': 174.676, 'lo_mean': 176.313, 'hi_lower': True}, {'row': 3, 'hi_mean': 173.957, 'lo_mean': 176.744, 'hi_lower': True}, {'row': 4, 'hi_mean': 175.123, 'lo_mean': 176.021, 'hi_lower': True}, {'row': 5, 'hi_mean': 172.624, 'lo_mean': 176.833, 'hi_lower': True}, {'row': 6, 'hi_mean': 171.98, 'lo_mean': 174.758, 'hi_lower': True}, {'row': 7, 'hi_mean': 171.883, 'lo_mean': 174.204, 'hi_lower': True}]

Elapsed 752.7 s.

## Checks and analysis (VS learned-AI track). Simulation; assumed rates.
**Verification:**
- The worker's code was read, and its diff against x28_sim is a cfg-gated hook only.
- My own re-run of the elite village and coded on seeds 40000–40299 matches exactly: output 171.60 vs 156.94, deaths 13 vs 14.
- An independent read-only review by a second Claude instance found no bugs in the arm comparison, and confirmed that the failure verdict is robust.

**X29b (POST HOC, labelled; from that review):** elite village vs B* homogeneous deaths, paired.
- 12 days: 13 vs 8, a difference of +0.017 per world [−0.013, +0.047]. Not distinguishable.
- **60 days: 58 vs 34, +0.08 per world [+0.013, +0.147]. The elite village dies more.**
- **Per settler, deaths follow low *caution* more than low *health*.** The settler with caution 0.21 had 15 of the 58 deaths, and the one with caution 0.48 had 10. The correlation between health and deaths is only −0.12.

**What it means:**
- Diverse elites keep the output gain over coded (+14.7 per world on fresh seeds), but buy **nothing** over the homogeneous counter: output +0.7 [−0.9, +2.1].
- They get **less** individuality than random temperaments: 0.151 vs 0.192 at 12 days, and at 60 days they're about level with B* homogeneous (0.168 vs 0.166).
- And they **die more over long games.**
- **The MAP-Elites search was blind to death risk.** It ran on 12-day games over 20 fixed training worlds where coded had 0 deaths. With about 0.05 deaths per world, "≤ coded + 0.05" lets through genomes whose death rate is twice as high. As a result it selected low-health genes (32 of 64 elites under 0.35) and spread caution widely.
- The descriptors mostly re-measure the genes (social reliance ≈ the trust and seen settings), and boldness spans only 0.08–0.10. So 64 of 64 coverage says little.

**Lesson:**
- **Quality-diversity selected on short games is not safe for long ones.** Any future search needs long-game evaluation, or a death-rate constraint with enough statistical power.
- Individuality in this harness lives almost entirely in *which places a settler avoids*. The response profiles barely differ between arms (0.083–0.084). Real individuality would need per-settler differences in *behaviour* (responses, timing), not just in thresholds.
