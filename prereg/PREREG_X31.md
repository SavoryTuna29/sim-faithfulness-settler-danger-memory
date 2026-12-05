# PREREG X31: a "go by day" planner, with home work given a value
Registered 2026-12-04, before any X31 run. Offline: `food/x31_sim.py` is x30_sim plus two cfg hooks that are off by default. No mod contact. **Simulation; assumed rates.**

## Why "go by day" was never used
In X24–X30 a settler at home produces nothing. So in the evening, "wait for morning" means giving up a whole trip, and any evening trip with positive value beats it.

In the colony mod, a settler who isn't on a trip does home work: farming, crafting, cooking. Suppose trips are job-driven and jobs don't run out. Then "go tonight" does the job tonight, and the morning is free for the next job. "Wait" does home work tonight and the job in the morning. Tomorrow morning is a trip in both cases, so the decision reduces to one comparison:

**the evening trip (yield, with evening risk priced at real cost) vs home work tonight (value h).**

A one-slot planner that values home at h is therefore the tonight-vs-morning planner under job-driven trips. With h = 0 it is X30.

## Hooks
- **`home_val = h`:** a slot spent at home (resting, held by a rule, or by choice) adds h · mean(yield) to output. This is applied to every arm, including coded, as part of the world's accounting.
- **`planner`:** the counter's "stay home" option is scored at h · mean(yield) instead of 0, so the settler weighs tonight against home work. This is the go-by-day choice, and it applies to every slot, including storm slots.

## Arms
Fresh seeds 60000–60299, at 12 and 60 days, run once. The primary run uses h = 0.5; a sensitivity run uses h = 0.25.
- coded;
- own+seen;
- own+seen+planner;
- +rules (storm and dusk, X30);
- **+rules+planner** (primary);
- +rules+planner+style0.3.

All counter arms are X28 own+seen (real price, no gossip, CTS, two-source rule).

## Measures
- output, including home work;
- deaths (raw totals and a paired CI);
- storm harms;
- **evening share of trips and the evening home rate** (go-by-day use);
- individuality (profile L1).

**Storm cost with the planner** = output of +rules+planner minus own+seen+planner, as a % of own+seen+planner. Compare it with X30's 5.1%. Part of any change comes from the accounting alone (home slots now count for something), so I also report the same gap without the planner: +rules minus own+seen.

## Success (primary, h = 0.5, +rules+planner vs +rules)
1. The 12-day output CI lies above 0.
2. The 60-day raw death total is ≤ +rules'.
3. The evening share of trips falls by ≥ 0.05 absolute, at 60 days.

**Secondary:** the storm cost with the planner is < 2.5% at 12 days.

## Predictions (credence)
- The planner raises output (0.65).
- The planner lowers deaths (0.6).
- The evening share falls by ≥ 0.05 (0.7).
- The storm cost is < 2.5% with h = 0.5 (0.6), mostly from the accounting rather than from the planner.

## Caveat
h is an assumption, so h = 0.25 is reported as a sensitivity check. The real value is home-work output per slot relative to trip output, which should come from the mod's logs.

## Deviations
None. The results are in X31_DIGEST.md: criteria 1 and 3 failed, criterion 2 passed (failed at h = 0.25), and the secondary passed.
