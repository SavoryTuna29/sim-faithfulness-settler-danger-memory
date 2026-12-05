# PREREG X26: the risk module retargeted to places, trips and threats (proxy village v2)
Registered 2026-11-30, after X25 finished and before any X26 run. This follows the lead's course correction from the human director: food barely harms settlers in Vintage Story, so the module's main use is trips and threats. Mushrooms stay as a minor food case. Offline only, with no mod contact. **Simulation; assumed rates.** The rates below are guesses ordered by the deaths catalogue (DEATHS_REPORT.md: starvation, then predators and falls), and will be re-fitted when the read-only log question (`food/DRAFT_QUESTION_TO_MOD.md`, not sent) is answered.

## Proxy village v2 (`food/x26_sim.py`, built on x24_sim)
- **Village:** 8 settlers, 12 days, 2 trips per settler-day (morning, evening), 12 regions.
- **Biomes:** each region has one: forest ×3, plain ×2, savanna ×2, mountain ×2, river ×2, cave mouth ×1, with a per-world random yield of 0.8–1.6.
- **Harm sources.** Each trip has a per-trip harm probability per source. This is the ground truth; settlers never see it.

  | source | base rate per trip | where | modified by |
  |---|---|---|---|
  | **predator** | wolf 0.04 (forest); bear 0.03 (forest, mountain); hyena 0.05 (savanna). Each world rescales each region by ×U(0, 2.5), so some forests are wolf-heavy and some are quiet. | as listed | night ×3; group ×0.35; armed ×0.5 |
  | **drifter** | 0.12 at the cave mouth; 0.01 elsewhere | cave mouth mostly | night ×4 on the surface; temporal storm ×5; armed ×0.5; group ×0.6 |
  | **temporal storm** | 0.15 if out during a storm | anywhere outside | storms come every 4–6 days, last one trip slot, and are forecast one slot ahead to anyone who checks |
  | **exposure** | cold 0.10 (mountain); heat 0.10 (savanna); river ×0 | mountain, savanna | gear ×0.15; group no effect; night ×1.5 (cold) |
  | **fall** | 0.06 (mountain); 0.01 elsewhere | mountain | night ×2.5 |
  | **drowning** | 0.04 (river) | river | night ×2 |
  | **mushroom** (minor food case) | one toxic mushroom type at a 0.7 sickness rate, offered at 1 meal in 6 | meals | as in X24 |

- **Responses, a bundle chosen per trip.** Each has a cost:

  | response | cost |
  |---|---|
  | go by day (morning slot) | the evening slot is lost: yield ×0 for that slot |
  | go in a group | yield ×0.75 each; needs another settler choosing the same region and slot |
  | go armed | yield ×0.9 |
  | take gear | yield ×0.85 |
  | avoid | pick another region, or stay home (yield 0) |

  So a trip is a choice of (region, armed, gear, group-intent), and the evening slot is either used or skipped.
- **Harm:** health −0.3 per harm event, +0.1 per day; death at 0. Harm events are observed with their cause, so a settler knows "a wolf attacked me", the same as in-game messages. Co-present settlers see it (p 0.8). Gossip is as in X24: 25% unreliable tellers, who name a random region and cause with p 0.4.

## The module (outputs)
Per settler, per (region, cause), the estimated per-trip base rate with a confidence. The trip-level risk for a bundle is the sum over causes of base × context multiplier. The multipliers (night, group, armed, gear, storm) are **known to the coded rules and to bayes**, as they are designer knowledge. **Learned** must learn them: its inputs include the context bits, plus the evidence split by context.

**Decision rule:** maximise yield × bundle cost − λ·risk, with λ = 2.5 (a harm costs about 2.5 trips of yield). Vetoes and the confidence fallback are as in X24.

## Arms (same worlds, paired)
- **none:** the highest-yield region; no responses; goes out in both slots.
- **coded:** the DEATHS_REPORT rules as an expert system:
  - the dusk rule: no evening trip if health < 0.5, and never during a forecast storm;
  - the buddy rule: after a predator incident anywhere in the village today, go in a group or not at all;
  - always armed at the cave mouth;
  - gear on mountain and savanna trips;
  - the X14 map: avoid a region with ≥ 2 incidents.
- **learned:** an MLP per (region, cause) evidence, plus context → per-trip harm probability. It's trained on 400 training worlds (behaviour: none or coded, at random), with the **true per-trip harm probability as the regression target** (cross-entropy on soft labels).
- **noobs:** the same, with seen, told and map inputs set to zero.
- **bayes:** a Beta-Binomial per (region, cause) on the base rate, with the known multipliers dividing exposure (each trip contributes its multiplier as exposure). Its structure comes from X25 Part 1, re-tuned on training worlds 0–99.
- **Individuality and region fix:** the X25 picks, applied to the X26 engine winner. The X25 picks, filled in after X25 and before any X26 run:
  - the engine: bayes is preferred, but both bayes and learned are X26 arms anyway;
  - temperament: I-CTS;
  - region fix: R-reevid with the personal cap min(0.49, 0.95/λ_i), from X25b (post hoc).
  - X26 runs I-CTS + R-reevid on both engines.
  - Caution adds a preference for responses: λ_i = 1 + 3c.
  - Trust scales gossip; self-reliance scales what it saw.

## Metrics (per world; paired bootstrap over 300 test worlds, seeds 20000–20299)
- **Primary:** harm events per settler-hour.
- **Guardrails vs coded:**
  - deaths CI not above 0;
  - yield per settler-hour ratio CI not below 0.9;
  - hungry share is not modelled in v2: trips drive yield, and yield is the guardrail.
- **Secondary:**
  - deaths by cause;
  - the response profile (share of trips armed, in a group, with gear, by day, or skipped);
  - false aversion: avoiding a safe (region, slot) whose true risk < 0.02;
  - individuality: the Jaccard distance of avoid-sets plus the response profile (L1 between settlers);
  - learning speed for a dangerous region.
- **Win rules:** as in X24 for learned vs coded. As in X25 Part 1, with the 10% margin, for bayes vs learned. As in X25 Part 2 for the individuality target (harm ≤ 1.10× the engine winner, individuality ≥ coded).

## Predictions (credence)
1. Learned or bayes < coded on harm, with yield within 10% (0.65). The coded rules are blanket: gear and arms always, the dusk rule. They pay yield where it isn't needed, and miss region-specific threats, such as a quiet forest vs a wolf forest.
2. Bayes within 10% of learned (0.6). The multipliers are given to bayes as known structure, while learned has to learn them.
3. Observation adds beyond its CI (learned < noobs) (0.75).
4. The coded rules beat none by more than 40% on harm (0.7). This is a sanity check that the expert rules matter.
5. Deaths by cause: the biggest drop vs coded is in predator and drifter deaths, via context-specific responses (0.55).

## Deviations
Logged here, labelled post hoc.

**Spec decisions made while building, before any X26 run (not post hoc):**
- **Mushrooms omitted from v2.** X24/X25 already cover the food case fully, and leaving them out keeps the trip study clean.
- **Time:** one slot = 12 h, so "per settler-hour" = per (alive settler-slot × 12). Evening-slot trips get the night multipliers.
- **No coded fallback below confidence in X26.** With little evidence, both learned and bayes fall back to their priors (biome × cause), which already plays that role. The veto is at a trip risk ≥ 0.9.
- **R-reevid in X26:** harm evidence for a (region, cause) with fewer than 2 independent sources, and map < 2, counts at weight 0.5.
- **Group:** decided in a random settler order. A group trip is realised (yield ×0.75, the group multipliers apply) only if ≥ 2 settlers intend a group at the same region and slot. Otherwise the settler goes alone with no cost. The risk estimate assumes the group is realised.
- **Bayes risk:** Σ_cause (posterior mean + κ·sd) × the known multiplier, with κ ∈ {0, 0.5, 1} added to the tuning grid. Its priors per (biome, cause) are the generator's expected base rates, i.e. designer game knowledge. Learned gets the biome one-hot.
- **Individuality:** reported as (a) the Jaccard distance of avoid-sets (region daytime risk × λ_i ≥ 0.5, or the coded map rule), (b) the mean L1 distance of response profiles (shares armed, gear, group, evening trips, home), and their mean. The target uses the mean.
- **Learning speed:** dropped. Too fiddly to define per cause, and not needed for the decisions.
- **The harsh-gossip setting** isn't run in X26, because X24/X25 showed it changes little.

**POST HOC, X26b (after seeing X26):**
- **(1) A health-aware harm cost:** λ + 20 when health ≤ the harm size, i.e. one more harm would kill. Added because the deaths guardrail failed, and the coded dusk rule is health-aware where the engines weren't.
- **(2) A learned evidence-ablation diagnostic:** learned with every evidence input zeroed.

The registered arms are unaffected: the X26 numbers come from the registered run.
