# X31 digest: "go by day" planner (home work given a value)
2026-12-04. Pre-registered in PREREG_X31.md, run once on fresh seeds 60000–60299. **Simulation; assumed rates.** No mod contact.

Code: `food/x31_sim.py` is x30_sim plus the `home_val` and `planner` hooks. With them off it gives the same result as x30 (checked on seed 50001). Runner: `food/x31_run.py <h>`. Results: `food/x31_h0.5.json` and `food/x31_h0.25.json`.

## Results, primary h = 0.5 (output includes home work)

| arm | 12-day output | 60-day output | 60-day deaths | evening share (12 / 60 days) | evening home rate (60 days) |
|---|---|---|---|---|---|
| coded | 181.2 | 895.1 | 128 | .509 / .505 | .22 |
| own+seen | 183.2 | 919.3 | 51 | .507 / .508 | .11 |
| own+seen+planner | 180.9 | 910.7 | 31 | .492 / .500 | .15 |
| +rules | 181.4 | 918.0 | 8 | .502 / .506 | .17 |
| **+rules+planner** | 179.5 | 912.4 | 6 | .494 / .502 | .19 |
| +rules+planner+style0.3 | 179.5 | 907.7 | 4 | .489 / .500 | .20 |

## Against the criteria (primary: +rules+planner vs +rules, h = 0.5)
1. **Output CI above 0: FAIL.** The planner costs output: −1.8 [−3.0, −0.8] at 12 days and −5.6 [−9.4, −2.0] at 60 days.
2. **60-day deaths ≤ +rules': PASS** (6 vs 8, CI spans 0). At h = 0.25 it fails (11 vs 8).
3. **Evening share falls by ≥ 0.05: FAIL.** The fall is about 0.005.

**Secondary, the storm cost: PASS, mostly from the accounting, as predicted.**

| h | storm cost without the planner (+rules vs own+seen) | with the planner |
|---|---|---|
| 0.5 | −1.0% | −0.7% |
| 0.25 | −3.1% | −2.7% |
| 0 (X30) | −5.1% | n/a |

Most of X30's 5% storm cost came from counting a home slot as worth nothing. Once home work has value, waiting out a storm costs about 1% (h = 0.5) to 3% (h = 0.25). The planner itself recovers only about 0.3–0.4 points.

**Predictions:**
- The planner raises output: wrong.
- It lowers deaths: right without rules (51 → 31), a wash with rules.
- The evening share falls: wrong.
- The storm cost is < 2.5% at h = 0.5: right, and mostly from the accounting.

## What this means
- **A "stay home and do chores" option doesn't create a day preference.** Settlers already deal with dusk by choosing a different place or way to go, not by waiting. The evening share stays at about 0.50 in every arm. When home work has value, settlers stay home more in *both* slots. Because the counter's risk estimates lean cautious (an upper-bound posterior times caution), they stay home too often, and output drops.
  - This is my reading. I didn't measure where evening trips go.
- **For the mod:** "go by day" probably needs to be a property of *jobs* (some jobs are only worth doing by day), not a general home-vs-trip comparison. A tonight-vs-tomorrow comparison on the same job only differs from this planner if jobs are scarce. That's a modelling question for the mod's real job queue.
- **The storm rule is cheap once home work counts:** about 1–3% output for 0 storm harms and far fewer deaths. That strengthens the X30 recommendation of storm and dusk rules as a floor.
- **Real h is unknown.** It's home-work output per slot relative to trip output, and should come from the mod's logs.

## Deviations
None. The h = 0.25 sensitivity check was pre-registered.
