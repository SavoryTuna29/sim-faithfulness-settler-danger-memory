# PREREG X40: a cause-aware danger memory (the human director's design idea)
Registered 2026-12-05, before any X40 run. Offline: `food/x40_sim.py` is x37_sim plus hooks that are off by default. **Simulation; assumed rates. Every dynamic below is an ASSUMPTION** until the mod's maintainers send real Vintage Story facts on despawning, territory and spawn rules.

## Idea
A settler hurt by a passing spawn shouldn't shun that place for long. A resident bear justifies avoiding its place only while the bear is there. Terrain dangers last. The aim is that no place gets abandoned forever because of one sighting.

## World dynamics (assumed; `dyn`, applied to every arm, common random numbers per seed)
- **Residents** (wolf, bear, hyena): each (place, predator) with a base rate is present or absent.
  - A present one leaves with probability 1/10 per day, a mean stay of 10 days.
  - An absent one returns with probability 1/20 per day.
  - It starts present with probability 1/3, the stationary share.
- **Transient spawns** (drifters): each place has, each day, a 10% chance of a burst at ×5 the drifter rate for that day only.
- **Terrain** (fall, drowning, cold, heat): static. Storms are as before.

## Memory arms (all on the shipped bundle: the real rules plus day jobs; moderate world)
- **shipped:** no memory.
- **memo3:** X39 (last 3 own harms per place, counted within 10 days, −0.4 score each).
- **causemem:** own harm events, each with its cause class. A place's score is Σ w·exp(−age/τ_class).
  - **τ:** terrain 20 days, transient 1 day, resident 5 days.
  - **Resident decay:** each quiet (unharmed) trip to the place multiplies that place's resident weights by 0.7.
  - **Choice:** where to go is a softmax on yield − 0.4·score.
- **causemem+gossip:** the same, plus the evening gossip of others' harms with their cause, at weight 0.5.
- **counter+dj:** the X37 counter, for reference. Its false-aversion definition differs (see below).
- **Sensitivity sweep** (causemem+gossip): (τ_transient, τ_resident) = (0.5, 2), (1, 5) [primary], (3, 10).

## Measures
Fresh seeds 120000–120299, at 12 and 60 days, run once.
- output;
- harms;
- deaths;
- visibility (X39);
- **long-run false aversion:** over days ≥ half the game, the share of *currently* safe places (current true non-storm risk < 0.03) that the settler avoids (penalty ≥ 0.4). This applies to the memory arms. The counter's figure uses its own threshold rule, so it isn't directly comparable.

## Success (primary: causemem+gossip vs memo3, 60 days)
1. Long-run false aversion is lower (the paired CI lies below 0).
2. Output is not lower (the CI doesn't lie below 0).
3. Harms are not higher by more than 5%.

**Secondary:** causemem+gossip vs shipped: harms are lower (the CI lies below 0).

## Predictions
- 1 holds (0.7);
- 2 holds (0.6);
- harms are about level with memo3 (0.6);
- gossip adds visibility without adding false aversion (0.5).

## Deviations
None. The results are in X40_DIGEST.md: criteria 1 and 3 passed, criterion 2 (output) failed by −0.8%, and the secondary passed.
