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
- **The large effect.** With the baseline swapped for the mod's real rules, read from its code (X33–X34), the combined candidate died {{x33_x34/60 days/candidate/deaths_total}} times against {{x33_x34/60 days/real/deaths_total}} over 60 days in 300 villages, with +{{pct/x34_cand_vs_real_12:1}}% output at 12 days and +{{pct/x34_cand_vs_real_60:1}}% at 60 days.
- **The audit.** The simulator lacked the mod's own protections (flee, fight, armour, healing, path safety). In a post hoc sensitivity sweep that added them at assumed strengths, the gain shrank to +{{pct/x35_mod_cand_vs_real_12:1}}% (12 days) and +{{pct/x35_mod_cand_vs_real_60:1}}% (60 days) with moderate protection, and to {{pct/x35_strong_cand_vs_real_12:1}}% and +{{pct/x35_strong_cand_vs_real_60:1}}% with strong protection. A red team found that oracle priors flattered the candidate and that health-aware pricing, not memory, gave most of the death cut. In the game, {{soak_summary/play_logs/nav_log_MB}} MB of play logs held {{soak_summary/play_logs/death_records}} death record (exposure unknown), and three short soaks with a scripted settler mind and no player online had no deaths.
- **What shipped.** According to the mod's maintainers: a storm rule, a hurt-dusk rule and a response-taste nudge (ported from our X30 sketch), and "day jobs wait for morning" (X36: {{pct/x36_mod_real_dj_harms_60:1}}% harms for the mod's real rules, post hoc moderate world, 60 days). A cheap last-3-harms memory gives visible avoidance but failed its output bar (X39).
- **Cause-aware memory (X40).** Forgetting a harm at a rate set by its cause (spawn, resident animal, terrain) cut long-run wrongly avoided places from {{x40/moderate, 60 days/memo3/fa_longrun:3}} to {{x40/moderate, 60 days/causemem/fa_longrun:3}} at level output (own experience). The registered arm with gossip failed its output bar. The dynamics are assumed.
- **Lesson.** Check the baseline and the simulator's protective mechanisms against the real system before believing a large effect from learned safety.

## 1 Introduction

Players of colony-simulation games often want computer-controlled settlers to feel like individuals. A settler that avoids the wood where a wolf mauled it reads as alive; one that walks into the same danger every day reads as a script. This paper reports a research line that tried to give settlers that behaviour in a Vintage Story colony mod. All our work was offline, in small Python simulators; we only read the mod's code. A separate mod-side workstream, not this study, ported some of our recommended rules into the mod (Section 2.1).

We took one decision module at a time and compared a learned or adaptive component against hand-coded rules, each comparison preregistered, run once and judged against a fixed primary criterion. For nine studies (X24–X32) the danger counter usually beat our reconstruction of hand-coded rules on harm or output, although X26, X27, X29, X30 and X31 failed their registered primaries. Against the mod's *actual* rules the effect became very large: an order of magnitude fewer deaths, +{{pct/x34_cand_vs_real_12:1}}% output at 12 days and +{{pct/x34_cand_vs_real_60:1}}% at 60 days.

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
| X25b | personal cap on two-source rule | individuality ≥ coded, harm {{x25b/base bayes+CTS+reevid_personal/harm_ratio:3}}×: P2 not met; hunger fails | reused | E |
| X26 | trips, learned / bayes vs coded: harm CI below 0, guardrails | **Fail** both (deaths guardrail) | new | C |
| X26 | bayes vs learned (X25 P1 rule) | **Pass**: prefer bayes | new | C |
| X26 | individuality target (X25 P2 rule) | **Met**, trivially (coded {{x26/verdicts/indiv_target/bayes+CTS+reevid/coded_indiv:3}}) | new | C |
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
| X37 side | counter + day jobs vs shipped bundle | {{pct/x37_counter_vs_shipped_60:1}}% output | X37's | E |
| X38 | owl exemption restores ≥ half the lost signal | **Moot**: no signal lost | X37's | C |
| X39 | memo3: visibility ≥ +0.10; output CI not below 0; harms not up | **Fail** (output) | X37's | C |
| X40 | cause-aware memory + gossip vs memo3: long-run false aversion lower; output CI not below 0; harms not >5% higher | **Fail** (output); aversion and harms pass | 120000 | C |

The sixteen preregistered studies are X24–X34 and X36–X40; the other rows are post hoc. X36–X40 use the "moderate" world as primary, which was chosen post hoc in X35 and is not calibrated to the game, so their verdicts depend on an assumed parameter set.

## 4 Results X24–X32 (against the reconstructed baseline)

Table 2 summarises the early studies; Appendix A gives details. None of X25–X28 was re-run against the real baseline or in protected worlds.

**Table 2. Early studies, against our reconstructed coded rules.**

| study | main result |
|---|---|
| X24 | MLP harm minus coded {{x24/diffs/base/learned-coded/primary[0]:5}} {{x24/diffs/base/learned-coded/primary[1]:5}}; observation mattered |
| X25 | counter minus MLP harm {{x25/part1/test/base/bayes_minus_learned[0]:5}} {{x25/part1/test/base/bayes_minus_learned[1]:5}}; individuality target failed; two-source rule fixed false taboos |
| X26 | trips: MLP harm *above* coded ({{x26/contrasts/learned-coded[0]:5}} {{x26/contrasts/learned-coded[1]:5}}); bayes lower ({{x26/contrasts/bayes-coded[0]:5}}) but failed the deaths guardrail |
| X27 | no learned part beat B\*; L-mult and L-attr matched it |
| X28 | full counter vs coded output {{x28/table/full/out_vs_coded[0]:1}} {{x28/table/full/out_vs_coded[1]:1}}; seen evidence added {{x28/ladder/own+seen - own[0]:1}}, gossip and map cost {{x28/ladder/full - own+seen[0]:1}} |
| X28c | fresh seeds, 60 days: own+seen {{x28c/60 days/own+seen/deaths_total}} deaths vs coded's {{x28c/60 days/coded/deaths_total}}, but {{x28c/60 days/own+seen/storm_harms_total}} storm harms vs {{x28c/60 days/coded/storm_harms_total}} |
| X29 | elite individuality minus random temperaments {{x29/contrasts/elite - CTS random: indiv (12d)[0]:3}} {{x29/contrasts/elite - CTS random: indiv (12d)[1]:3}} |
| X30 | storm/dusk rules + style: {{pct/x30_rules_style015_vs_ownseen_12:1}}% output at 12 days; 60-day deaths {{x30/60 days/own+seen/deaths_total}} → {{x30/60 days/+rules+style0.15/deaths_total}} |
| X31 | planner vs rules: {{x31_h0.5/12 days/+rules+planner/out_vs_rules[0]:1}} {{x31_h0.5/12 days/+rules+planner/out_vs_rules[1]:1}} output at 12 days |

**X26b (Exploratory).** With every evidence input zeroed, the MLP's harm changed by {{x26b/learned - learned_zeroed (harm)[0]:5}} {{x26b/learned - learned_zeroed (harm)[1]:5}}: it had learned a biome-and-context prior, not a memory. The coded rules won on deaths because they keep a hurt settler home. With a health-aware harm price (a large extra cost when one more harm would kill), bayes kept its harm cut ({{x26b/bayes + health-aware/harm_vs_coded[0]:5}} {{x26b/bayes + health-aware/harm_vs_coded[1]:5}}), matched coded on deaths ({{x26b/bayes + health-aware/deaths_vs_coded[0]:3}} {{x26b/bayes + health-aware/deaths_vs_coded[1]:3}}) and kept a yield ratio of {{x26b/bayes + health-aware/yld_ratio[0]:3}}. Learned components, we concluded, should sit inside a structured estimator.

**X27b (Exploratory).** B\*'s priors and multipliers were the generator's own values. Feeding its decision rule the *true* rates raised harm by {{x27b/oracle_minus_Bstar_harm[0]:5}} {{x27b/oracle_minus_Bstar_harm[1]:5}}, and deaths per world from {{x27b/Bstar[1]}} to {{x27b/oracle[1]}}: better information was spent on going out more, because the price undervalued harm. The binding constraint was the price, so X28 priced each harm at its real cost (a lost rest slot plus remaining output times the chance of dying).

**X29b (Exploratory).** Over 60 days the MAP-Elites village died {{x29b/60d/elite_deaths}} times against {{x29b/60d/hom_deaths}} for the homogeneous counter ({{x29b/60d/diff_per_world[0]:3}} {{x29b/60d/diff_per_world[1]:3}} per world). The search used 12-day games where coded had {{x29/coded_train/deaths}} deaths, so its feasibility limit (deaths ≤ coded + {{x29/coded_train/feasibility_max_deaths}} per world) admitted genomes with about twice the base death rate. Per settler, deaths followed low caution more than low health genes (health–deaths correlation {{x29b/60d/corr_health_deaths:2}}; `notes/X29_RESULTS.md`). The extra deaths are consistent with, not shown to be caused by, the short evaluation horizon.

**X32 (Confirmatory): gossip that carries trips helps slightly.** X28's gossip passed on bare harms, so it could only raise risk estimates. In X32 settlers tell each other about every trip, harmed or not. Trip gossip beat old gossip by {{x32/12 days/+trip gossip/out_vs_oldgossip[0]:1}} {{x32/12 days/+trip gossip/out_vs_oldgossip[1]:1}} at 12 days and no gossip by {{x32/12 days/+trip gossip/out_vs_ownseen[0]:1}} {{x32/12 days/+trip gossip/out_vs_ownseen[1]:1}}; both criteria passed. At 60 days output was level with no gossip ({{x32/60 days/+trip gossip/out_vs_ownseen[0]:1}} {{x32/60 days/+trip gossip/out_vs_ownseen[1]:1}}), deaths were {{x32/60 days/+trip gossip/deaths_total}} vs {{x32/60 days/own+seen/deaths_total}}, and false aversion was {{x32/60 days/+trip gossip/false_aversion:3}}, against {{x32/60 days/own+seen/false_aversion:3}} without gossip and {{x32/60 days/+old gossip/false_aversion:3}} with old gossip. Old gossip cut deaths ({{x32/60 days/+old gossip/deaths_total}}) only by keeping settlers home, costing {{x32/60 days/+old gossip/out_vs_ownseen[0]:1}} output.

## 5 The real baseline and the combined candidate (X33–X34)

**X33 (Confirmatory, descriptive).** X33 read the mod's decision code at a pinned version and copied its trip rules into the `real` arm (Section 3). Those rules had been ported from our X30 sketch, so this arm is the mod *after* part of this work, not before it. The real code had no lasting place memory, did not arm settlers for caves, and did not gear them for mountains.

| arm (60 days, 300 villages) | output | vs real | deaths (total) | false aversion |
|---|---|---|---|---|
| real (the mod's rules) | {{x33_x34/60 days/real/out:1}} | — | {{x33_x34/60 days/real/deaths_total}} | {{x33_x34/60 days/real/false_aversion:3}} |
| coded (our reconstruction) | {{x33_x34/60 days/coded (reconstructed)/out:1}} | {{x33_x34/60 days/coded (reconstructed)/out_vs_real[0]:0}} | {{x33_x34/60 days/coded (reconstructed)/deaths_total}} | {{x33_x34/60 days/coded (reconstructed)/false_aversion:3}} |
| own+seen (X28 counter) | {{x33_x34/60 days/own+seen/out:1}} | {{x33_x34/60 days/own+seen/out_vs_real[0]:0}} | {{x33_x34/60 days/own+seen/deaths_total}} | {{x33_x34/60 days/own+seen/false_aversion:3}} |
| **candidate** | {{x33_x34/60 days/candidate/out:1}} | {{x33_x34/60 days/candidate/out_vs_real[0]:0}} | {{x33_x34/60 days/candidate/deaths_total}} | {{x33_x34/60 days/candidate/false_aversion:3}} |

The registered prediction that the real rules would die *less* than our reconstruction was wrong: in this simulator they died far more. Every earlier comparison "vs coded" had used a stronger baseline than the real mod.

**X34 (Confirmatory).** The candidate combined the counter with a real-cost price, personality-scaled caution, the two-source rule, trip gossip, the storm and dusk rules, and a response taste at 0.3. All registered criteria passed: 12-day output vs real {{x33_x34/12 days/candidate/out_vs_real[0]:1}} {{x33_x34/12 days/candidate/out_vs_real[1]:1}} (+{{pct/x34_cand_vs_real_12:1}}%; 60 days {{x33_x34/60 days/candidate/out_vs_real[0]:0}} {{x33_x34/60 days/candidate/out_vs_real[1]:0}}, +{{pct/x34_cand_vs_real_60:1}}%); 60-day deaths per world {{x33_x34/60 days/candidate/deaths_vs_real[0]:2}} {{x33_x34/60 days/candidate/deaths_vs_real[1]:2}}; false aversion (proxy) {{x33_x34/60 days/candidate/false_aversion:3}}, under the 0.10 cap.

| 60 days (registered ablations, Exploratory reading) | output | deaths | false aversion | profile L1 |
|---|---|---|---|---|
| candidate | {{x33_x34/60 days/candidate/out:1}} | {{x33_x34/60 days/candidate/deaths_total}} | {{x33_x34/60 days/candidate/false_aversion:3}} | {{x33_x34/60 days/candidate/indiv_profL1:3}} |
| − gossip | {{x33_x34/60 days/cand-gossip/out:1}} | {{x33_x34/60 days/cand-gossip/deaths_total}} | {{x33_x34/60 days/cand-gossip/false_aversion:3}} | {{x33_x34/60 days/cand-gossip/indiv_profL1:3}} |
| − taste | {{x33_x34/60 days/cand-taste/out:1}} | {{x33_x34/60 days/cand-taste/deaths_total}} | {{x33_x34/60 days/cand-taste/false_aversion:3}} | {{x33_x34/60 days/cand-taste/indiv_profL1:3}} |
| − rules | {{x33_x34/60 days/cand-rules/out:1}} | {{x33_x34/60 days/cand-rules/deaths_total}} | {{x33_x34/60 days/cand-rules/false_aversion:3}} | {{x33_x34/60 days/cand-rules/indiv_profL1:3}} |

The rules bought most of the death cut against the counter alone; gossip roughly halved wrongly avoided places; taste raised profile individuality but cost output and, in this run, deaths.

The natural conclusion at this point was "the biggest lever for the mod is a lasting per-settler danger memory", credited with most of the drop from {{x33_x34/60 days/real/deaths_total}} to {{x33_x34/60 days/own+seen/deaths_total}} deaths. Section 6.4 shows that health pricing, not memory, drove most of the death cut, and Section 6.2 that the drop depends on an unprotected world.

## 6 Faithfulness audit (Exploratory)

### 6.1 Protections the simulator lacked

After X34 we re-read the mod's code for protections the simulator lacked: reflexes (flee or fight, shield guard, armour, arming after being hurt); healing (bandages and poultices below 70% and 50% health, food); hunting limits; path safety (drop limits, fall costs, drowning handling, safe escapes); bed at night and warmth; warnings and rescue; and nearest-first destination choice. These would protect the candidate too, so the fair test applies them to every arm. Nearest-first choice also makes our real arm's yield-softmax destinations an unlisted simplification.

### 6.2 X35: a protection sensitivity sweep

X35 (fresh seeds, post hoc) scaled creature harms by PROT (flee, fight, armour), falls and drowning by ENV (pathfinding), and added healing per slot HEAL, for all arms. The levels are free parameters we chose, not measurements. X35 is a sensitivity sweep: it shows how the result depends on protection, not where the game sits. The "moderate" world, primary in X36–X39, was picked here, post hoc.

| world | real deaths, 60 d | candidate deaths, 60 d | output vs real, 12 d | output vs real, 60 d |
|---|---|---|---|---|
| as X34 (HEAL .05, PROT 1, ENV 1) | {{x35/as X34, 60 days/real/deaths_total}} | {{x35/as X34, 60 days/candidate/deaths_total}} | {{x35/as X34, 12 days/candidate/out_vs_real[0]:1}} {{x35/as X34, 12 days/candidate/out_vs_real[1]:1}} | {{x35/as X34, 60 days/candidate/out_vs_real[0]:0}} {{x35/as X34, 60 days/candidate/out_vs_real[1]:0}} |
| moderate (HEAL .10, PROT .5, ENV .5) | {{x35/moderate, 60 days/real/deaths_total}} | {{x35/moderate, 60 days/candidate/deaths_total}} | {{x35/moderate, 12 days/candidate/out_vs_real[0]:1}} {{x35/moderate, 12 days/candidate/out_vs_real[1]:1}} ({{pct/x35_mod_cand_vs_real_12:1}}%) | {{x35/moderate, 60 days/candidate/out_vs_real[0]:0}} {{x35/moderate, 60 days/candidate/out_vs_real[1]:0}} ({{pct/x35_mod_cand_vs_real_60:1}}%) |
| strong (HEAL .20, PROT .25, ENV .25) | {{x35/strong, 60 days/real/deaths_total}} | {{x35/strong, 60 days/candidate/deaths_total}} | **{{x35/strong, 12 days/candidate/out_vs_real[0]:1}} {{x35/strong, 12 days/candidate/out_vs_real[1]:1}}** ({{pct/x35_strong_cand_vs_real_12:1}}%) | {{x35/strong, 60 days/candidate/out_vs_real[0]:0}} {{x35/strong, 60 days/candidate/out_vs_real[1]:0}} ({{pct/x35_strong_cand_vs_real_60:1}}%) |

Unprotected real-arm deaths differ across studies ({{x33_x34/60 days/real/deaths_total}} in X33, {{x35/as X34, 60 days/real/deaths_total}} here, {{x35b/as X34, 60 days/real/deaths}} in X35b, {{x36/as X34, 60 days/real/deaths}} in X36) because each used its own seed block.

With moderate protection the real rules lose about {{x35/moderate, 60 days/real/deaths_total}} settlers per 300 villages in 60 days, and the counter's gain falls to a few percent; with strong protection there are almost no deaths to prevent and its caution costs output over 12 days. That the counter helps in proportion to how often trips hurt is close to true by construction; the sweep's value is showing how fast the gain falls. Without taste the candidate produced more in every world, and taste's extra deaths in X34 did not reappear (as X34: {{x35/as X34, 60 days/candidate/deaths_total}} with taste, {{x35/as X34, 60 days/cand-taste/deaths_total}} without).

### 6.3 Separate red team

A separate red team (another instance of the same model, briefed by the lead) reviewed the simulation files without the mod's source. It found: (1) oracle priors and exact multipliers in the candidate; (2) health-aware pricing bundled with the memory; (3) a real arm that went out at any health, though the mod has wound care; (4) an output gain made entirely of harms avoided; (5) a proxy false-aversion metric; (6) nearest-first destination choice missing from the registered simplifications.

### 6.4 X35b: the red team's checks

X35b (fresh seeds, post hoc) added a hurt gate to the real arm (stay home below 0.5 health, standing in for wound care) and two candidate variants: without health pricing, and with wrong priors (×0.5) and flattened multipliers.

| world, length | real + hurt gate: deaths | candidate: output vs gated real (deaths) | no health price (deaths) | wrong priors + multipliers (deaths) |
|---|---|---|---|---|
| as X34, 12 d | {{x35b/as X34, 12 days/real+hurt_gate/deaths}} | {{x35b/as X34, 12 days/candidate/vs_real_gate[0]:1}} {{x35b/as X34, 12 days/candidate/vs_real_gate[1]:1}} ({{x35b/as X34, 12 days/candidate/deaths}}) | {{x35b/as X34, 12 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/as X34, 12 days/cand no health price/deaths}}) | {{x35b/as X34, 12 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/as X34, 12 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/as X34, 12 days/cand wrong priors+mults/deaths}}) |
| as X34, 60 d | {{x35b/as X34, 60 days/real+hurt_gate/deaths}} | {{x35b/as X34, 60 days/candidate/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/candidate/deaths}}) | {{x35b/as X34, 60 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/cand no health price/deaths}}) | {{x35b/as X34, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/cand wrong priors+mults/deaths}}) |
| moderate, 12 d | {{x35b/moderate, 12 days/real+hurt_gate/deaths}} | {{x35b/moderate, 12 days/candidate/vs_real_gate[0]:1}} {{x35b/moderate, 12 days/candidate/vs_real_gate[1]:1}} ({{x35b/moderate, 12 days/candidate/deaths}}) | {{x35b/moderate, 12 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/moderate, 12 days/cand no health price/deaths}}) | {{x35b/moderate, 12 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/moderate, 12 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/moderate, 12 days/cand wrong priors+mults/deaths}}) |
| moderate, 60 d | {{x35b/moderate, 60 days/real+hurt_gate/deaths}} | {{x35b/moderate, 60 days/candidate/vs_real_gate[0]:1}} {{x35b/moderate, 60 days/candidate/vs_real_gate[1]:1}} ({{x35b/moderate, 60 days/candidate/deaths}}) | {{x35b/moderate, 60 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/moderate, 60 days/cand no health price/deaths}}) | {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/moderate, 60 days/cand wrong priors+mults/deaths}}) |

- **The hurt gate** roughly halved the real arm's 60-day deaths in the unprotected world ({{x35b/as X34, 60 days/real/deaths}} ungated to {{x35b/as X34, 60 days/real+hurt_gate/deaths}}) at a small output cost, without closing the gap. In the moderate world it *raised* them ({{x35b/moderate, 60 days/real/deaths}} to {{x35b/moderate, 60 days/real+hurt_gate/deaths}}); with so few deaths this may be noise, but the gate is no clear help there.
- **Memory vs health pricing.** Harm cuts and output gains were the same with health pricing off (60-day harms per village: real {{x35b/as X34, 60 days/real/harms_per_village:1}}, candidate {{x35b/as X34, 60 days/candidate/harms_per_village:1}}, without health pricing {{x35b/as X34, 60 days/cand no health price/harms_per_village:1}}), but deaths rose from {{x35b/as X34, 60 days/candidate/deaths}} to {{x35b/as X34, 60 days/cand no health price/deaths}} without it. "Memory drives the harm and output gain" survives; "memory drives most of the death cut" does not.
- **Oracle priors.** With wrong priors and multipliers the 60-day gain fell from {{x35b/as X34, 60 days/candidate/vs_real_gate[0]:1}} to {{x35b/as X34, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} unprotected, and from {{x35b/moderate, 60 days/candidate/vs_real_gate[0]:1}} to {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} under moderate protection, where at 12 days it was no longer distinguishable from zero.

### 6.5 Facts from the real game

**Storm frequency.** The mod's maintainers read the game's storm code (game version not pinned) and report the gap between storms, in game days, as rare {{soak_summary/storm_gap_days/rare}}, sometimes {{soak_summary/storm_gap_days/sometimes}} (the default), often {{soak_summary/storm_gap_days/often}} and very often {{soak_summary/storm_gap_days/veryoften}}; the interval also shortens as storms accumulate. The public wiki describes the spacing differently: it lists a further "very rare" level, gives the default as about 10 days, and describes storms growing more frequent over time ([Temporal storm](https://wiki.vintagestory.at/Temporal_storm); [World Configuration](https://wiki.vintagestory.at/World_Configuration/en)). The sources differ. Our simulator used 4–6 days, about "very often". At the default, the storm rule's cost should be roughly 2–3× smaller than simulated, and less so late in a world. That is a scaling argument, not a run.

**Harm data.** The mod's navigation log from ordinary play ({{soak_summary/play_logs/nav_log_MB}} MB) held {{soak_summary/play_logs/death_records}} death record. The count has no exposure denominator (play time, settler-days and number of settlers are unknown), and death records are written only when that logging is switched on. A separate log held {{soak_summary/play_logs/hurt_by_fall}} hurt-by-fall events. There was no trip harm log.

**In-game soaks.** The mod-side workstream ran a storm-cost soak: one world seed, 3 settlers, storms "often", once with the storm rule off and twice on. Settlers ran on a scripted ("mock") mind instead of the usual language-model mind. No player was online, so storm monsters never spawned and no storm harm could appear. We only scored the logs.

| run | length (s) | deaths | falls | storm holds | successful actions, first {{soak_summary/storm_on_run1/seconds}} s | successful actions, first {{soak_summary/storm_on_run2/seconds}} s |
|---|---|---|---|---|---|---|
| storm rule off | {{soak_summary/storm_off/seconds}} | {{soak_summary/storm_off/deaths}} | {{soak_summary/storm_off/falls}} | — | {{soak_summary/storm_off/ok_actions_1145s}} | {{soak_summary/storm_off/ok_actions_2139s}} |
| storm rule on, run 1 | {{soak_summary/storm_on_run1/seconds}} | {{soak_summary/storm_on_run1/deaths}} | {{soak_summary/storm_on_run1/falls}} | {{soak_summary/storm_on_run1/storm_holds}} | {{soak_summary/storm_on_run1/ok_actions_1145s}} | — |
| storm rule on, run 2 | {{soak_summary/storm_on_run2/seconds}} | {{soak_summary/storm_on_run2/deaths}} | {{soak_summary/storm_on_run2/falls}} | {{soak_summary/storm_on_run2/storm_holds}} | {{soak_summary/storm_on_run2/ok_actions_1145s}} | {{soak_summary/storm_on_run2/ok_actions_2139s}} |

Both storm-on runs ended early, and the scored logs show no crash line. The mod's maintainers later traced both early stops to a .NET stack-overflow crash in the game server, right after a settler's walk planning (suspected deep recursion in path planning), unrelated to the storm rule; that diagnosis is theirs and is not verifiable from the released files. Storm holds count the rule's re-checks (every 60 s), not distinct trips. In run 2 one wolf caused {{soak_summary/storm_on_run2/flees_from_one_wolf}} of {{soak_summary/storm_on_run2/flees}} flees.

In the first {{soak_summary/storm_on_run1/seconds}} s both storm-on runs completed fewer actions than storm-off; over {{soak_summary/storm_on_run2/seconds}} s run 2 completed more. **The single-seed soaks cannot detect the storm rule's cost**; they show only that no settler died and that ordinary harm was minor falls, under a scripted mind with no storm monsters.

Overall, the real-game evidence cannot place the game among X35's protected worlds or tell moderate from strong protection, but it is hard to reconcile with the as-X34 world, where the real rules lose more than one settler per village in 60 days.

## 7 What shipped and follow-ups (X36–X40)

**What shipped.** According to the mod's maintainers, its main branch now has the storm rule, the hurt-dusk rule, the response-taste nudge (a chance-based form that can only add a weapon, food or company, or put an evening trip off), and day jobs (X36), and no danger counter. These ports, by a separate mod-side workstream, are not verified in this release; day jobs are untested in-game. The storm rule shipped although its registered output criterion failed in X30; its case rests on X31's accounting and on zero simulated storm harms.

### 7.1 X36: day jobs wait for morning (Confirmatory)

In X36 a day job (hunting, far foraging or mining in forest, savanna, mountain or cave) is deferred in the evening in favour of an anytime job (fields, fishing). The primary world was "moderate", chosen post hoc in X35.

| moderate world, 60 days | output | deaths | harms / village |
|---|---|---|---|
| real | {{x36/moderate, 60 days/real/out:1}} | {{x36/moderate, 60 days/real/deaths}} | {{x36/moderate, 60 days/real/harms:1}} |
| real + day jobs | {{x36/moderate, 60 days/real+dayjobs/out:1}} | {{x36/moderate, 60 days/real+dayjobs/deaths}} | {{x36/moderate, 60 days/real+dayjobs/harms:1}} |
| counter (+rules) | {{x36/moderate, 60 days/+rules/out:1}} | {{x36/moderate, 60 days/+rules/deaths}} | {{x36/moderate, 60 days/+rules/harms:1}} |
| counter + day jobs | {{x36/moderate, 60 days/+rules+dayjobs/out:1}} | {{x36/moderate, 60 days/+rules+dayjobs/deaths}} | {{x36/moderate, 60 days/+rules+dayjobs/harms:1}} |

For the mod's real rules, day jobs changed output by {{x36/moderate, 60 days/real+dayjobs/out_vs_base[0]:1}} {{x36/moderate, 60 days/real+dayjobs/out_vs_base[1]:1}} and harms by {{x36/moderate, 60 days/real+dayjobs/harm_vs_base[0]:1}} {{x36/moderate, 60 days/real+dayjobs/harm_vs_base[1]:1}} per village ({{pct/x36_mod_real_dj_harms_60:1}}%); for the counter, output {{x36/moderate, 60 days/+rules+dayjobs/out_vs_base[0]:1}} {{x36/moderate, 60 days/+rules+dayjobs/out_vs_base[1]:1}} and harms {{x36/moderate, 60 days/+rules+dayjobs/harm_vs_base[0]:1}} {{x36/moderate, 60 days/+rules+dayjobs/harm_vs_base[1]:1}}. Both passed. In the as-X34 sensitivity world both also passed (real: output {{x36/as X34, 60 days/real+dayjobs/out_vs_base[0]:1}}, harms {{x36/as X34, 60 days/real+dayjobs/harm_vs_base[0]:1}}; deaths {{x36/as X34, 60 days/real/deaths}} to {{x36/as X34, 60 days/real+dayjobs/deaths}}). The output gain is an upper bound: simulated yield is interchangeable, while in the game the deferred job's product arrives later. The harm cut is the more trustworthy part, within the assumed rates.

### 7.2 X37: trip gossip still helps the counter (Confirmatory)

With day jobs, adding trip gossip to the counter changed 60-day output by {{x37_x39/moderate, 60 days/cmp/gossip: out[0]:1}} {{x37_x39/moderate, 60 days/cmp/gossip: out[1]:1}} and false aversion (proxy) by {{x37_x39/moderate, 60 days/cmp/gossip: fa[0]:3}} {{x37_x39/moderate, 60 days/cmp/gossip: fa[1]:3}}, with {{x37_x39/moderate, 60 days/counter+dj+gossip/deaths}} and {{x37_x39/moderate, 60 days/counter+dj/deaths}} deaths. The criterion passed.

A side finding (Exploratory): in the moderate world the shipped bundle (real rules plus day jobs) out-produced the counter with day jobs, {{x37_x39/moderate, 60 days/shipped/out:1}} vs {{x37_x39/moderate, 60 days/counter+dj/out:1}} ({{pct/x37_counter_vs_shipped_60:1}}% for the counter), while the counter had {{pct/x37_counter_vs_shipped_harms_60:1}}% harms ({{x37_x39/moderate, 60 days/counter+dj/harms:1}} vs {{x37_x39/moderate, 60 days/shipped/harms:1}} per village). In this simulated world, once day jobs exist, the counter is a safety and "feel" feature, not an output feature.

### 7.3 X38: day jobs do not flatten night owls (Confirmatory; criterion moot)

The "owl signal" (correlation between evening taste and evening trip share) rose slightly with day jobs ({{x37_x39/moderate, 60 days/cmp/dj: owl (shipped-real)[0]:3}} {{x37_x39/moderate, 60 days/cmp/dj: owl (shipped-real)[1]:3}}), so the owl-exemption criterion was moot. The exemption added {{x37_x39/moderate, 60 days/cmp/owl_exempt: harms (vs shipped)[0]:1}} harms per village and cost output; we recommend against it.

### 7.4 X39: a cheap memory as "visible learning" (Confirmatory; failed on output)

"memo3" keeps each settler's last 3 harm days per place and lowers a place's yield score by 0.4 per recent harm: own harms only, about ten lines of code. Visibility is the chance that none of the next 4 trips return to a place after a harm there, minus the same chance after an unharmed trip. memo3 raised it by {{x37_x39/moderate, 60 days/cmp/memo3: vis[0]:2}} {{x37_x39/moderate, 60 days/cmp/memo3: vis[1]:2}} and changed harms by {{x37_x39/moderate, 60 days/cmp/memo3: harms[0]:2}} {{x37_x39/moderate, 60 days/cmp/memo3: harms[1]:2}}, but 60-day output by {{x37_x39/moderate, 60 days/cmp/memo3: out[0]:1}} {{x37_x39/moderate, 60 days/cmp/memo3: out[1]:1}} ({{pct/x39_memo_out_60:1}}%), failing the output criterion. In the as-X34 world, 60-day deaths fell from {{x37_x39/as X34, 60 days/shipped/deaths}} to {{x37_x39/as X34, 60 days/shipped+memo3/deaths}}.

### 7.5 X40: a cause-aware danger memory (Confirmatory; failed on output)
The human director proposed that a harm from a passing spawn should not make a place taboo, while a resident animal justifies avoidance only while it is there, and terrain dangers last. X40 (fresh seeds 120000–120299, moderate world) added **assumed** dynamics common to every arm: resident predators come and go (mean stay 10 days), drifter bursts last a day, terrain is static. Each harm event carries a cause class with its own memory lifetime (terrain 20 days, transient 1 day, resident 5 days, with quiet trips decaying resident memory), and a place's score is the decayed sum. Over 60 days, the own-experience version cut long-run wrongly avoided places from {{x40/moderate, 60 days/memo3/fa_longrun:3}} (memo3) to {{x40/moderate, 60 days/causemem/fa_longrun:3}}, with output {{x40/moderate, 60 days/cmp/causemem vs memo3: out[0]:1}} {{x40/moderate, 60 days/cmp/causemem vs memo3: out[1]:1}} against memo3. The registered primary arm added cause-carrying gossip: false aversion {{x40/moderate, 60 days/cmp/causemem+gossip vs memo3: fa[0]:3}} and harms {{x40/moderate, 60 days/cmp/causemem+gossip vs memo3: harms[0]:1}} {{x40/moderate, 60 days/cmp/causemem+gossip vs memo3: harms[1]:1}} passed, but output {{x40/moderate, 60 days/cmp/causemem+gossip vs memo3: out[0]:1}} {{x40/moderate, 60 days/cmp/causemem+gossip vs memo3: out[1]:1}} failed. A lifetime sweep gave the same direction. The full counter, by its own threshold rule (not directly comparable), avoided {{x40/moderate, 60 days/counter+dj/fa_longrun:2}} of currently safe places under these dynamics. Facts later supplied by the mod's maintainers (game asset configurations) qualify the design: wolves, bears and drifters despawn within minutes when no *player* is near and have no dens or territory, so in the game a creature encounter should be remembered only briefly and the lasting danger is terrain and darkness; the sweep's short-lifetime setting kept the direction.

## 8 Discussion and lessons

**An asymmetric audit.** We went looking for flaws in the component that won, not in the rules. The counter faced three protection levels, oracle-prior checks and a red team. The rules did not: X36's primary test ran in one post hoc world, the soaks could not detect the storm rule's cost, and day jobs' output gain is an upper bound. Both were judged in the same unvalidated simulator. The fair summary is that the cheap rules were not contradicted by the same checks, not that they were shown to work in the game.

We draw six lessons from one simulator and one mod; for other colony games they are hypotheses, not findings.

**(a) Check the baseline against the real system's code before believing a large effect.** For nine studies we compared against a reconstruction that was stronger than the real rules in some ways (an incident map, arming at caves). Weak baselines are a known source of illusory progress (Armstrong et al., 2009; Melis et al., 2018; Lipton and Steinhardt, 2018).

**(b) In our setting, a simulator without the target's protective mechanisms inflated the value of learned safety.** Without flee, fight, armour, healing or path safety, deaths were common and a memory that avoided them looked transformative; with moderate protection the gain fell to a few percent. This is the reality gap of evolutionary robotics (Jakobi et al., 1995; Jakobi, 1997; Koos et al., 2013): a policy can look good by exploiting what the simulator lacks (Lehman et al., 2020). Sweeping the unmodelled factor, as domain randomisation does (Tobin et al., 2017; Peng et al., 2018), was cheap and decisive.

**(c) Oracle priors flatter the learner.** Designer knowledge in a simulator is the simulator's truth; with wrong priors the gain shrank noticeably.

**(d) Short training horizons can be death-blind.** MAP-Elites (Mouret and Clune, 2015) evaluated genomes on 12-day games where deaths were near zero, and its feasibility constraint could not separate a safe genome from one with twice the death rate. Quality-diversity search needs evaluation at the horizon where the costly outcome shows up, or a constraint with real statistical power.

**(e) In our simulated protected worlds, cheap rules matched or beat the learned module.** A day-jobs rule changed the mod's real rules' harms by {{pct/x36_mod_real_dj_harms_60:1}}% with no simulated output loss, while the full counter cut harms further but cost output ({{pct/x37_counter_vs_shipped_60:1}}% against the shipped bundle). "No output loss" relies on fungible yield and is an upper bound. When the thing to be learned is rare, a learner has little evidence and little to gain.

**(f) "Visible learning" is a different objective from output.** memo3 delivers visible avoidance cheaply but costs a little output; the counter never had a criterion for what players would see. Decide what a module is for before choosing its success measure.

**What preregistration did and did not do.** It made every failure visible and stopped us re-running until a criterion passed (Nosek et al., 2018), but did not guard against a wrong world: every confirmatory result is valid only for the simulator as specified, and only a check against the real system found the error (Windrum et al., 2007; Sargent, 2013).

**Positive results** that survived the checks we applied, all inside the simulator (X25–X28 were never re-run against the real baseline or in protected worlds): a Beta-Binomial counter (Russo et al., 2018) matched a learned MLP and was easier to inspect (X25); learned parts helped only where the data identified them, which needed exploration (X27–X28); gossip helped slightly when it carried the trips behind the harms (X32, X37); the storm rule was cheap once home time had value (X31); and day jobs cut harms with no simulated output loss (X36).

## 9 Limitations

- **Simulation; assumed rates.** Every quantitative result rests on harm rates, storm schedules and yields we chose.
- **Post hoc, uncalibrated protection.** X35's worlds are guesses. The "moderate" world, primary in X36–X39, was chosen post hoc in X35, so those verdicts depend on it.
- **Thin real-game evidence.** Three short soaks on one seed with 3 settlers, a scripted mind and no player online (so no storm monsters); two stopped early, by the maintainers' account from a server crash we cannot verify. One play log with {{soak_summary/play_logs/death_records}} death record, no exposure denominator, and death logging only when switched on. None of it measures harm rates.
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

**X24 (Confirmatory).** Two MLPs estimated harm chances for foods and regions from own, seen and told evidence (400 training worlds). Harm per settler-hour was {{x24/arms/base/learned/primary[0]:4}} for learned vs {{x24/arms/base/coded/primary[0]:4}} for coded; deaths per world {{x24/arms/base/coded/deaths[0]}} to {{x24/arms/base/learned/deaths[0]}}; work {{x24/guard/base/work_ratio[0]:3}} of coded's; harsh gossip {{x24/diffs/harsh/learned-coded/primary[0]:5}} {{x24/diffs/harsh/learned-coded/primary[1]:5}}. Social learning added: learned minus no-observation {{x24/diffs/base/learned-noobs/primary[0]:5}} {{x24/diffs/base/learned-noobs/primary[1]:5}}. Learned settlers were less individual than coded ({{x24/arms/base/learned/indiv[0]}} vs {{x24/arms/base/coded/indiv[0]}}). **X24b:** a hand rule with the same social inputs reached {{x24b/test/base/coded_social/primary:5}} only by tabooing {{x24b/test/base/coded_social/fa_food:3}} of safe foods; held to the hunger limit, {{x24b2/test/base/coded_social/primary:5}}.

**X25 (Confirmatory; reused block).** Part 2 (per-settler temperament) failed: I-CTS gave individuality {{x25/part2/variants/I-CTS/indiv[0]}} at {{x25/part2/variants/I-CTS/harm_ratio:3}}× harm, I-CTSP {{x25/part2/variants/I-CTSP/indiv[0]}} at {{x25/part2/variants/I-CTSP/harm_ratio:3}}×, against coded's {{x25/part2/coded_indiv:3}}. Part 3 passed: false region taboos came from single real incidents, and requiring two sources cut false region aversion to {{x25/part3/variants/R-reevid/fa_reg[0]:4}} at {{x25/part3/variants/R-reevid/harm_ratio:3}}× harm. The final combination failed the hunger guardrail ({{x25/final/results/base/combo/hungry[0]:4}} vs {{x25/final/results/base/coded/hungry[0]:4}}). **X25b:** individuality {{x25b/base bayes+CTS+reevid_personal/summ/indiv[0]}} (≥ coded's {{x25b/base bayes+CTS+reevid_personal/coded_indiv:3}}) but harm {{x25b/base bayes+CTS+reevid_personal/harm_ratio:3}}× learned's, above 1.10×, so the Part 2 target was not met; hunger still failed.

**X26 (Confirmatory).** The director moved the line to trips, because food rarely harms settlers in the game. Coded cut harm by a share of {{x26/verdicts/coded_vs_none_reduction:3}} against no rules. Deaths per world: coded {{x26/arms/coded/deaths[0]}}, learned {{x26/arms/learned/deaths[0]}}, bayes {{x26/arms/bayes/deaths[0]}}; bayes yield ratio vs coded {{x26/guard/bayes/yld_ratio[0]:3}}. Observation added nothing to learned ({{x26/contrasts/learned-noobs[0]:5}} {{x26/contrasts/learned-noobs[1]:5}}).

**X27 (Confirmatory; reused block).** Harm minus B\*: L-attr {{x27/settings/base/table/L-attr/vs_Bstar[0]:5}} {{x27/settings/base/table/L-attr/vs_Bstar[1]:5}} and L-mult {{x27/settings/base/table/L-mult/vs_Bstar[0]:5}} {{x27/settings/base/table/L-mult/vs_Bstar[1]:5}} (match); L-prior {{x27/settings/base/table/L-prior/vs_Bstar[0]:5}} {{x27/settings/base/table/L-prior/vs_Bstar[1]:5}} and L-all {{x27/settings/base/table/L-all/vs_Bstar[0]:5}} {{x27/settings/base/table/L-all/vs_Bstar[1]:5}} (worse). L-mult fitted armed and gear as having no effect, since training policies never varied them within a region. Own-only minus full was {{x27/settings/base/observation/B* (own - full)[0]:5}} {{x27/settings/base/observation/B* (own - full)[1]:5}}.

**X28 (Confirmatory; reused block).** Output per world: coded {{x28/table/coded/out:1}}, full {{x28/table/full/out:1}}, own+seen {{x28/table/own+seen/out:1}}, oracle {{x28/table/oracle/out:1}}. Full vs B\*-old: {{x28/full_vs_old[0]:1}} {{x28/full_vs_old[1]:1}}. The oracle failed the death guardrail ({{x28/table/oracle/deaths:3}} deaths per world vs coded's {{x28/table/coded/deaths:3}}). With 30% random responses in training, cold gear came out at {{x28/fit/recovery/cold gear/learned:3}} against {{x28/fit/recovery/cold gear/designer:3}}, the one effect outside ±30%. Learned multipliers vs full: {{x28/lmult_vs_full[0]:1}} {{x28/lmult_vs_full[1]:1}}. **X28c (fresh seeds):** own+seen gained {{x28c/60 days/own+seen/out_vs_coded[0]:0}} {{x28c/60 days/own+seen/out_vs_coded[1]:0}} over coded at 60 days; coded's incident map accumulated false alarms (false aversion {{x28c/60 days/coded/false_aversion}}); no counter arm waited for daylight.

**X29 (Confirmatory).** MAP-Elites over four genes (caution, health weight, trust, weight on seen evidence) and two descriptors (boldness, social reliance), each genome evaluated as a homogeneous village on 20 fixed 12-day worlds (coverage {{x29/coverage}}). The 8-elite village beat coded on output ({{x29/table/elite village/out12_vs_coded[0]:1}} {{x29/table/elite village/out12_vs_coded[1]:1}}) but not the homogeneous counter ({{x29/contrasts/elite - B* homogeneous: output (12d)[0]:1}} {{x29/contrasts/elite - B* homogeneous: output (12d)[1]:1}}). The descriptors largely re-measured the genes.

**X30 (Confirmatory).** Rules: no trip in a forecast storm; no evening trip below 0.5 health; plus a taste for going armed, with gear, grouped or in the evening (strength 0.15 primary, 0.3). Output cost at 12 days {{x30/12 days/+rules+style0.15/out_vs_ownseen[0]:1}} {{x30/12 days/+rules+style0.15/out_vs_ownseen[1]:1}}, almost all from the storm rule (style cost {{=x30/12 days/+rules+style0.15/out - x30/12 days/+rules/out}}): under our rates a storm trip is mostly a minor injury plus a full yield. Storm harms {{x30/60 days/+rules+style0.15/storm_harms_total}}; profile individuality rose ({{x30/12 days/+rules+style0.15/profL1_vs_ownseen[0]:4}} {{x30/12 days/+rules+style0.15/profL1_vs_ownseen[1]:4}}; {{x30/12 days/+rules+style0.3/profL1_vs_ownseen[0]:4}} at 0.3); evening share stayed {{x30/60 days/+rules+style0.15/evening_share:3}}.

**X31 (Confirmatory).** Home slots earned h times mean trip yield (h = 0.5 primary, 0.25). The planner also cost output at 60 days ({{x31_h0.5/60 days/+rules+planner/out_vs_rules[0]:1}} {{x31_h0.5/60 days/+rules+planner/out_vs_rules[1]:1}}). 60-day deaths {{x31_h0.5/60 days/+rules+planner/deaths_total}} vs {{x31_h0.5/60 days/+rules/deaths_total}} (pass; at h = 0.25, {{x31_h0.25/60 days/+rules+planner/deaths_total}} vs {{x31_h0.25/60 days/+rules/deaths_total}}, fail). Evening share {{x31_h0.5/60 days/+rules/evening_share:3}} to {{x31_h0.5/60 days/+rules+planner/evening_share:3}}. Secondary: own+seen out-produced +rules by only {{x31_h0.5/12 days/own+seen/out_vs_rules[0]:1}} at 12 days with h = 0.5 (output about {{x31_h0.5/12 days/+rules/out:0}}) and {{x31_h0.25/12 days/own+seen/out_vs_rules[0]:1}} with h = 0.25: most of X30's storm cost came from valuing a home slot at zero.
