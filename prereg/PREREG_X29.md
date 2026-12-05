# PREREG X29: quality-diversity (MAP-Elites) for settler individuality
Registered 2026-11-30, before any X29 run. Offline, in the X28 harness (`food/x28_sim.py`, unchanged except for a per-settler parameter hook); no mod contact. **Simulation; assumed rates.** Built by an second Claude instance from this file and checked by me, then reviewed by a separate read-only second-instance worker.

## Question
Can a village of diverse elites, one settler per filled niche, keep coded-or-better output and the death guardrail while getting more individuality? In X25–X28, random temperaments (CTS) bought individuality at a cost in harm or hunger.

## Engine and per-settler genome
- **Base engine:** the X28 "own+seen" counter: real-cost harm price, no gossip, no map, and the two-source rule. It was X28's best arm on fresh seeds (12-day and 60-day).
- **Genome, per settler, 4 parameters, each in [0, 1]:**

  | parameter | meaning |
  |---|---|
  | `caution` | price multiplier 0.4 + 1.2·caution, as X28's C |
  | `health` | death-term multiplier 2·health: 0 ignores the death term, 1 is X28's real price, 2 doubles it |
  | `trust` | gossip weight w_t = trust (gossip is back in play, so MAP-Elites can find out whether some settlers benefit) |
  | `seen` | weight on what it saw, w_s = 2·seen (X27's fit put it at 2) |

- **Homogeneous B\*:** every settler at caution 0.5, health 0.5, trust 0, seen 0.5. That's exactly X28's own+seen.

## Behaviour descriptors (per settler, measured in the sim, averaged over evaluation worlds)
- **Boldness:** the mean *true* per-slot risk the settler took. A slot at home counts 0.
- **Social reliance:** others' evidence as a share of the total, at the end of the run: (w_s·seen harms + w_t·told harms) / (own harms + w_s·seen harms + w_t·told harms). It's 0 if the total is 0.
- **Grid:** 8 × 8. Bin edges are set from the descriptor ranges of 200 random genomes (the 2.5th and 97.5th percentiles), before the search starts.

## MAP-Elites (training worlds only, seeds 0–999)
- **Evaluation of a genome:** a homogeneous village of that genome, on 20 training worlds drawn from seeds 0–999.
  - **Fitness:** mean village output.
  - **Feasibility:** mean deaths ≤ coded's mean on the same 20 worlds, plus 0.05.
  - **Descriptors:** averaged over settlers and worlds.
- **Search:**
  - 200 random genomes to start;
  - then 1,800 mutations (Gaussian, σ = 0.1, clipped) of uniformly chosen elites;
  - 2,000 evaluations in total, with one fixed random seed for the search.
- **Report:** coverage (the share of niches filled), the QD-score (the sum of elite fitness), and the elite map.

## Elite village
Take the elites whose fitness is ≥ the median elite fitness. Choose 8 of them by farthest-point sampling in descriptor space, starting from the best elite. Each of the 8 settlers gets one of those genomes.

## Final A/B, on fresh seeds 40000–40299 (never used before, G26), run once
**Arms:**
- coded;
- **B\* homogeneous** (own+seen);
- **CTS random**: own+seen with X28's CTS temperaments;
- **elite village**.

**Measures:**
- **Primary:** output per world, in 12-day games.
- **Guardrails vs coded:** deaths (a paired CI, plus raw totals) and harm per settler-hour.
- **Also run as 60-day games:** output and raw death totals.
- **Individuality:** the X26 mean of avoid-set Jaccard and response-profile L1.

**Success:**
- the elite village's output CI vs coded lies above 0;
- its deaths are not above coded's (the CI doesn't lie above 0, **and** its 60-day raw total is ≤ coded's);
- **its individuality is ≥ CTS random's** (a paired CI that doesn't lie below 0).

Note: in trips, coded's individuality is about 0.03 (X26), so "≥ coded" is trivial; CTS random is the meaningful bar. Also, **hunger isn't modelled** in the trips harness (no food since X26), so the hunger guardrail is n/a.

## Predictions (credence)
1. MAP-Elites fills ≥ 50% of niches (0.6).
2. The elite village beats coded on output, with the death guardrails passing (0.65).
3. The elite village's individuality is ≥ CTS random's (0.55), with output ≥ B* homogeneous minus 3% (0.5).
4. Elites with high trust exist, but sit at lower fitness than trust-0 elites in the same niche row. This is consistent with X28's finding that gossip hurts (0.6).

## Deviations
Logged here, labelled post hoc.
- **Build deviations:** the builder's "simplest readings" are listed in X29_BUILD_NOTES.md, which was written before the final A/B.
- **POST HOC, X29b:** a paired death comparison of elite vs B* homogeneous, and per-settler deaths (`food/x29b_posthoc.py`, `x29b.json`), from the second-instance review. The final A/B was not re-run.
