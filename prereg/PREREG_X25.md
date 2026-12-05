# PREREG X25: three follow-ups to X24, offline in the X24 village
Registered 2026-11-30, before any run. The lead's follow-ups to X24. I've numbered them X25 because X24b already names X24's post-hoc check. Same harness (`food/x24_sim.py`), the same 300 test worlds (seeds 10000–10299), and tuning only on training worlds 0–99. No mod contact. **Simulation; assumed rates.** Reference values from X24, base setting: learned harm 0.0090 per settler-hour; coded harm 0.0174; individuality coded 0.318 vs learned 0.167; false region aversion learned 0.023.

## Part 1: a strong hand-built baseline, the per-settler Bayesian counter ("bayes")
**Food, per settler and type:** θ = the sickness rate per eat, with a Beta(α, β) belief.
- α = α0 + own_blame + w_s·seen_blame + w_t·told_blame. told_blame is already discounted by the teller's estimated reliability.
- β = β0 + own_clean + w_s·seen_clean.
- **Prior:** mean m0 = π·0.7 + (1 − π)·0.02 (π = the category prior), with strength s0: α0 = s0·m0, β0 = s0·(1 − m0).
- **P(harmful)** = P(θ > θ*_food | Beta), so it uses both the posterior mean and its uncertainty.

**Region:** θ = the incident rate per visit.
- α = α0 + max(own_inc + w_s·seen_inc + w_t·told_inc, map_inc).
- β = β0 + own_visits + w_s·seen_visits (minus incidents, floored at 0).
- Prior mean 0.2·0.2 + 0.8·0.01 = 0.048, strength s0. P = P(θ > θ*_reg).

**Decision rule:** identical to learned: the same confidence, the same coded fallback below 0.2, veto at P ≥ 0.9 with confidence ≥ 0.5, and otherwise −2·P.

**Tuning, on training worlds 0–99, base setting:** a grid over s0 ∈ {1, 2, 4}, w_s ∈ {0.5, 1}, w_t ∈ {0.5, 1}, θ*_food ∈ {0.2, 0.35}, θ*_reg ∈ {0.05, 0.1}, which is 48 configurations.
- The pick is the lowest harm among configurations whose deaths are ≤ coded's and whose hungry share is ≤ coded's + 0.005, both on training worlds.

**Test:** bayes vs learned, paired, in both settings.
- **Prefer bayes** (simpler, inspectable, no weights to ship) if the 95% CI upper bound of (bayes − learned) on harm is ≤ 10% of learned's mean, and bayes passes the guardrails against coded.
- **Learned "clearly wins"** if that CI's lower bound is above +10% of learned's mean.
- Anything in between is reported as "inconclusive at the 10% margin".

**Prediction (0.55):** bayes is within the 10% margin of learned. Learned's advantage in X24 was calibration, and a Bayesian counter is calibrated by construction. The risk is the attribution of blame, where learned can weight timing and context in ways a hand formula doesn't.

## Part 2: individuality that keeps the harm gain
Each settler gets three temperament values in [0, 1]. They're drawn from a separate random stream, so the worlds stay identical across arms. They map onto existing the colony mod traits: caution c = 1 − bravery, trust t = sociability, self-reliance r = curiosity.

| component | effect (on the inputs to learned or bayes) |
|---|---|
| **C, caution** | the penalty weight λ_i = 1 + 2c, which is 2 at c = 0.5. The avoid flag is P ≥ 1/λ_i. |
| **T, trust** | gossip inputs × k_t = 0.25 + 1.25t |
| **S, self-reliance** | inputs from what it saw others do × k_s = 1.2 − 0.8r. Own experience is unscaled. |
| **P, personal prior** | the category prior × (0.5 + c) |

**Variants, applied to learned** (and the best one also to bayes):
- I-C;
- I-T;
- I-S;
- I-CTS;
- I-CTSP.

**Target:**
- harm ≤ 1.10 × learned (point estimate, CI reported);
- individuality ≥ coded's 0.318 (point estimate, CI reported).

Among variants meeting the target, the one with the fewest components wins. If none does, I report the best trade-off between harm and individuality, and say that none met the target.

**Predictions:**
- I-C alone raises individuality the most per unit of harm (0.5).
- I-CTSP reaches individuality ≥ 0.318 with harm ≤ 1.10× (0.5).

## Part 3: false region taboos (learned's 0.023)
**Diagnosis first:** for each false region taboo at day 10, its source. Was the culprit a single real incident in a safe region (p 0.01 per visit), an unreliable teller's wrong claim, or a co-present sighting?

**Variants:**
- **R-decay:** incident evidence (own, seen, told and the map copy used as model input) decays by exp(−24/τ) each day, with τ = 72 h. The coded rule's map is unchanged.
- **R-reevid:** a region can't be avoided or vetoed until there are ≥ 2 independent sources for it. A source is self, a witness, a distinct teller, or map_inc ≥ 2. Until then its P is capped at 0.49.
- **R-both.**

**Target:** false region aversion ≤ 0.005, with harm ≤ 1.05 × learned.

**Prediction (0.6):** R-reevid meets it; R-decay alone doesn't, because the false taboos come from single events, not old ones.

## Final
The recommended candidate combines the chosen Part 1 engine, the chosen Part 2 variant and the chosen Part 3 variant. It's run once on the test worlds and reported against coded and learned. The combination is untuned and labelled as such.

## Deviations
Logged here, labelled post hoc.
- **"Best trade-off" when no variant meets the target:** the highest individuality with harm ≤ 1.10×, or else the lowest harm. Defined in code before the run.
- **The final engine:** bayes if Part 1 says "prefer bayes", otherwise learned. Defined in code before the run.
- **POST HOC, X25b:** the re-evidence cap was changed to min(0.49, 0.95/λ_i). With personal λ, the registered cap of 0.49 sat above cautious settlers' avoid line, which is a design flaw found in the final combination. Re-run for both engines.
