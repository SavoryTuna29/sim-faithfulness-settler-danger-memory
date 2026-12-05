# PREREG X28: a real-cost harm price, total output as the objective, the value of information, and exploration for identifying responses
Registered 2026-11-30, before any X28 run. This is the last study in the proxy line; after it the line is parked until the colony mod's real rates exist. Offline, in the X27 harness (`food/x28_sim.py`, a copy of x27_sim with the changes below). Nothing touches the mod. **Simulation; assumed rates.**

## World change, for every arm
A harmed settler **rests the next slot** (no trip). Injuries now cost real work, as they would in-game.

## Harm price ("real cost")
For settler i at slot t, with H = 0.3 per harm and v̄ = 1.0, the mean output of a trip slot:
- **injury cost** = v̄, for the rest slot;
- **death cost** = v̄ × the settler's remaining slots in the run;
- **price_i(t)** = injury cost + death cost × q(health), where:
  - q = 1 if health ≤ H (one more hit kills);
  - q = 0.3 if H < health ≤ 2H (approximately the chance of dying during recovery);
  - q = 0 otherwise.
- **Trip utility** = yield × bundle cost × (1 − risk) − price × risk. Staying home = 0.
- **CTS caution** scales the price by (0.4 + 1.2·c), mean 1. Trust and self-reliance are as before.

## Primary measure
**Total village output per world** (the sum of trip yields over the run). Deaths and rest slots reduce it naturally.

**Guardrails vs coded** (paired CIs): deaths not above coded; harm per settler-hour not above coded.

## Arms (300 paired test worlds, seeds 20000–20299)
| arm | definition |
|---|---|
| coded | as in X26 |
| B*-old | the X27 baseline: λ = 2.5 plus the health-aware +20 |
| full | B* with the real price: own + seen + told + map |
| own+seen | real price, w_t = 0, no map |
| own | real price, w_s = w_t = 0, no map |
| oracle | real price, true rates |
| L-mult-x | full, but with multipliers learned from **exploration** training data (below) |

All use CTS and the two-source rule, as B* does.

## Exploration (training data only)
The training behaviour policy (none or coded at random, worlds 0–399) now, with p 0.3 per trip, sets armed, gear and group-intent each to a random bit. L-mult is refitted exactly as in X27.

**Recovery target:** armed ×0.5 for wolf, bear, hyena and drifter, and gear ×0.15 for cold and heat, each within ±30%.

## Rules
- **"Better":** the output-difference CI lies above 0, and the guardrails pass.
- **Value of information:** reported as the ladder own → own+seen → full → oracle, with paired output-difference CIs for each step.
- **L-mult-x matches full** if the output-difference CI lies within ±5% of full's output.

## Predictions (credence)
1. full beats coded on output, with the guardrails passing (0.65). full beats B*-old on output (0.6).
2. The real price gives fewer deaths than B*-old (0.6).
3. Information has value under the real price: oracle > full beyond the CI (0.6), and full ≥ own (0.5). The X27 null is expected to shrink but may not reverse.
4. With exploration, L-mult recovers armed and gear within ±30% for all six cells (0.7).
5. L-mult-x matches full within ±5% (0.6).

## Deviations
Logged here, labelled post hoc.

- No deviations. The runner reuses x27_run.py's trip-log and L-mult fitting code unchanged, apart from the exploration flag.
