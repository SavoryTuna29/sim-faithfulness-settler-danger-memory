# PREREG X37–X39: the shipped bundle (the colony mod master <commit>) plus gossip, individuality, and "visible learning"
Registered 2026-12-05, before any run. Offline: `food/x37_sim.py` is x36_sim plus hooks that are off by default. **Simulation; assumed rates.**

## Common setup
- **Seeds:** fresh, 110000–110299, at 12 and 60 days, run once.
- **World:** the primary world is X35 "moderate" (HEAL .10, PROT .5, ENV .5), because the soaks had 0 deaths. The "as X34" world is reported as a sensitivity check.
- **"Shipped":** the X33 real arm (storm rule, hurt-dusk rule, taste nudge) plus X36 day jobs. That's what master now has.

## X37: does trip gossip still help once day jobs exist?
The shipped mod has no danger memory, so gossip there has nothing to feed. The question only makes sense for the counter.
- **Arms:**
  - shipped (reference);
  - **counter+dj:** own+seen, storm and dusk rules, day jobs, CTS;
  - **counter+dj+gossip:** the same plus trip gossip (X32), no map.
- **Success (gossip helps):**
  - the 60-day output CI of counter+dj+gossip vs counter+dj doesn't lie below 0;
  - its false aversion is lower;
  - its 60-day deaths are ≤ counter+dj's.
- **Prediction:** it helps, mainly through false aversion (0.65).

## X38: individuality on the shipped bundle; do day jobs flatten night owls?
- **Arms:**
  - shipped without day jobs (real);
  - **shipped** (real + day jobs);
  - **shipped + owl exemption:** a settler with a positive evening taste keeps an evening day job with chance 0.3 × taste (the same chance as the other taste nudges).
- **Measures:**
  - profile individuality (L1);
  - **owl signal:** the Pearson correlation, across settlers, between evening taste and the settler's evening share of trips;
  - evening day-job share;
  - harms, output.
- **Predictions:**
  - Day jobs lower the owl signal (0.7).
  - The exemption restores at least half of it (0.6), at a harm cost under 10% of the day-jobs harm saving (0.6).
- **Success for the exemption:**
  - its owl signal is ≥ halfway between shipped and real (a paired CI on the per-world correlation);
  - it keeps ≥ 80% of the day-jobs harm saving at 60 days.

## X39: a cheap danger memory as "visible learning"
- **Arm "shipped + memo3":** each settler keeps only its last 3 harm days per place. When choosing where to go, a place's yield score drops by 0.4 for each of those harms within the last 10 days: a softmax on yield − 0.4·n.
  - It uses own harms only.
  - It's no counter: there are no trip counts and no context.
- **Visibility metric** (what a player would notice): after a settler is harmed at place r, the chance that **none of its next 4 trips go back to r**. This is compared with the same chance after an unharmed trip to r. The difference is reported per arm.
- **Arms:** shipped vs shipped + memo3.
- **Success:**
  - the visibility difference vs shipped is ≥ +0.10 (a paired CI above 0);
  - the 60-day output CI doesn't lie below 0;
  - 60-day harms don't rise.
- **Predictions:**
  - visibility rises by ≥ 0.10 (0.75);
  - harms fall slightly (0.6);
  - output about level (0.6).

## Deviations
None. The results are in X37_X39_DIGEST.md: X37 passed; X38's exemption criterion is moot (day jobs didn't flatten owls); X39 failed on output (−0.6%) and passed on visibility and harms.
