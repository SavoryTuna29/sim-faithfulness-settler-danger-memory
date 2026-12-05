# X36 digest: "go by day" as a property of jobs
2026-12-05. Pre-registered in PREREG_X36.md, run once on fresh seeds 100000–100299. **Simulation; assumed rates.**

Code: `food/x36_sim.py` is x35_sim plus the `dayjobs` hook. With it off it gives the same result (checked on seed 80001). Runner: `food/x36_run.py`. Results: `food/x36.json`.

**Rule:** in the evening, a day job (hunting, far foraging or mining in forest, savanna, mountain or cave) waits for morning, and the settler does an anytime job (fields, fishing) instead.

| world, 60 days | real | real + day jobs | the X30 counter (+rules) | +rules + day jobs |
|---|---|---|---|---|
| as X34: output / deaths / harms per village | 676 / 386 / 120 | **848 / 72 / 86** | 809 / 8 / 73 | 834 / 3 / 60 |
| moderate: output / deaths / harms | 877 / 6 / 88 | **949 / 1 / 53** | 908 / 0 / 42 | 918 / 0 / 33 |

Paired comparisons vs base, moderate world, 60 days:
- **real + day jobs:** output +72 [+68, +77], harms −34.5 [−36.0, −33.1].
- **counter + day jobs:** output +9.4 [+5.9, +12.9], harms −8.5 [−9.5, −7.6].
- At 12 days, both are positive as well: real +14.1, counter +2.4.

**Criteria:** both bases **PASS** (60-day output CI not below 0, harms CI below 0) in both worlds.

**Predictions:**
- Harms fall: right.
- Output level for the counter: wrong. It rose a little (+1%).
- Real's deaths fall in the "as X34" world: right (386 → 72).

**Big caveat.** In this sim all yield is interchangeable, so swapping an evening hunt for evening fishing loses nothing. In the colony mod a deferred job's *specific* output (meat, ore) arrives a few hours later, while the anytime job's output may not be what the village needs right now. So the output gain is an upper bound.

**What's robust:** the harm cut, about 40% fewer harms for the coded rules in the moderate world. This is the cheapest safety win found in X24–X36. It's a **simple coded rule with no learning**, the kind of rule the mod already has.
