# PREREG X30: storm and dusk hard rules, plus per-settler response styles
Registered 2026-12-04, before any X30 run. Offline, in the X28 harness: `food/x30_sim.py` is a copy of `x28_sim.py` with three cfg hooks that are off by default. No mod contact. **Simulation; assumed rates.**

## Why
- **Smarter use of the environment.** TRACK_B_SUMMARY lists two gaps a player would notice: the counters walk into forecast storms, and hurt settlers still go out at dusk. Both need fixing before any in-game test.
- **More individuality.** X29's lesson was that settlers differed almost only in which places they avoided, while how they made trips was the same for everyone. Individuality has to show up in behaviour.

## Changes (cfg hooks, all off by default)
- **`storm_rule`:** no trip in a forecast storm slot. The settler stays home.
- **`dusk_rule`:** a settler below 0.5 health stays home in the evening slot. This is the coded rule, now applied to the counter.
- **`style = s`:** each settler gets a fixed taste vector in [-1, 1]^4: (armed, gear, group, evening). It is drawn from its own rng stream, seed + 13,000,000, so it never shifts any other draw.
  - Each trip option gains s · mean(yield) · (taste · [a, g, gp, night]).
  - Staying home stays at 0.
  - The real-cost harm price is unchanged, so a taste can only tip a choice between options that are already close on risk.
  - In the mod, the tastes would come from traits, for example sociable → group, prudent → gear, brave → armed, night-owl → evening. That fits soft personality-job drift.

## Arms
All counter arms are X28 own+seen (real price, no gossip, CTS temperaments, two-source rule), exactly as in x28c and x29.
- coded;
- own+seen;
- **+rules** (storm_rule and dusk_rule);
- **+rules+style0.15** (primary);
- +rules+style0.3 (secondary).

## Seeds and measures
- **Seeds:** fresh, 50000–50299 (never used before), run once. Game lengths: 12 days and 60 days.
- **Measures:**
  - output per world;
  - deaths, as raw totals and as a paired CI;
  - storm harms, as raw totals;
  - evening share;
  - individuality: avoid-set Jaccard, response-profile L1, and their mean (as X26 and X29).

## Success, for +rules+style0.15 vs own+seen
1. **Output:** the 12-day paired CI lower bound is ≥ −3% of own+seen's mean (non-inferiority).
2. **Deaths:** the 60-day raw total is ≤ own+seen's, and the 60-day output CI vs coded lies above 0.
3. **Storms:** storm harms are 0 in both game lengths. This holds by construction, so it only checks that the rule is wired in.
4. **Individuality:** the response-profile L1 paired CI vs own+seen lies above 0 at 12 days.

## Predictions (credence)
- +rules cuts deaths and costs less than 2% output (0.7).
- Style0.15 raises profile L1 by ≥ 50% relative (0.7) and passes 1–2 (0.6).
- Style0.3 costs more than 3% output (0.4).

## Deviations
None. The run followed this file. The results are in X30_DIGEST.md: criterion 1 failed, and criteria 2–4 passed.
