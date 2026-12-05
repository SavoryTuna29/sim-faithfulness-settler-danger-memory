# Checking the simulator against the game: a learned settler danger memory that shrank under audit

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, data and code)
**Version:** v1, 2026-12-05

> **Provenance.** AI-generated: written by Claude agents under human direction. Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used. Sixteen preregistered simulation studies (X24–X34 and X36–X40; internally logged), post hoc analyses labelled Exploratory, and a read-only audit of the game mod's code. Red-teamed by a separate red team (another instance of the same model). Not peer-reviewed. Result numbers are rendered by script from the released result files, except a few counts stated in words, listed in Section 11 (`paper/trace.md`).

**Status labels.** *Confirmatory*: a preregistered primary analysis run as written. *Exploratory*: not preregistered, or added after results were seen.

**Simulation; assumed rates.** Unless a sentence says otherwise, every result comes from a fast proxy simulator whose harm rates, storm schedule and yields are our assumptions, not fitted to the game.

## Abstract

- **Goal.** We wanted the AI settlers of a Vintage Story colony mod to act as individuals who use their environment sensibly. We tested learned components against hand-coded rules, one module at a time, in a proxy simulator. Each study was preregistered, run once on its test seeds (fresh from X28c on; X25, X27 and X28 reused earlier blocks), and analysed with paired bootstrap confidence intervals.
- **Early line (X24–X32).** Against a hand-coded baseline that we had *reconstructed* rather than read from the mod, a per-settler Beta-Binomial "danger counter" usually did better on harm or output, though several registered primaries failed. An end-to-end MLP failed on trips (X26). Learned parts inside the counter only matched it (X27–X28). MAP-Elites individuality failed, and its elite village died more over long games, consistent with a search that saw only short games (X29). A "go by day" planner failed (X31). Gossip that carries whole trips, not bare harms, turned gossip from harmful to slightly helpful (X32).
- **The large effect.** With the baseline swapped for the mod's real rules, read from its code (X33–X34), the combined candidate died 8 times against 360 over 60 days in 300 villages, with +9.1% output at 12 days and +18.3% at 60 days.
- **The audit.** The simulator lacked the mod's own protections (flee, fight, armour, healing, path safety). In a post hoc sensitivity sweep that added them at assumed strengths, the gain shrank to +1.0% (12 days) and +2.7% (60 days) with moderate protection, and to -1.3% and +0.9% with strong protection. A red team found that oracle priors flattered the candidate and that health-aware pricing, not memory, gave most of the death cut. In the game, 85 MB of play logs held 1 death record (exposure unknown), and three short soaks with a scripted settler mind and no player online had no deaths.
- **What shipped.** According to the mod's maintainers: a storm rule, a hurt-dusk rule and a response-taste nudge (ported from our X30 sketch), and "day jobs wait for morning" (X36: -39.3% harms for the mod's real rules, post hoc moderate world, 60 days). A cheap last-3-harms memory gives visible avoidance but failed its output bar (X39).
- **Cause-aware memory (X40).** Forgetting a harm at a rate set by its cause (spawn, resident animal, terrain) cut long-run wrongly avoided places from 0.062 to 0.006 at level output (own experience). The registered arm with gossip failed its output bar. The dynamics are assumed.
- **Lesson.** Check the baseline and the simulator's protective mechanisms against the real system before believing a large effect from learned safety.

## 1 Introduction

Players of colony-simulation games often want computer-controlled settlers to feel like individuals. A settler that avoids the wood where a wolf mauled it reads as alive; one that walks into the same danger every day reads as a script. This paper reports a research line that tried to give settlers that behaviour in a Vintage Story colony mod. All our work was offline, in small Python simulators; we only read the mod's code. A separate mod-side workstream, not this study, ported some of our recommended rules into the mod (Section 2.1).

We took one decision module at a time and compared a learned or adaptive component against hand-coded rules, each comparison preregistered, run once and judged against a fixed primary criterion. For nine studies (X24–X32) the danger counter usually beat our reconstruction of hand-coded rules on harm or output, although X26, X27, X29, X30 and X31 failed their registered primaries. Against the mod's *actual* rules the effect became very large: an order of magnitude fewer deaths, +9.1% output at 12 days and +18.3% at 60 days.

The mod, however, already protects settlers in ways the simulator did not model: they flee or fight, wear armour, bandage wounds, and path around drops and water. With those protections represented, even roughly, the counter's advantage shrank to a few percent, or vanished. The real-game evidence is too thin to place the game among the protected worlds, but hard to reconcile with the unprotected one. The learned memory did not ship; cheap coded rules did, according to the mod's maintainers. Those rules were not contradicted by the same checks, but were not audited as hard as the counter (Section 8).

**Contributions.** (1) A complete report of fifteen preregistered studies, including every failed primary (Table 1). (2) A faithfulness audit tracing a large simulated gain to a weak baseline and a world without the real system's protections. (3) A red-team decomposition of the remaining gain. (4) The cheap coded rules that came out of the line.

## 2 Setting and simulator

### 2.1 The game and the mod

Vintage Story is a survival game with predators, temporal storms that bring hostile "drifters", cold and heat, falls and drowning. The colony mod adds settlers with hand-written C# decision logic.

**Before X24** the mod already had: reflexes (flee or fight, and a short-lived danger spot avoided for 240 s within 14 blocks); armour and healing behaviours; safety costs in pathfinding; a night rule that keeps settlers without food at home after dark; and nearest-first resource targeting. It had no lasting memory of where harm happened.

**Ported later**, by a separate mod-side workstream, according to the mod's maintainers: the trip storm rule, the hurt-at-dusk trip rule and the response-taste nudge were ported from X30's sketch after X30 and before X33, so X33's `real` arm already includes X30-derived rules. The day-jobs rule was ported after X36. No mod code is released here, so this cannot be verified from this repository; day jobs have not been tested in-game.

### 2.2 The proxy simulators

All simulators are in `sim/`. Each adds off-by-default hooks to the previous one and was checked to reproduce it on a reference seed with the hooks off.

**Food village (X24–X25).** Eight settlers, 10 days; six novel food types (two toxic) and 10 regions (two dangerous); delayed sickness; settlers see co-diners and gossip each evening, and 25% of tellers are unreliable.

**Trip village (X26 onward).** Eight settlers, 12 days (later also 60), two trip slots per day (morning, evening), 12 regions in six biomes. Each trip risks harm from nine causes (wolves, bears, hyenas, drifters, storms, cold, heat, falls, drowning), each with a base rate and context multipliers (night, storm, armed, gear, group). Settlers choose a region and a response bundle, or stay home. A harm costs 0.3 health; health recovers 0.1 per day; death is at 0. From X28 a harmed settler rests for one slot.

**Rates are assumptions.** Base rates (for example wolves 0.04 per forest trip, storms every 4–6 days) came from a qualitative catalogue of how settlers die in the mod, never fitted to game data.

### 2.3 Outcome measures

- **Harm per settler-hour** (X24–X27).
- **Village output per world** (X28 on): total trip yield, so deaths and rest slots reduce it. From X31 a "home work" value h can be credited for slots at home.
- **Deaths**: per world (paired CI) and raw totals over 300 worlds.
- **False aversion**, defined per study: in X24–X25, the share of truly safe food types and regions held as taboo or vetoed; in X26–X28, avoiding a safe (region, slot) whose true risk is below 0.02; from X32 (including X34 and X37), the share of safe places avoided, measured with a threshold on the settler's estimate, not with its decision rule. The last is a proxy (Section 6.3) yet a confirmatory criterion in X34 and X37. The `real` arm has no place memory, so it scores 0 by construction.
- **Individuality**: Jaccard distance between avoid-sets, L1 distance between response profiles, and their mean.

## 3 Methods

**Preregistration.** Each study had a registration file (`prereg/PREREG_*.md`) written before any test run, fixing arms, seeds, primary criterion, guardrails and predictions with credences. Changes after seeing results are labelled POST HOC and never replace registered numbers. The registrations are internal logs, not public-registry entries; we release them unchanged.

**Seeds.** Training and tuning used seeds 0–999. Each registration got a 300-seed test block, run once. X24 used 10000–10299 and X25 reused it. X26 used 20000–20299 and X27 and X28 reused it, so they were designed after that block had produced results in X26; the X28 reference arm (own+seen) was chosen on it before X29 and X30 built on it, and X28c re-tested it on fresh seeds. From X28c on, every registration used a new block (X28c 30000, X29 40000, X30 50000, X31 60000, X32 70000, X33–X34 80000, X35 90000, X35b 91000, X36 100000, X37–X39 110000). X33–X34 share a block, as do X37–X39.

**Statistics.** Arms run on the same worlds with the same random streams, so comparisons are paired by world: mean difference and 95% percentile bootstrap CI over worlds (2,000 resamples). "CI above 0" means the lower bound is above 0. No correction for multiple comparisons.

**Arms.**
- **none**: no avoidance.
- **coded** (X24–X32): our *reconstruction* of hand rules: a dusk rule (no evening trip below 0.5 health, none in a forecast storm), a buddy rule after a predator incident, always armed at the cave, gear on mountain and savanna trips, and a village incident map.
- **real** (X33 on): the mod's trip rules as read from its code: storm rule, hurt-dusk rule and a chance-based taste nudge (all X30-derived, Section 2.1). The 240 s reflex was *not* modelled, being far shorter than a slot, so the arm has no place memory.
- **learned**: small MLPs (X24, X26) or learned parts inside the counter (X27–X28).
- **bayes / B\***: a per-settler Beta-Binomial counter per (place, cause); the decision rule maximises yield minus a harm price times risk.
- **own+seen**: the counter using only own trips and what the settler saw, with a real-cost harm price (X28); the reference counter.
- **candidate** (X34): own+seen plus personality-scaled caution, a two-source rule before avoiding a place, trip gossip, the storm and dusk rules, and a response taste.

**Table 1** lists every registered primary and every other registered rule or prediction we refer to, then the post hoc analyses. "Reused" marks a test block already used by an earlier study. Status: C = Confirmatory, E = Exploratory.

**Table 1. Registered outcomes of the fifteen studies, and the post hoc analyses.**

| study | criterion (as registered) | outcome | seeds | status |
|---|---|---|---|---|
| X24 | learned MLP vs coded: harm CI below 0, guardrails pass | **Pass** | new | C |
| X24 | social learning adds: learned vs no-observation, CI below 0 | **Pass** | new | C |
| X24b | tuned hand rule, same social inputs | learned still lower harm | X24 | E |
| X25 P1 | counter within 10% of learned, guardrails pass | **Pass**: prefer bayes | reused | C |
| X25 P2 | harm ≤1.10× learned and individuality ≥ coded | **Fail** | reused | C |
| X25 P3 | false region aversion ≤0.005 at ≤1.05× harm | **Pass** | reused | C |
| X25 final | untuned combination, guardrails vs coded | **Fail** (hunger) | reused | C |
| X25b | personal cap on two-source rule | individuality ≥ coded, harm 1.125×: P2 not met; hunger fails | reused | E |
| X26 | trips, learned / bayes vs coded: harm CI below 0, guardrails | **Fail** both (deaths guardrail) | new | C |
| X26 | bayes vs learned (X25 P1 rule) | **Pass**: prefer bayes | new | C |
| X26 | individuality target (X25 P2 rule) | **Met**, trivially (coded 0.032) | new | C |
| X26 | observation adds: CI below 0 | **Fail** | new | C |
| X26b | health-aware price; evidence ablation | bayes + health-aware passes all guardrails | X26 | E |
| X27 | learned parts vs B\*: beat (CI below 0) or match (±10%) | **none beats**; two match, two worse | reused | C |
| X27 | observation helps: (own − full) CI above 0 | **Fail** | reused | C |
| X27b | oracle rates in B\*'s decision rule | more harm | reused | E |
| X28 | full counter vs coded: output CI above 0, guardrails | **Pass** | reused | C |
| X28 | prediction (0.6): full beats B\*-old | **wrong** | reused | C |
| X28 | all six response effects within ±30% | **Fail** (five of six) | reused | C |
| X28 | learned multipliers within ±5% of full | **Pass** | reused | C |
| X28c | fresh seeds, 12 and 60 days | gains hold; storms walked into | new | E |
| X29 | MAP-Elites: output > coded, deaths ≤, individuality ≥ random | **Fail** (individuality) | new | C |
| X29b | elite vs homogeneous deaths | elites die more at 60 days | X29 | E |
| X30 | storm/dusk rules + style: 12-day output ≥ −3% of own+seen | **Fail**; deaths, storms, profile pass | new | C |
| X31 | planner: output CI above 0; deaths ≤; evening share −0.05 | **Fail** (1, 3); deaths pass | new | C |
| X31 | secondary: storm cost < 2.5% at 12 days | **Pass** | new | C |
| X32 | trip gossip beats old gossip and own+seen (12 days) | **Pass** | new | C |
| X33 | descriptive; prediction 4: real dies less than reconstruction | prediction 4 **wrong** | new | C (descriptive) |
| X34 | candidate vs real: 12-day output CI above 0; deaths; false aversion ≤0.10 | **Pass** | X33's | C |
| X35 | protection sensitivity sweep | gain shrinks or reverses; source of the "moderate" world | new | E |
| X35b | red-team checks | oracle priors, health pricing inflate the gain | new | E |
| Soaks | in-game storm-rule cost | not detectable; no deaths | in-game | E |
| X36 | day jobs: 60-day output CI not below 0, harms CI below 0 | **Pass**, both bases (primary world: moderate, post hoc from X35; also as-X34) | new | C |
| X37 | trip gossip with day jobs: output ≥ 0, lower false aversion (proxy), deaths ≤ | **Pass** | new | C |
| X37 side | counter + day jobs vs shipped bundle | -3.2% output | X37's | E |
| X38 | owl exemption restores ≥ half the lost signal | **Moot**: no signal lost | X37's | C |
| X39 | memo3: visibility ≥ +0.10; output CI not below 0; harms not up | **Fail** (output) | X37's | C |
| X40 | cause-aware memory + gossip vs memo3: long-run false aversion lower; output CI not below 0; harms not >5% higher | **Fail** (output); aversion and harms pass | 120000 | C |

The sixteen preregistered studies are X24–X34 and X36–X40; the other rows are post hoc. X36–X40 use the "moderate" world as primary, which was chosen post hoc in X35 and is not calibrated to the game, so their verdicts depend on an assumed parameter set.

## 4 Results X24–X32 (against the reconstructed baseline)

Table 2 summarises the early studies; Appendix A gives details. None of X25–X28 was re-run against the real baseline or in protected worlds.

**Table 2. Early studies, against our reconstructed coded rules.**

| study | main result |
|---|---|
| X24 | MLP harm minus coded -0.00844 [-0.00886, -0.00807]; observation mattered |
| X25 | counter minus MLP harm 0.00023 [-0.00006, 0.00053]; individuality target failed; two-source rule fixed false taboos |
| X26 | trips: MLP harm *above* coded (0.00163 [0.00133, 0.00193]); bayes lower (-0.00196) but failed the deaths guardrail |
| X27 | no learned part beat B\*; L-mult and L-attr matched it |
| X28 | full counter vs coded output 6.2 [4.3, 8.3]; seen evidence added 2.0, gossip and map cost -6.1 |
| X28c | fresh seeds, 60 days: own+seen 44 deaths vs coded's 156, but 3512 storm harms vs 0 |
| X29 | elite individuality minus random temperaments -0.041 [-0.047, -0.036] |
| X30 | storm/dusk rules + style: -5.1% output at 12 days; 60-day deaths 50 → 5 |
| X31 | planner vs rules: -1.8 [-3.0, -0.8] output at 12 days |

**X26b (Exploratory).** With every evidence input zeroed, the MLP's harm changed by -0.00026 [-0.00052, 0.00003]: it had learned a biome-and-context prior, not a memory. The coded rules won on deaths because they keep a hurt settler home. With a health-aware harm price (a large extra cost when one more harm would kill), bayes kept its harm cut (-0.00224 [-0.00248, -0.00200]), matched coded on deaths (-0.003 [-0.043, 0.037]) and kept a yield ratio of 1.080. Learned components, we concluded, should sit inside a structured estimator.

**X27b (Exploratory).** B\*'s priors and multipliers were the generator's own values. Feeding its decision rule the *true* rates raised harm by 0.00255 [0.00228, 0.00282], and deaths per world from 0.08 to 0.26: better information was spent on going out more, because the price undervalued harm. The binding constraint was the price, so X28 priced each harm at its real cost (a lost rest slot plus remaining output times the chance of dying).

**X29b (Exploratory).** Over 60 days the MAP-Elites village died 58 times against 34 for the homogeneous counter (0.080 [0.013, 0.147] per world). The search used 12-day games where coded had 0.00 deaths, so its feasibility limit (deaths ≤ coded + 0.05 per world) admitted genomes with about twice the base death rate. Per settler, deaths followed low caution more than low health genes (health–deaths correlation -0.12; `notes/X29_RESULTS.md`). The extra deaths are consistent with, not shown to be caused by, the short evaluation horizon.

**X32 (Confirmatory): gossip that carries trips helps slightly.** X28's gossip passed on bare harms, so it could only raise risk estimates. In X32 settlers tell each other about every trip, harmed or not. Trip gossip beat old gossip by 7.1 [5.6, 8.5] at 12 days and no gossip by 1.6 [0.2, 3.0]; both criteria passed. At 60 days output was level with no gossip (0.6 [-5.3, 5.9]), deaths were 51 vs 57, and false aversion was 0.031, against 0.069 without gossip and 0.241 with old gossip. Old gossip cut deaths (28) only by keeping settlers home, costing -36.8 output.

## 5 The real baseline and the combined candidate (X33–X34)

**X33 (Confirmatory, descriptive).** X33 read the mod's decision code at a pinned version and copied its trip rules into the `real` arm (Section 3). Those rules had been ported from our X30 sketch, so this arm is the mod *after* part of this work, not before it. The real code had no lasting place memory, did not arm settlers for caves, and did not gear them for mountains.

| arm (60 days, 300 villages) | output | vs real | deaths (total) | false aversion |
|---|---|---|---|---|
| real (the mod's rules) | 676.4 | — | 360 | 0.000 |
| coded (our reconstruction) | 757.7 | 81 | 136 | 0.528 |
| own+seen (X28 counter) | 843.7 | 167 | 54 | 0.069 |
| **candidate** | 800.0 | 124 | 8 | 0.037 |

The registered prediction that the real rules would die *less* than our reconstruction was wrong: in this simulator they died far more. Every earlier comparison "vs coded" had used a stronger baseline than the real mod.

**X34 (Confirmatory).** The candidate combined the counter with a real-cost price, personality-scaled caution, the two-source rule, trip gossip, the storm and dusk rules, and a response taste at 0.3. All registered criteria passed: 12-day output vs real 13.5 [11.6, 15.4] (+9.1%; 60 days 124 [115, 132], +18.3%); 60-day deaths per world -1.17 [-1.30, -1.05]; false aversion (proxy) 0.037, under the 0.10 cap.

| 60 days (registered ablations, Exploratory reading) | output | deaths | false aversion | profile L1 |
|---|---|---|---|---|
| candidate | 800.0 | 8 | 0.037 | 0.086 |
| − gossip | 803.4 | 8 | 0.078 | 0.088 |
| − taste | 806.2 | 1 | 0.029 | 0.037 |
| − rules | 834.0 | 60 | 0.034 | 0.095 |

The rules bought most of the death cut against the counter alone; gossip roughly halved wrongly avoided places; taste raised profile individuality but cost output and, in this run, deaths.

The natural conclusion at this point was "the biggest lever for the mod is a lasting per-settler danger memory", credited with most of the drop from 360 to 54 deaths. Section 6.4 shows that health pricing, not memory, drove most of the death cut, and Section 6.2 that the drop depends on an unprotected world.

## 6 Faithfulness audit (Exploratory)

### 6.1 Protections the simulator lacked

After X34 we re-read the mod's code for protections the simulator lacked: reflexes (flee or fight, shield guard, armour, arming after being hurt); healing (bandages and poultices below 70% and 50% health, food); hunting limits; path safety (drop limits, fall costs, drowning handling, safe escapes); bed at night and warmth; warnings and rescue; and nearest-first destination choice. These would protect the candidate too, so the fair test applies them to every arm. Nearest-first choice also makes our real arm's yield-softmax destinations an unlisted simplification.

### 6.2 X35: a protection sensitivity sweep

X35 (fresh seeds, post hoc) scaled creature harms by PROT (flee, fight, armour), falls and drowning by ENV (pathfinding), and added healing per slot HEAL, for all arms. The levels are free parameters we chose, not measurements. X35 is a sensitivity sweep: it shows how the result depends on protection, not where the game sits. The "moderate" world, primary in X36–X39, was picked here, post hoc.

| world | real deaths, 60 d | candidate deaths, 60 d | output vs real, 12 d | output vs real, 60 d |
|---|---|---|---|---|
| as X34 (HEAL .05, PROT 1, ENV 1) | 332 | 9 | 12.7 [10.8, 14.6] | 120 [112, 129] |
| moderate (HEAL .10, PROT .5, ENV .5) | 11 | 0 | 1.7 [0.2, 3.2] (1.0%) | 24 [19, 29] (2.7%) |
| strong (HEAL .20, PROT .25, ENV .25) | 0 | 0 | **-2.6 [-4.0, -1.2]** (-1.3%) | 8 [4, 12] (0.9%) |

Unprotected real-arm deaths differ across studies (360 in X33, 332 here, 339 in X35b, 386 in X36) because each used its own seed block.

With moderate protection the real rules lose about 11 settlers per 300 villages in 60 days, and the counter's gain falls to a few percent; with strong protection there are almost no deaths to prevent and its caution costs output over 12 days. That the counter helps in proportion to how often trips hurt is close to true by construction; the sweep's value is showing how fast the gain falls. Without taste the candidate produced more in every world, and taste's extra deaths in X34 did not reappear (as X34: 9 with taste, 10 without).

### 6.3 Separate red team

A separate red team (another instance of the same model, briefed by the lead) reviewed the simulation files without the mod's source. It found: (1) oracle priors and exact multipliers in the candidate; (2) health-aware pricing bundled with the memory; (3) a real arm that went out at any health, though the mod has wound care; (4) an output gain made entirely of harms avoided; (5) a proxy false-aversion metric; (6) nearest-first destination choice missing from the registered simplifications.

### 6.4 X35b: the red team's checks

X35b (fresh seeds, post hoc) added a hurt gate to the real arm (stay home below 0.5 health, standing in for wound care) and two candidate variants: without health pricing, and with wrong priors (×0.5) and flattened multipliers.

| world, length | real + hurt gate: deaths | candidate: output vs gated real (deaths) | no health price (deaths) | wrong priors + multipliers (deaths) |
|---|---|---|---|---|
| as X34, 12 d | 16 | 16.8 [14.8, 18.8] (3) | 16.9 (7) | 12.9 [11.0, 14.9] (5) |
| as X34, 60 d | 164 | 127.6 (8) | 129.3 (33) | 103.5 (17) |
| moderate, 12 d | 2 | 2.0 [0.6, 3.5] (1) | 2.0 (1) | 1.0 [-0.5, 2.4] (0) |
| moderate, 60 d | 17 | 26.1 [21.4, 30.5] (0) | 25.4 (1) | 12.0 [7.4, 16.5] (2) |

- **The hurt gate** roughly halved the real arm's 60-day deaths in the unprotected world (339 ungated to 164) at a small output cost, without closing the gap. In the moderate world it *raised* them (14 to 17); with so few deaths this may be noise, but the gate is no clear help there.
- **Memory vs health pricing.** Harm cuts and output gains were the same with health pricing off (60-day harms per village: real 120.5, candidate 75.5, without health pricing 75.9), but deaths rose from 8 to 33 without it. "Memory drives the harm and output gain" survives; "memory drives most of the death cut" does not.
- **Oracle priors.** With wrong priors and multipliers the 60-day gain fell from 127.6 to 103.5 unprotected, and from 26.1 to 12.0 under moderate protection, where at 12 days it was no longer distinguishable from zero.

### 6.5 Facts from the real game

**Storm frequency.** The mod's maintainers read the game's storm code (game version not pinned) and report the gap between storms, in game days, as rare 25 +/- 5, sometimes 15 +/- 5 (the default), often 7.5 +/- 2.5 and very often 4.5 +/- 1.5; the interval also shortens as storms accumulate. The public wiki describes the spacing differently: it lists a further "very rare" level, gives the default as about 10 days, and describes storms growing more frequent over time ([Temporal storm](https://wiki.vintagestory.at/Temporal_storm); [World Configuration](https://wiki.vintagestory.at/World_Configuration/en)). The sources differ. Our simulator used 4–6 days, about "very often". At the default, the storm rule's cost should be roughly 2–3× smaller than simulated, and less so late in a world. That is a scaling argument, not a run.

**Harm data.** The mod's navigation log from ordinary play (85 MB) held 1 death record. The count has no exposure denominator (play time, settler-days and number of settlers are unknown), and death records are written only when that logging is switched on. A separate log held 14 hurt-by-fall events. There was no trip harm log.

**In-game soaks.** The mod-side workstream ran a storm-cost soak: one world seed, 3 settlers, storms "often", once with the storm rule off and twice on. Settlers ran on a scripted ("mock") mind instead of the usual language-model mind. No player was online, so storm monsters never spawned and no storm harm could appear. We only scored the logs.

| run | length (s) | deaths | falls | storm holds | successful actions, first 1145 s | successful actions, first 2139 s |
|---|---|---|---|---|---|---|
| storm rule off | 3599 | 0 | 8 | — | 815 | 914 |
| storm rule on, run 1 | 1145 | 0 | 3 | 125 | 794 | — |
| storm rule on, run 2 | 2139 | 0 | 2 | 145 | 752 | 1020 |

Both storm-on runs ended early, and the scored logs show no crash line. The mod's maintainers later traced both early stops to a .NET stack-overflow crash in the game server, right after a settler's walk planning (suspected deep recursion in path planning), unrelated to the storm rule; that diagnosis is theirs and is not verifiable from the released files. Storm holds count the rule's re-checks (every 60 s), not distinct trips. In run 2 one wolf caused 49 of 50 flees.

In the first 1145 s both storm-on runs completed fewer actions than storm-off; over 2139 s run 2 completed more. **The single-seed soaks cannot detect the storm rule's cost**; they show only that no settler died and that ordinary harm was minor falls, under a scripted mind with no storm monsters.

Overall, the real-game evidence cannot place the game among X35's protected worlds or tell moderate from strong protection, but it is hard to reconcile with the as-X34 world, where the real rules lose more than one settler per village in 60 days.

## 7 What shipped and follow-ups (X36–X40)

**What shipped.** According to the mod's maintainers, its main branch now has the storm rule, the hurt-dusk rule, the response-taste nudge (a chance-based form that can only add a weapon, food or company, or put an evening trip off), and day jobs (X36), and no danger counter. These ports, by a separate mod-side workstream, are not verified in this release; day jobs are untested in-game. The storm rule shipped although its registered output criterion failed in X30; its case rests on X31's accounting and on zero simulated storm harms.

### 7.1 X36: day jobs wait for morning (Confirmatory)

In X36 a day job (hunting, far foraging or mining in forest, savanna, mountain or cave) is deferred in the evening in favour of an anytime job (fields, fishing). The primary world was "moderate", chosen post hoc in X35.

| moderate world, 60 days | output | deaths | harms / village |
|---|---|---|---|
| real | 877.0 | 6 | 87.9 |
| real + day jobs | 949.2 | 1 | 53.4 |
| counter (+rules) | 908.5 | 0 | 41.6 |
| counter + day jobs | 917.9 | 0 | 33.0 |

For the mod's real rules, day jobs changed output by 72.2 [67.7, 76.6] and harms by -34.5 [-36.0, -33.1] per village (-39.3%); for the counter, output 9.4 [5.9, 12.9] and harms -8.5 [-9.5, -7.6]. Both passed. In the as-X34 sensitivity world both also passed (real: output 171.5, harms -34.1; deaths 386 to 72). The output gain is an upper bound: simulated yield is interchangeable, while in the game the deferred job's product arrives later. The harm cut is the more trustworthy part, within the assumed rates.

### 7.2 X37: trip gossip still helps the counter (Confirmatory)

With day jobs, adding trip gossip to the counter changed 60-day output by 0.0 [-2.9, 3.0] and false aversion (proxy) by -0.043 [-0.053, -0.033], with 0 and 0 deaths. The criterion passed.

A side finding (Exploratory): in the moderate world the shipped bundle (real rules plus day jobs) out-produced the counter with day jobs, 945.9 vs 915.4 (-3.2% for the counter), while the counter had -35.9% harms (33.4 vs 52.1 per village). In this simulated world, once day jobs exist, the counter is a safety and "feel" feature, not an output feature.

### 7.3 X38: day jobs do not flatten night owls (Confirmatory; criterion moot)

The "owl signal" (correlation between evening taste and evening trip share) rose slightly with day jobs (0.023 [0.003, 0.044]), so the owl-exemption criterion was moot. The exemption added 3.4 harms per village and cost output; we recommend against it.

### 7.4 X39: a cheap memory as "visible learning" (Confirmatory; failed on output)

"memo3" keeps each settler's last 3 harm days per place and lowers a place's yield score by 0.4 per recent harm: own harms only, about ten lines of code. Visibility is the chance that none of the next 4 trips return to a place after a harm there, minus the same chance after an unharmed trip. memo3 raised it by 0.24 [0.23, 0.25] and changed harms by -0.92 [-1.81, -0.01], but 60-day output by -5.5 [-7.9, -2.8] (-0.6%), failing the output criterion. In the as-X34 world, 60-day deaths fell from 79 to 62.

### 7.5 X40: a cause-aware danger memory (Confirmatory; failed on output)
The human director proposed that a harm from a passing spawn should not make a place taboo, while a resident animal justifies avoidance only while it is there, and terrain dangers last. X40 (fresh seeds 120000–120299, moderate world) added **assumed** dynamics common to every arm: resident predators come and go (mean stay 10 days), drifter bursts last a day, terrain is static. Each harm event carries a cause class with its own memory lifetime (terrain 20 days, transient 1 day, resident 5 days, with quiet trips decaying resident memory), and a place's score is the decayed sum. Over 60 days, the own-experience version cut long-run wrongly avoided places from 0.062 (memo3) to 0.006, with output 1.8 [-0.8, 4.4] against memo3. The registered primary arm added cause-carrying gossip: false aversion -0.032 and harms -3.0 [-3.9, -2.1] passed, but output -7.4 [-10.6, -4.1] failed. A lifetime sweep gave the same direction. The full counter, by its own threshold rule (not directly comparable), avoided 0.34 of currently safe places under these dynamics. Facts later supplied by the mod's maintainers (game asset configurations) qualify the design: wolves, bears and drifters despawn within minutes when no *player* is near and have no dens or territory, so in the game a creature encounter should be remembered only briefly and the lasting danger is terrain and darkness; the sweep's short-lifetime setting kept the direction.

## 8 Discussion and lessons

**An asymmetric audit.** We went looking for flaws in the component that won, not in the rules. The counter faced three protection levels, oracle-prior checks and a red team. The rules did not: X36's primary test ran in one post hoc world, the soaks could not detect the storm rule's cost, and day jobs' output gain is an upper bound. Both were judged in the same unvalidated simulator. The fair summary is that the cheap rules were not contradicted by the same checks, not that they were shown to work in the game.

We draw six lessons from one simulator and one mod; for other colony games they are hypotheses, not findings.

**(a) Check the baseline against the real system's code before believing a large effect.** For nine studies we compared against a reconstruction that was stronger than the real rules in some ways (an incident map, arming at caves). Weak baselines are a known source of illusory progress (Armstrong et al., 2009; Melis et al., 2018; Lipton and Steinhardt, 2018).

**(b) In our setting, a simulator without the target's protective mechanisms inflated the value of learned safety.** Without flee, fight, armour, healing or path safety, deaths were common and a memory that avoided them looked transformative; with moderate protection the gain fell to a few percent. This is the reality gap of evolutionary robotics (Jakobi et al., 1995; Jakobi, 1997; Koos et al., 2013): a policy can look good by exploiting what the simulator lacks (Lehman et al., 2020). Sweeping the unmodelled factor, as domain randomisation does (Tobin et al., 2017; Peng et al., 2018), was cheap and decisive.

**(c) Oracle priors flatter the learner.** Designer knowledge in a simulator is the simulator's truth; with wrong priors the gain shrank noticeably.

**(d) Short training horizons can be death-blind.** MAP-Elites (Mouret and Clune, 2015) evaluated genomes on 12-day games where deaths were near zero, and its feasibility constraint could not separate a safe genome from one with twice the death rate. Quality-diversity search needs evaluation at the horizon where the costly outcome shows up, or a constraint with real statistical power.

**(e) In our simulated protected worlds, cheap rules matched or beat the learned module.** A day-jobs rule changed the mod's real rules' harms by -39.3% with no simulated output loss, while the full counter cut harms further but cost output (-3.2% against the shipped bundle). "No output loss" relies on fungible yield and is an upper bound. When the thing to be learned is rare, a learner has little evidence and little to gain.

**(f) "Visible learning" is a different objective from output.** memo3 delivers visible avoidance cheaply but costs a little output; the counter never had a criterion for what players would see. Decide what a module is for before choosing its success measure.

**What preregistration did and did not do.** It made every failure visible and stopped us re-running until a criterion passed (Nosek et al., 2018), but did not guard against a wrong world: every confirmatory result is valid only for the simulator as specified, and only a check against the real system found the error (Windrum et al., 2007; Sargent, 2013).

**Positive results** that survived the checks we applied, all inside the simulator (X25–X28 were never re-run against the real baseline or in protected worlds): a Beta-Binomial counter (Russo et al., 2018) matched a learned MLP and was easier to inspect (X25); learned parts helped only where the data identified them, which needed exploration (X27–X28); gossip helped slightly when it carried the trips behind the harms (X32, X37); the storm rule was cheap once home time had value (X31); and day jobs cut harms with no simulated output loss (X36).

## 9 Limitations

- **Simulation; assumed rates.** Every quantitative result rests on harm rates, storm schedules and yields we chose.
- **Post hoc, uncalibrated protection.** X35's worlds are guesses. The "moderate" world, primary in X36–X39, was chosen post hoc in X35, so those verdicts depend on it.
- **Thin real-game evidence.** Three short soaks on one seed with 3 settlers, a scripted mind and no player online (so no storm monsters); two stopped early, by the maintainers' account from a server crash we cannot verify. One play log with 1 death record, no exposure denominator, and death logging only when switched on. None of it measures harm rates.
- **Unverified shipping claims.** What the mod contains, and when rules were ported, is reported by its maintainers; no mod code is released; day jobs are untested in-game.
- **Abstract space.** 12 abstract regions vs continuous terrain; a place memory keyed to cells of roughly 64 blocks is untested.
- **Simplified real arm.** Yield-softmax instead of nearest-first destinations; equal slot lengths; an idle mate always joins a taste-group trip.
- **Interchangeable yield.** The day-jobs output gain is an upper bound.
- **Proxy metric.** False aversion from X32 on is a threshold proxy, yet confirmatory in X34 and X37.
- **Internal registration; reused test blocks** in X25, X27 and X28; **no multiplicity correction.**
- **AI-run research.** Studies, audit and red team were all done by instances of the same model under human direction. The red team read only the simulation files.

## 10 Related work

**Believable agents and game AI.** Generative agents (Park et al., 2023) give townsfolk memory and planning through a language model and are judged on believability, a goal going back to Bates (1994); X39 suggests believability needs its own metric. Yannakakis and Togelius (2018) survey authored versus learned game AI; in our simulated protected worlds, authored rules matched or beat a learned memory.

**Simulation-to-reality gap and validation.** Jakobi et al. (1995) named the reality gap; Jakobi (1997) proposed minimal simulations; Koos et al. (2013) optimise transferability because optimisers exploit simulator flaws; Tobin et al. (2017) and Peng et al. (2018) randomise simulators; Lehman et al. (2020) collect cases of evolution exploiting its simulator. Sargent (2013), Windrum et al. (2007) and the ODD protocol (Grimm et al., 2020) cover validating and describing simulation models. Our audit is a light version: compare baseline and protections with the real code, and sweep what cannot be pinned down.

**Baselines and evaluation.** Armstrong et al. (2009) and Melis et al. (2018) showed gains that vanish against well-tuned baselines; Lipton and Steinhardt (2018) criticise failing to identify sources of gains; Henderson et al. (2018) and Agarwal et al. (2021) show how reinforcement-learning evaluation misleads without care over seeds and intervals.

**Other.** García and Fernández (2015) survey safe reinforcement learning; our health-aware price and coded rules are simple instances of risk-sensitive criteria and external knowledge. MAP-Elites (Mouret and Clune, 2015) underlies X29; the counter is the Beta-Bernoulli machinery of Thompson sampling (Russo et al., 2018). Rendell et al. (2010) found copying pays because demonstrators show their best behaviour; our bare-harm gossip is loosely analogous to an unfiltered signal.

## 11 Reproducibility

All simulators, runners, registrations, digests and result files are in this repository; nothing needs the game. Each runner and post hoc script in `sim/` (X31 takes h = 0.5 or 0.25) writes its JSON result there. `paper/numbers.py` flattens them into labels; `paper/render.py` fills each double-brace label in `paper/paper_src.md` and writes `paper/paper.md` and `paper/trace.md` (every rendered value and its line). An unknown label stops the render.

Result numbers are therefore rendered from the released result files, except these counts stated in words: fifteen studies and nine early studies; three soaks with 3 settlers; "five of six" response effects in X28 (from `x28/fit/recovery/*/within30`); "two match, two worse" in X27 (Appendix A); and the approximations "roughly halved" and "roughly 2–3×". Design parameters (seeds, thresholds, rates) are typed from the registrations. The soak and play-log numbers come from `sim/soak_summary.json`, entered by hand from in-game logs that are not released.

## References

- Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021. arXiv:2108.13264.
- Armstrong, T. G., Moffat, A., Webber, W., and Zobel, J. (2009). Improvements That Don't Add Up: Ad-Hoc Retrieval Results Since 1998. CIKM 2009, 601–610. doi:10.1145/1645953.1646031.
- Bates, J. (1994). The Role of Emotion in Believable Agents. Communications of the ACM 37(7):122–125. doi:10.1145/176789.176803.
- García, J., and Fernández, F. (2015). A Comprehensive Survey on Safe Reinforcement Learning. Journal of Machine Learning Research 16(42):1437–1480.
- Grimm, V., Railsback, S. F., Vincenot, C. E., et al. (2020). The ODD Protocol for Describing Agent-Based and Other Simulation Models: A Second Update to Improve Clarity, Replication, and Structural Realism. JASSS 23(2):7. doi:10.18564/jasss.4259.
- Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., and Meger, D. (2018). Deep Reinforcement Learning that Matters. AAAI 2018. doi:10.1609/aaai.v32i1.11694. arXiv:1709.06560.
- Jakobi, N. (1997). Evolutionary Robotics and the Radical Envelope-of-Noise Hypothesis. Adaptive Behavior 6(2):325–368. doi:10.1177/105971239700600205.
- Jakobi, N., Husbands, P., and Harvey, I. (1995). Noise and the reality gap: The use of simulation in evolutionary robotics. ECAL 1995, LNCS 929. doi:10.1007/3-540-59496-5_337.
- Koos, S., Mouret, J.-B., and Doncieux, S. (2013). The Transferability Approach: Crossing the Reality Gap in Evolutionary Robotics. IEEE Transactions on Evolutionary Computation 17(1):122–145. doi:10.1109/TEVC.2012.2185849.
- Lehman, J., Clune, J., Misevic, D., et al. (2020). The Surprising Creativity of Digital Evolution. Artificial Life 26(2):274–306. doi:10.1162/artl_a_00319.
- Lipton, Z. C., and Steinhardt, J. (2018). Troubling Trends in Machine Learning Scholarship. ICML 2018 Debates workshop. arXiv:1807.03341.
- Melis, G., Dyer, C., and Blunsom, P. (2018). On the State of the Art of Evaluation in Neural Language Models. ICLR 2018. arXiv:1707.05589.
- Mouret, J.-B., and Clune, J. (2015). Illuminating search spaces by mapping elites. arXiv:1504.04909.
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., and Mellor, D. T. (2018). The preregistration revolution. PNAS 115(11):2600–2606. doi:10.1073/pnas.1708274114.
- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., and Bernstein, M. S. (2023). Generative Agents: Interactive Simulacra of Human Behavior. UIST 2023. arXiv:2304.03442.
- Peng, X. B., Andrychowicz, M., Zaremba, W., and Abbeel, P. (2018). Sim-to-Real Transfer of Robotic Control with Dynamics Randomization. ICRA 2018. doi:10.1109/ICRA.2018.8460528.
- Rendell, L., Boyd, R., Cownden, D., Enquist, M., Eriksson, K., Feldman, M. W., Fogarty, L., Ghirlanda, S., Lillicrap, T., and Laland, K. N. (2010). Why Copy Others? Insights from the Social Learning Strategies Tournament. Science 328:208–213. doi:10.1126/science.1184719.
- Russo, D. J., Van Roy, B., Kazerouni, A., Osband, I., and Wen, Z. (2018). A Tutorial on Thompson Sampling. Foundations and Trends in Machine Learning 11(1):1–96. doi:10.1561/2200000070.
- Sargent, R. G. (2013). Verification and validation of simulation models. Journal of Simulation 7(1):12–24. doi:10.1057/jos.2012.20.
- Tobin, J., Fong, R., Ray, A., Schneider, J., Zaremba, W., and Abbeel, P. (2017). Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World. IROS 2017. arXiv:1703.06907.
- Windrum, P., Fagiolo, G., and Moneta, A. (2007). Empirical Validation of Agent-Based Models: Alternatives and Prospects. JASSS 10(2):8.
- Yannakakis, G. N., and Togelius, J. (2018). Artificial Intelligence and Games. Springer. doi:10.1007/978-3-319-63519-4.

## Appendix A: details of X24–X31

**X24 (Confirmatory).** Two MLPs estimated harm chances for foods and regions from own, seen and told evidence (400 training worlds). Harm per settler-hour was 0.0090 for learned vs 0.0174 for coded; deaths per world 1.24 to 0.23; work 0.979 of coded's; harsh gossip -0.00820 [-0.00861, -0.00783]. Social learning added: learned minus no-observation -0.00659 [-0.00695, -0.00624]. Learned settlers were less individual than coded (0.17 vs 0.32). **X24b:** a hand rule with the same social inputs reached 0.01039 only by tabooing 0.394 of safe foods; held to the hunger limit, 0.01533.

**X25 (Confirmatory; reused block).** Part 2 (per-settler temperament) failed: I-CTS gave individuality 0.27 at 1.078× harm, I-CTSP 0.56 at 1.116×, against coded's 0.318. Part 3 passed: false region taboos came from single real incidents, and requiring two sources cut false region aversion to 0.0014 at 1.003× harm. The final combination failed the hunger guardrail (0.0111 vs 0.0067). **X25b:** individuality 0.33 (≥ coded's 0.318) but harm 1.125× learned's, above 1.10×, so the Part 2 target was not met; hunger still failed.

**X26 (Confirmatory).** The director moved the line to trips, because food rarely harms settlers in the game. Coded cut harm by a share of 0.513 against no rules. Deaths per world: coded 0.06, learned 0.71, bayes 0.21; bayes yield ratio vs coded 1.089. Observation added nothing to learned (-0.00005 [-0.00034, 0.00023]).

**X27 (Confirmatory; reused block).** Harm minus B\*: L-attr 0.00001 [-0.00023, 0.00025] and L-mult 0.00012 [-0.00011, 0.00036] (match); L-prior 0.00172 [0.00144, 0.00197] and L-all 0.00216 [0.00189, 0.00242] (worse). L-mult fitted armed and gear as having no effect, since training policies never varied them within a region. Own-only minus full was -0.00023 [-0.00046, 0.00002].

**X28 (Confirmatory; reused block).** Output per world: coded 159.1, full 165.3, own+seen 171.4, oracle 169.0. Full vs B\*-old: -5.4 [-7.3, -3.5]. The oracle failed the death guardrail (0.167 deaths per world vs coded's 0.030). With 30% random responses in training, cold gear came out at 0.102 against 0.150, the one effect outside ±30%. Learned multipliers vs full: 0.5 [-1.1, 2.1]. **X28c (fresh seeds):** own+seen gained 86 [78, 94] over coded at 60 days; coded's incident map accumulated false alarms (false aversion 0.53); no counter arm waited for daylight.

**X29 (Confirmatory).** MAP-Elites over four genes (caution, health weight, trust, weight on seen evidence) and two descriptors (boldness, social reliance), each genome evaluated as a homogeneous village on 20 fixed 12-day worlds (coverage 1.00). The 8-elite village beat coded on output (14.7 [12.8, 16.6]) but not the homogeneous counter (0.7 [-0.9, 2.1]). The descriptors largely re-measured the genes.

**X30 (Confirmatory).** Rules: no trip in a forecast storm; no evening trip below 0.5 health; plus a taste for going armed, with gear, grouped or in the evening (strength 0.15 primary, 0.3). Output cost at 12 days -8.7 [-10.1, -7.4], almost all from the storm rule (style cost -0.46): under our rates a storm trip is mostly a minor injury plus a full yield. Storm harms 0; profile individuality rose (0.0072 [0.0053, 0.0094]; 0.0306 at 0.3); evening share stayed 0.506.

**X31 (Confirmatory).** Home slots earned h times mean trip yield (h = 0.5 primary, 0.25). The planner also cost output at 60 days (-5.6 [-9.4, -2.0]). 60-day deaths 6 vs 8 (pass; at h = 0.25, 11 vs 8, fail). Evening share 0.506 to 0.502. Secondary: own+seen out-produced +rules by only 1.8 at 12 days with h = 0.5 (output about 181) and 5.4 with h = 0.25: most of X30's storm cost came from valuing a home slot at zero.
