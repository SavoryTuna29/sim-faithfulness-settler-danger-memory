# X37–X39 digest: the shipped bundle (the colony mod master <commit>)
2026-12-05. Pre-registered in PREREG_X37_X39.md, run once on fresh seeds 110000–110299. **Simulation; assumed rates.**

Code: `food/x37_sim.py` is x36_sim plus the memo3, owl_exempt and seq hooks. With them off it gives the same result. Runner: `food/x37_run.py`. Results: `food/x37_x39.json`.

The primary world is "moderate" (the colony mod-like protection, almost no deaths). "Shipped" means the real rules plus day jobs.

## X37: trip gossip on top, once day jobs exist (for the danger counter)
- **Moderate world, gossip vs no gossip:**
  - 12-day output +1.4 [+0.5, +2.4];
  - 60-day output +0.0 [−2.9, +3.0];
  - false aversion 0.066 → 0.023 at 60 days (CI below 0);
  - deaths 0 vs 0.
- **PASS.** Gossip still helps, mainly by cutting wrongly avoided places, by about two-thirds.
- **Side finding:** in the moderate world, **the shipped bundle out-produces the counter+day-jobs design** (946 vs 915 at 60 days, about −3% for the counter). The counter halves harms (52 → 33 per village), but it pays for that in output. Once day jobs exist, the counter is a safety and "feel" feature, not an output one.

## X38: individuality on the shipped bundle; do day jobs flatten night owls?
- **No, so no fix is needed.** The owl signal (the correlation between evening taste and evening trip share) *rose* slightly with day jobs: 0.754 → 0.777 at 60 days, +0.02 [+0.003, +0.044]. Day jobs change *where* an evening trip goes, not *whether* a night owl goes out. The taste nudge still sets the timing.
- Profile individuality is unchanged (L1 0.069 → 0.071).
- **The owl exemption** (night owls sometimes keep an evening day job): owl signal +0.03, harms +3.4 per village (+6.5%; it keeps 91% of the day-jobs harm saving), output −7.5.
  - The pre-registered criterion ("restore half the lost signal") is **moot**, because nothing was lost.
  - **Recommendation: don't add the exemption.** It costs safety and output for a tiny bit of character.
- Predictions: "day jobs flatten owls" was wrong.

## X39: a cheap danger memory as "visible learning" (last 3 own harms per place, −0.4 yield score per harm in the last 10 days)
- **Visibility:** after a harm at a place, the chance a settler stays away for its next 4 trips rose by **+0.24 [+0.23, +0.25]**. With memo3 that "stays away" difference is 0.28, against 0.03 for shipped. A player would clearly see settlers avoid where they got hurt.
- **Output:** −5.5 [−7.9, −2.8] at 60 days (−0.6%), and −0.9 at 12 days. Harms −0.9 [−1.8, −0.01].
- **The pre-registered criteria: FAIL on output** (the CI lies below 0, though the cost is small). Visibility and harms pass.
- In the deadly "as X34" world, deaths fell from 79 to 62 at 60 days.
- **Reading:** about 10 lines of code buy a clearly visible "learns from getting hurt" behaviour for about 0.6% output. It's not free, so it's a taste call. It's much cheaper than the full counter (−3%).

**One caveat for all three:** the sim's places are 12 abstract regions, and real colony-mod is continuous terrain. A memory keyed on about 64-block cells is the natural mapping, and it's untested.
