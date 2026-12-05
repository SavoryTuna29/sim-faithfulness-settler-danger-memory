# PREREG X27: learned components inside the structured counter
Registered 2026-11-30, before any X27 run. This tests X26's lesson. Offline, in the X26 harness (`food/x26_sim.py`); nothing touches the mod. **Simulation; assumed rates.**

## A bug found in X26, fixed for every X27 arm
In X26, evening gossip told only **that evening's** harms: morning harms were never gossiped. That weakened the "told" channel for every arm. X27 gossips both slots' harms each evening. X26's numbers stand as run; X27 re-runs its baseline under the fix, so nothing is compared across the bug.

## The baseline to beat: B*
bayes + health-aware cost + CTS temperament + the two-source region rule. It uses X26's tuned s0 = 4, w_s = 1, w_t = 1, κ = 1. Its priors (biome × cause) and threat multipliers are **designer knowledge**, the generator's own.

## Learned components
All are fitted on training worlds 0–399 from **trip outcomes only**: no ground-truth rates, the same as would be available in-game. The behaviour policy is none or coded, at random.
- **L-mult, threat multipliers:** for each cause, the effects of night, storm, armed, gear and group, fitted log-linearly by conditional (multinomial) likelihood within each (world, region). This removes the unknown region rate.
  - Normalised so that a day trip with no protection = 1.
  - The storm cause keeps its public-forecast structure: it applies only in a storm. Its rate during storms is learned like any other.
- **L-prior, biome × cause priors:** an empirical Bayes fit across training regions.
  - mean = Σ harms / Σ multiplier-weighted exposure;
  - per-cell strength s = m(1 − m)/var_true − 1, where var_true = the observed variance of region rates minus the binomial noise, clipped to [1, 500].
  - Unlike B*'s single s0, this gives each cause its own strength. Predators vary a lot between regions (a weak prior); falls and drowning don't (a strong prior).
- **L-attr, attribution weights:** per cause, w_s and w_t chosen from {0, 0.25, 0.5, 1, 1.5, 2} by the predictive log-likelihood of the next trip's outcome. That's fitted on snapshots of evidence logged before each training trip.
- **L-all:** all three learned, so no designer priors or multipliers at all. Its attribution weights are fitted using the learned priors and multipliers.

## Arms, on test worlds 20000–20299, paired
B*, L-prior, L-mult, L-attr and L-all, each with the health-aware cost, CTS and the two-source rule, as in B*.

## Ablation: does observing others help once the estimator is structured?
- **B*-own:** w_s = w_t = 0, and the map isn't used.
- **L-all-own:** the same.
- **Witness rate:** reported per world:
  - the share of harms seen by at least one other settler;
  - the share gossiped;
  - per settler, its own harms vs the harms it saw or was told about.
- **Witness sensitivity ("visible injuries"):** an injured settler is seen at home that evening by each other settler with p 0.5 (harm, cause and region; no exposure). B*, B*-own, L-all and L-all-own are re-run in this setting.

## Rules
- **A learned arm beats B* if:**
  - the CI of its harm difference lies below 0;
  - its deaths difference CI doesn't lie above 0;
  - the CI of its yield ratio doesn't lie entirely below 0.95.
- **It matches B* if** the harm difference CI lies within ±10% of B*'s harm.
- **Observation helps if** the CI of (own − full) on harm lies above 0.
- **Guardrails vs coded** (deaths, and yield ≥ 0.9×) are reported for every arm.

## Predictions (credence)
1. L-mult recovers the designer multipliers to within ±30% for every cause and context with real exposure (0.6), and matches B* (0.65).
2. L-prior **beats** B* (0.4), through per-cause prior strength. Otherwise it matches (0.45).
3. L-attr matches B* (0.65).
4. L-all matches B* (0.5). That would mean the structure, not designer knowledge, carries the result.
5. Observation helps in the structured estimator: B*-own is worse than B* (0.7).
6. Under 25% of harms are seen by another settler in the base setting (0.6). Under visible injuries, the gain from observation is larger (0.7).

## Deviations
Logged here, labelled post hoc.

**POST HOC, X27b (after seeing X27):** a headroom check. B*'s decision rule was given the true rates (an oracle; `x27b_oracle.py`, `x27b.json`), added to explain the observation null. The registered arms are unaffected.
