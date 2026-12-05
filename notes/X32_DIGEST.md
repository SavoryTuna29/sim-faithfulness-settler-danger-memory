# X32 digest: gossip that carries trips, deduplicated
2026-12-04. Pre-registered in PREREG_X32.md, run once on fresh seeds 70000–70299. **Simulation; assumed rates.** No mod contact.

Code: `food/x32_sim.py` is x31_sim plus the `gossip_trips` and `no_map` hooks. With them off it gives the same result as x31 (checked on seed 50001, with and without gossip). Runner: `food/x32_run.py`. Results: `food/x32.json`.

## Results (300 worlds each)

| arm | 12-day output | vs own+seen | 60-day output | vs own+seen | 60-day deaths | false aversion (12 / 60 days) |
|---|---|---|---|---|---|---|
| coded | 157.7 | −12.9 | 756.6 | −80.6 | 148 | .087 / .491 |
| own+seen (X28 best) | 170.6 | 0 | 837.2 | 0 | 57 | .132 / .069 |
| +old gossip (bare harms) | 165.1 | −5.4 [−6.8, −4.1] | 800.4 | −36.8 | 28 | .234 / .241 |
| **+trip gossip** | **172.2** | **+1.6 [+0.2, +3.0]** | 837.8 | +0.6 [−5.3, +5.9] | 51 | **.076 / .031** |

## Against the criteria
1. **Trip gossip beats old gossip: PASS.** +7.1 [+5.6, +8.5] at 12 days and +37.4 at 60 days.
2. **Trip gossip vs own+seen: PASS.** 12-day output +1.6 [+0.2, +3.0], and 60-day deaths 51 vs 57.

**Predictions:**
- It beats old gossip (0.8): right.
- It beats own+seen (0.45): right, but small. At 60 days it is level.
- It has the lowest false aversion (0.6): right. It avoids 3% of safe places at 60 days, against 7% for own+seen and 24% for old gossip.

## What this means
- **X28's "gossip hurts" was a modelling artefact.** Bare-harm gossip only ever pushed risk up, so villages grew fearful: 24% of safe places avoided, and −37 output over 60 days. It did cut deaths (28), but only by staying home.
- **When gossip carries the trips behind the harms, and listeners skip trips they saw themselves, it turns into a small net gain.** It gives the best false aversion of any arm in X24–X32. Output is a little higher at 12 days and level at 60 days, with a few fewer deaths.
- **Individuality** (avoid-set Jaccard) falls slightly: 0.30 → 0.28 at 12 days. Shared information makes villages a little more alike. That's expected, and small.
- **For the mod:** if settlers gossip about danger, they should talk about trips ("went to the north woods armed, nothing happened"), not only injuries. They should also not re-count what the listener saw. The summary's "gossip for talk only" is softened to "gossip with trips is OK".

## Deviations
None.
