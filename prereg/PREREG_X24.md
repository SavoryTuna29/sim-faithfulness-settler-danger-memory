# PREREG X24: the learned food/danger module vs the coded rules, offline in a proxy village
Registered 2026-11-30, before any run. VS learned-AI track, Track B (LEARNED_BRAIN_TRACK_B.md, module 1). Offline only: no mod edits, no in-game soaks. **Simulation; assumed rates.**

## Proxy village (x24_sim.py)
- **Village:** 8 settlers, 10 days, hourly clock. Meals at 7, 12 and 19 h. One forage trip per settler per day at 10 h. Gossip at 20 h.
- **Foods:**
  - **Staples (bread, porridge):** offered at a meal only with p 0.5 each, because the store is limited. Each staple batch spoils with p 0.04/day, and a spoiled batch sickens each eater that day with p 0.5. This is the confounder.
  - **6 novel types** (berries ×2, mushrooms ×2, raw meat, fish): 2–3 are offered per meal.
  - **Toxic types:** per world, 2 novel types are drawn as toxic. Mushrooms are 3× as likely to be drawn, raw meat 2×. A toxic type sickens with p 0.7, a safe one with p 0.02.
  - **Taste values:** novel 1.2, staple 1.0.
- **Sickness:** the delay from the culprit is lognormal (median 8 h, σ 0.7). Unrelated illness strikes at 0.03 per settler-day.
- **Regions:** 10 regions per world. 2 are dangerous: an incident with p 0.2 per visit, against 0.01 elsewhere. Dangerous regions yield 1.5 against 1.0, so avoiding them costs work.
- **Health and hunger:**
  - Health: −0.25 per sickness, −0.35 per incident, +0.1 per day; death at 0.
  - Fullness: −0.12 per meal slot, +0.35 per meal eaten. At fullness 0, health −0.05 per slot.
- **Observing others:**
  - A co-diner is present at another settler's meal with p 0.5 and sees what they eat. They see that settler's sickness with p 0.6.
  - Settlers in the same region on the same day see each other's visits, and each other's incidents with p 0.8.
- **Gossip:** at 20 h, each settler tells the village about its sicknesses that day, naming its most-likely food, and about any incident (which region).
  - 25% of settlers are unreliable: with p 0.4 they name a random food or region instead.
  - A listener estimates a teller's reliability as (agree + 1)/(checked + 2), over the claims it could check against what it saw itself. The default is 0.75.

## Arms (same worlds, same random streams per world)
- **none:** no avoidance at all. This is the current-mod reference.
- **coded:** for food, taste aversion: after its own sickness, the settler taboos the most recent novel food it ate within 24 h. For regions, the X14-style village incident map: avoid a region with ≥ 2 incidents logged anywhere in the village.
- **learned:** two small MLPs.
  - **Food model inputs (12):**
    - own eats; own blame share; own clean eats;
    - seen eats; seen blame share; seen clean eats;
    - told blame (weighted by reliability); told count;
    - category prior; days elapsed; whether it's a staple; total sicknesses.
  - **Region model inputs (8):** own visits; own incidents; seen visits; seen incidents; told incidents (weighted); the village map count; the prior; days elapsed.
  - **Output:** P(this type or region is harmful).
  - **Confidence:** n_eff/(n_eff + 3), where n_eff = own + seen + told × reliability.
  - **Decision rule:**
    - Below confidence 0.2, the coded rule runs unchanged.
    - Otherwise, utility = value − 2·P. A food or region is vetoed at P ≥ 0.9 with confidence ≥ 0.5.
    - A meal is skipped if every option is vetoed, or if the best utility is ≤ 0.
- **learned-noobs:** the same architecture retrained with the seen, told and map inputs set to zero, so it learns only from its own experience.
- **Shared by all arms:** softmax choice over utility at temperature 0.3, for exploration.

## Training
- **Worlds:** 400 training worlds (seeds 0–399), with the behaviour policy chosen uniformly from none or coded.
- **Snapshots:** taken at every decision, each labelled with the ground truth (is the type or region harmful).
- **Selection:** early stopping on 100 validation worlds (seeds 400–499).
- **Testing:** 300 worlds (seeds 10000–10299) per arm, in **two world settings:**
  - **base:** as above;
  - **harsh gossip** (secondary): 50% of settlers unreliable.

## Metrics (per world, then averaged; paired seed bootstrap over worlds, 2000 resamples)
- **Primary:** harm events per settler-hour (food sicknesses caused by food + region incidents).
- **Secondary:**
  - false aversion: the share of truly-safe types and regions a settler holds as taboo or vetoed, averaged over settler-days;
  - learning speed: hours from the village's first sickness from a toxic type to the moment half the living settlers avoid it, censored at the end;
  - individuality: the mean pairwise Jaccard distance between settlers' avoid-sets at day 10;
  - harm-weighted exposure: eats of toxic types per settler-hour;
  - model AUC and Brier score on test snapshots.
- **Guardrails, learned vs coded (paired difference CIs):**
  - deaths: fail if the CI of (learned − coded) lies entirely above 0;
  - hungry share (meal slots with fullness < 0.3): fail if the CI lies entirely above 0;
  - work (yield per settler-hour): fail if the CI of the ratio lies entirely below 0.9;
  - cost per call: numpy forward pass, reported; the C# budget of ≤ 1 ms is checked in the sketch, not here.
- **Win rule:**
  - learned wins if the CI of (learned − coded) on the primary lies entirely below 0 and every guardrail passes. Otherwise the coded rule stays.
  - Social learning "adds something" if the CI of (learned − learned-noobs) on the primary lies entirely below 0.

## Predictions (credence)
1. learned < coded on the primary, beyond its CI, in base (0.7).
2. learned < learned-noobs on the primary, beyond its CI (0.75). Watching others is where most of the gain comes from.
3. False aversion: learned < coded (0.6). Taste aversion taboos innocent foods after unrelated illness and spoiled staples, as in X5.
4. Under harsh gossip, the gap between learned and learned-noobs shrinks, but stays below 0 (0.55).
5. Individuality: coded > learned (0.6). Shared gossip makes learned settlers agree more, while taste aversion is purely personal.
6. Guardrails pass for learned (0.7). The main risk is work: avoiding the high-yield dangerous regions costs work.

## Deviations
Any change after the first test run is logged here with its reason, and labelled post hoc.
- **Pilot:** 40/10/20 worlds, run first. The code was unchanged before the main run.
- **No-observation arm:** its inputs are the own-only feature vector, with seen, told and map set to zero, and total_sick counting its own sicknesses only. Its region fallback below confidence 0.2 is no avoidance, not the village map, because the map is others' information. This was decided before the main run.
- **POST HOC, X24b, added after seeing the main result:** a `coded_social` arm. This is a hand threshold rule on the same told and seen inputs, tuned on training worlds 0–99, in two versions:
  - (a) tuned against work and deaths only;
  - (b) with a "starving overrides taboos" rule, tuned with the hunger limit as well.

  The registered arms are unaffected. Re-running learned from the exported JSON reproduces x24 exactly.
