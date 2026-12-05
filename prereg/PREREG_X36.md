# PREREG X36: "go by day" as a property of jobs
Registered 2026-12-05, before any X36 run. Offline: `food/x36_sim.py` is x35_sim plus a `dayjobs` hook that is off by default. **Simulation; assumed rates.**

## Design
- **Day jobs** are trips to forest, savanna, mountain and cave: 8 of 12 regions. These are hunting, far foraging and mining, where the evening multiplies risk: predators ×3, drifters ×4, falls ×2.5.
- **Anytime jobs** are plain and river: 4 regions, such as fields and fishing.
- **In the evening slot, a day job is deferred.**
  - **Counter:** day-job options are excluded in the evening, so it picks an anytime job or stays home.
  - **Real-rules arm:** if the yield-softmax pick is a day job, it re-picks among anytime jobs. This is a coded rule the mod could add without the counter.

## Arms
- real (X33);
- **real+dayjobs**;
- +rules (the X30 counter, with storm and dusk rules);
- **+rules+dayjobs**.

Two worlds: "as X34" and "moderate" protection (X35). Fresh seeds 100000–100299, at 12 and 60 days, run once. h = 0.

## Measures
Output, deaths (raw totals), harm count, and evening share of day-job trips.

## Success
**Primary, for each base, in the moderate world (the more realistic one, given 0 deaths in the soaks):** dayjobs vs base has a 60-day output CI that doesn't lie below 0, **and** 60-day harms are lower (the paired CI lies below 0).

## Predictions
- Harms fall for both bases (0.8).
- Output: no loss for real (0.6). For the counter, it's about level, because the counter already prices evening risk (0.6).
- Deaths fall for real in the "as X34" world (0.8).

## Deviations
None. The results are in X36_DIGEST.md: passed for both bases in both worlds.
