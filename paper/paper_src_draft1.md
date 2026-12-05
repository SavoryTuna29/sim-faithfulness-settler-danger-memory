# A learned danger memory for game settlers looked large until we checked the simulator against the game: fifteen preregistered simulation studies and a faithfulness audit

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, data and code)
**Version:** v1, 2026-12-05

> **Provenance.** AI-generated: written by Claude agents under human direction. Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used. Fifteen preregistered simulation studies (X24–X39 except X35; internally logged), post hoc robustness analyses, and a read-only audit of the game mod's code. Red-teamed by independent Claude agents. Not peer-reviewed. Every number is rendered by script from the released result files (`paper/trace.md`).

**Status labels.** *Confirmatory*: a preregistered primary analysis run as written. *Exploratory*: not preregistered, or added after results were seen.

**Simulation; assumed rates.** Unless a sentence says otherwise, every result in this paper comes from a fast proxy simulator whose harm rates, storm schedule and yields are our assumptions. They were not fitted to the game.

## Abstract

- **Goal.** We wanted the AI settlers of a Vintage Story colony mod to act as individuals who use their environment sensibly. We tested learned components against hand-coded rules, one module at a time, in a proxy simulator. Each study was preregistered, run once on fresh test seeds, and analysed with paired bootstrap confidence intervals.
- **Early line (X24–X32).** Against a hand-coded baseline that we had *reconstructed* rather than read from the mod, a per-settler Beta-Binomial "danger counter" beat the rules. An end-to-end MLP failed on trips (X26). Learned parts inside the counter only matched it (X27–X28). MAP-Elites individuality failed and favoured death-prone settlers, because the search saw only short games (X29). A "go by day" planner failed (X31). Gossip that carries whole trips, not bare harms, turned gossip from harmful to helpful (X32).
- **The large effect.** With the baseline swapped for the mod's real rules, read from its code (X33–X34), the combined candidate died {{x33_x34/60 days/candidate/deaths_total}} times against {{x33_x34/60 days/real/deaths_total}} over 60 days in 300 villages, with +{{pct/x34_cand_vs_real_12:1}}% output at 12 days and +{{pct/x34_cand_vs_real_60:1}}% at 60 days.
- **The audit.** The simulator lacked the mod's own protections (flee, fight, armour, healing, path safety). With them modelled, the gain shrank to +{{pct/x35_mod_cand_vs_real_12:1}}% to +{{pct/x35_mod_cand_vs_real_60:1}}% (moderate protection), or {{pct/x35_strong_cand_vs_real_12:1}}% at 12 days (strong protection). A red team found that oracle priors flattered the candidate and that health-aware pricing, not memory, gave most of the death cut. The game itself showed {{soak_summary/play_logs/death_records}} death record in {{soak_summary/play_logs/nav_log_MB}} MB of play logs and 0 deaths in three short soaks.
- **What shipped.** Simple coded rules: a storm rule, a hurt-dusk rule, a response-taste nudge, and "day jobs wait for morning" ({{pct/x36_mod_real_dj_harms_60:1}}% harms for the coded rules in X36). A cheap last-3-harms memory gives visible avoidance but failed its output bar (X39).
- **Lesson.** Check the baseline and the simulator's protective mechanisms against the real system before believing a large effect from learned safety.

## 1 Introduction

Colony-simulation games give the player a group of computer-controlled settlers who gather, build and survive. Players often want these settlers to feel like individuals. A settler that avoids the wood where a wolf mauled it, or that tells its friends a ford is safe, reads as alive. A settler that walks into the same danger every day reads as a script.

This paper reports a research line that tried to give settlers that kind of behaviour in a Vintage Story colony mod. The mod adds AI settlers to the game. We did not edit the mod during the studies. All work was offline, in small Python simulators, and the mod's code was only read.

The plan was methodical. We took one decision module at a time (food choice, then trip risk, then social information, then individuality). For each module we compared a learned or adaptive component against hand-coded rules. Each comparison was preregistered, run once on fresh seeds, and judged against a primary criterion written down before the run. Where we added analyses after seeing results, we labelled them post hoc.

For nine studies the picture looked good. A per-settler Bayesian danger counter consistently beat the hand-coded rules. When we finally replaced our hand-coded baseline with the mod's *actual* rules, the effect became very large: an order of magnitude fewer deaths and double-digit output gains.

We then checked the simulator against the game. The mod already protects settlers in ways the simulator did not model: they flee or fight, wear armour, bandage wounds, and path around drops and water. Once those protections were represented, even roughly, the counter's advantage shrank to a few percent, or vanished. Real play logs and short in-game soaks were consistent with the protected worlds, not with the deadly one.

What shipped to the mod in the end were cheap coded rules that the studies supported along the way. The learned danger memory did not ship.

We think this is a useful methods story. Preregistration and fresh seeds protected us from many errors, but not from the largest one: the simulator and the baseline were both less faithful to the target than we assumed. Section 8 lists six lessons.

**Contributions.**
1. A complete, outcome-independent report of fifteen preregistered simulation studies, including every failed primary criterion (Table 1).
2. A faithfulness audit showing how a large simulated gain from learned safety came from two sources: a baseline weaker than the real rules, and a world without the real system's protections.
3. A red-team decomposition of the remaining gain (oracle priors, health-aware pricing, harms avoided).
4. A set of cheap coded rules that survived and shipped, with their simulated effects.

## 2 Setting and simulator

### 2.1 The game and the mod

Vintage Story is a survival game with predators, temporal storms that bring hostile "drifters", cold and heat, falls and drowning. The colony mod adds settlers that work, gather and travel. Its decision logic is hand-written C#. Before this work it had a storm rule and a hurt-dusk rule, and a short-lived reflex that avoids a danger spot for 240 seconds within 14 blocks. It had no lasting memory of where harm happened.

### 2.2 The proxy simulators

All studies used small Python simulators in `sim/`. Each later simulator is the previous one plus configuration hooks that are off by default. Every study checked that, with its new hooks off, it reproduces the previous simulator's output on a reference seed.

**Food village (X24–X25).** Eight settlers, 10 days, hourly clock. Settlers choose among staples and six novel food types, two of which are toxic in each world, and visit 10 regions, two of which are dangerous. Sickness follows a lognormal delay (median 8 h). Settlers can see co-diners and co-visitors, and gossip each evening; 25% of tellers are unreliable.

**Trip village (X26 onward).** Eight settlers, 12 days (later also 60 days), two trip slots per day (morning and evening), 12 regions in six biomes. Each trip risks harm from nine causes: wolves, bears, hyenas, drifters, temporal storms, cold, heat, falls and drowning. Each cause has a per-trip base rate and context multipliers (night, storm, armed, gear, group). Settlers choose a region and a response bundle (armed, gear, group), or stay home. A harm costs 0.3 health; health recovers 0.1 per day; death is at 0. From X28 on, a harmed settler rests for one slot, so injuries cost work.

**Rates are assumptions.** The base rates (for example wolves at 0.04 per forest trip, drifters at 0.12 at a cave mouth, storms every 4–6 days) were set from a qualitative catalogue of how settlers die in the mod, ordered by perceived frequency. They were never fitted to game data. This is the central limitation, and Section 6 shows how much it mattered.

### 2.3 Outcome measures

- **Harm per settler-hour** (X24–X27): harm events divided by settler-hours alive.
- **Village output per world** (X28 onward): total trip yield, so deaths and rest slots reduce it naturally. From X31 a "home work" value h can be credited for slots at home.
- **Deaths**: per world (paired CI) and as raw totals over 300 worlds.
- **False aversion**: the share of truly safe places (or foods) a settler avoids.
- **Individuality**: Jaccard distance between settlers' avoid-sets, L1 distance between response profiles (shares armed, gear, group, evening, home), and their mean.

## 3 Methods

### 3.1 Preregistration

Each study had a registration file (`prereg/PREREG_*.md`) written before any test run. It fixed the arms, the seeds, the primary criterion, guardrails, and predictions with credences. Each file ends with a Deviations section. Changes made while building but before any run are listed there as spec decisions. Changes after seeing results are labelled POST HOC and never replace the registered numbers.

The registrations were internal logs, not entries in a public registry. A reader has to trust that the files were written when they say. We release them unchanged.

### 3.2 Seeds

Training and tuning used seeds 0–999. Each confirmatory test used a block of 300 fresh seeds that had never been used before, run once:

| study | test seeds |
|---|---|
| X24–X25 | 10000–10299 |
| X26–X28 | 20000–20299 |
| X28c (post hoc) | 30000–30299 |
| X29 | 40000–40299 |
| X30 | 50000–50299 |
| X31 | 60000–60299 |
| X32 | 70000–70299 |
| X33–X34 | 80000–80299 |
| X35 / X35b (post hoc) | 90000–90299 / 91000–91299 |
| X36 | 100000–100299 |
| X37–X39 | 110000–110299 |

X25–X28 reused the X24 or X26 test block, as their registrations state. From X28c on, every study used a new block.

### 3.3 Statistics

All arms in a study run on the same worlds with the same random streams, so comparisons are paired by world. We report the mean difference and a 95% percentile bootstrap CI over worlds (2,000 resamples). A criterion "the CI lies above 0" means the lower bound is above 0. Raw death totals are reported alongside, because deaths are rare. We made no correction for multiple comparisons. Each study had one or two primary criteria; the rest is descriptive.

### 3.4 Arms

The recurring arms are:

- **none**: no avoidance; the highest-yield option.
- **coded** (X24–X32): our *reconstruction* of hand-written rules. For trips: a dusk rule (no evening trip below 0.5 health, none in a forecast storm), a buddy rule after a predator incident, always armed at the cave, gear on mountain and savanna trips, and a village incident map (avoid a region with at least 2 incidents).
- **real** (X33 onward): the mod's actual rules, copied from its code: storm rule, hurt-dusk rule, a chance-based taste nudge, and no lasting place memory.
- **learned**: small MLPs (X24, X26) or learned components inside the counter (X27–X28).
- **bayes / B\***: a per-settler Beta-Binomial counter per (place, cause). Context multipliers divide exposure. The decision rule maximises yield minus a harm price times risk.
- **own+seen**: the counter using only a settler's own trips and what it saw, with a real-cost harm price (X28). This became the reference counter.
- **candidate** (X34): own+seen plus personality-scaled caution, a two-source rule before a place is avoided, trip-carrying gossip, the storm and dusk rules, and a response taste.

## 4 Results X24–X32 (against the reconstructed baseline)

Table 1 lists every preregistered primary outcome. The subsections give the numbers.

**Table 1. Every preregistered primary outcome, and the post hoc analyses.**

| study | question | primary criterion (as registered) | outcome | status |
|---|---|---|---|---|
| X24 | Learned food/danger MLP vs coded rules | harm CI vs coded below 0, all guardrails pass | **Pass** (base and harsh gossip) | Confirmatory |
| X24b | Tuned hand rule with the same social inputs | none | learned still lower harm | Exploratory |
| X25 P1 | Bayesian counter vs learned | bayes within 10% of learned, guardrails pass | **Pass**: prefer bayes | Confirmatory |
| X25 P2 | Individuality at ≤1.10× harm | harm ≤1.10× learned and individuality ≥ coded | **Fail**: no variant met both | Confirmatory |
| X25 P3 | Fix false region taboos | false region aversion ≤0.005 at ≤1.05× harm | **Pass** (two-source rule) | Confirmatory |
| X25 final | Untuned combination | reported vs coded and learned | fails hunger guardrail | Confirmatory (untuned) |
| X25b | Personal cap on the two-source rule | none | individuality target met; hunger still fails | Exploratory |
| X26 | Trips: learned / bayes vs coded | harm CI below 0, guardrails pass | **Fail** for both (deaths guardrail) | Confirmatory |
| X26 | Observation adds (learned vs no-observation) | CI below 0 | **Fail** | Confirmatory |
| X26b | Health-aware harm price; evidence ablation | none | bayes + health-aware passes every guardrail | Exploratory |
| X27 | Learned parts inside the counter vs B\* | beats: harm CI below 0; matches: within ±10% | **No arm beats**; L-mult and L-attr match; L-prior, L-all worse | Confirmatory |
| X27 | Observation helps the structured counter | (own − full) CI above 0 | **Fail** | Confirmatory |
| X27b | Oracle rates in B\*'s decision rule | none | more harm, not less | Exploratory |
| X28 | Real-cost price: full counter vs coded | output CI above 0, guardrails pass | **Pass** | Confirmatory |
| X28 | full vs B\*-old | output CI above 0 | **Fail** | Confirmatory |
| X28 | Exploration identifies response effects | all six within ±30% | **Fail** (5 of 6) | Confirmatory |
| X28 | Learned multipliers match full | within ±5% | **Pass** | Confirmatory |
| X28c | Fresh seeds, 12 and 60 days | none | counter gains hold; storms walked into | Exploratory |
| X29 | MAP-Elites village vs CTS random | output > coded, deaths not above, individuality ≥ CTS random | **Fail** (individuality) | Confirmatory |
| X29b | Elite vs homogeneous deaths | none | elites die more at 60 days | Exploratory |
| X30 | Storm/dusk rules + style 0.15 | 12-day output non-inferior (≥ −3% of own+seen) | **Fail**; deaths, storms, profile pass | Confirmatory |
| X31 | "Go by day" planner | output CI above 0; deaths ≤; evening share −0.05 | **Fail** (1 and 3); deaths pass | Confirmatory |
| X32 | Trip-carrying gossip | beats old gossip; beats own+seen | **Pass** (both) | Confirmatory |
| X33 | Real rules vs reconstruction | descriptive | real dies far more | Confirmatory (descriptive) |
| X34 | Combined candidate vs real rules | 12-day output CI above 0; deaths; false aversion ≤0.10 | **Pass** | Confirmatory |
| X35 | Protected worlds | none | gain shrinks to ~1–3% or negative | Exploratory |
| X35b | Red-team checks | none | oracle knowledge and health pricing inflate parts of the gain | Exploratory |
| Soaks | In-game storm-rule cost | none | no measurable cost; 0 deaths | Exploratory |
| X36 | Day jobs wait for morning | 60-day output CI not below 0 and harms CI below 0 | **Pass** (both bases, both worlds) | Confirmatory |
| X37 | Trip gossip with day jobs | output not below 0, lower false aversion, deaths ≤ | **Pass** | Confirmatory |
| X38 | Owl exemption restores night-owl signal | ≥ halfway back, keeps ≥80% of harm saving | **Moot**: day jobs did not lower the signal | Confirmatory |
| X39 | Last-3-harms memory, "visible learning" | visibility ≥ +0.10; output CI not below 0; harms not up | **Fail** on output | Confirmatory |

### 4.1 X24: a learned food/danger module beats coded rules (Confirmatory)

Two small MLPs estimated the chance that a food type or region was harmful, from a settler's own, seen and told evidence. They were trained on 400 worlds and tested on 300.

Harm per settler-hour was {{x24/arms/base/learned/primary[0]:4}} for learned against {{x24/arms/base/coded/primary[0]:4}} for coded. The paired difference was {{x24/diffs/base/learned-coded/primary[0]:5}} {{x24/diffs/base/learned-coded/primary[1]:5}}. Deaths per world fell from {{x24/arms/base/coded/deaths[0]}} to {{x24/arms/base/learned/deaths[0]}}. Work was {{x24/guard/base/work_ratio[0]:3}} of coded's, within the guardrail. Under harsh gossip (half the tellers unreliable) the difference was {{x24/diffs/harsh/learned-coded/primary[0]:5}} {{x24/diffs/harsh/learned-coded/primary[1]:5}}.

Observation mattered: the no-observation variant reached only {{x24/arms/base/noobs/primary[0]:4}} (learned minus no-observation {{x24/diffs/base/learned-noobs/primary[0]:5}} {{x24/diffs/base/learned-noobs/primary[1]:5}}). Learned settlers wrongly avoided fewer safe foods than coded ({{x24/arms/base/learned/fa_food[0]:3}} vs {{x24/arms/base/coded/fa_food[0]:3}}) but more safe regions ({{x24/arms/base/learned/fa_reg[0]:3}} vs {{x24/arms/base/coded/fa_reg[0]:3}}). They were less individual than coded settlers ({{x24/arms/base/learned/indiv[0]}} vs {{x24/arms/base/coded/indiv[0]}}): shared information makes settlers agree.

**X24b (Exploratory).** We gave a hand-tuned threshold rule the same social inputs. Tuned only against harm, it reached {{x24b/test/base/coded_social/primary:5}}, close to learned, but only by tabooing {{x24b/test/base/coded_social/fa_food:3}} of safe foods, with a hungry share of {{x24b/test/base/coded_social/hungry:3}}. Held to the hunger limit, the best hand rule reached {{x24b2/test/base/coded_social/primary:5}}. The learned module's advantage was calibration: weighing clean meals against blame.

### 4.2 X25: a Beta-Binomial counter matches the MLP (Confirmatory)

We built the calibrated alternative directly: a per-settler Beta-Binomial counter with weighted own, seen and told evidence, tuned on training worlds. Its harm minus learned's was {{x25/part1/test/base/bayes_minus_learned[0]:5}} {{x25/part1/test/base/bayes_minus_learned[1]:5}}, inside the 10% margin, with all guardrails passing. Verdict: prefer the counter, which is inspectable and ships no weights. It shunned more safe foods ({{x25/part1/test/base/bayes/fa_food[0]:3}} vs {{x25/part1/test/base/learned/fa_food[0]:3}}).

**Part 2 failed.** We added per-settler temperament: caution (C), trust in gossip (T), self-reliance (S) and a personal prior (P). No variant met both targets (harm ≤ 1.10× learned and individuality ≥ coded's {{x25/part2/coded_indiv:3}}). The best trade-off, I-CTS, gave individuality {{x25/part2/variants/I-CTS/indiv[0]}} at {{x25/part2/variants/I-CTS/harm_ratio:3}}× harm. I-CTSP reached {{x25/part2/variants/I-CTSP/indiv[0]}}, but at {{x25/part2/variants/I-CTSP/harm_ratio:3}}× harm, and most of its "individuality" was cautious settlers shunning safe regions (false region aversion {{x25/part2/variants/I-CTSP/fa_reg[0]:3}}).

**Part 3 passed.** All {{x25/part3/diagnosis_learned/real incident there}} false region taboos at day 10 came from a single real incident in a safe region, not from unreliable gossip. Requiring two independent sources before a region is avoided ("R-reevid") cut false region aversion to {{x25/part3/variants/R-reevid/fa_reg[0]:4}} at {{x25/part3/variants/R-reevid/harm_ratio:3}}× harm.

The untuned final combination (counter + CTS + two-source) gave individuality {{x25/final/results/base/combo/indiv[0]}} at {{x25/final/results/base/harm_ratio:3}}× learned's harm, but failed the hunger guardrail (hungry share {{x25/final/results/base/combo/hungry[0]:4}} vs coded's {{x25/final/results/base/coded/hungry[0]:4}}). **X25b (Exploratory)** fixed a design flaw in the two-source cap; the counter then met the individuality target ({{x25b/base bayes+CTS+reevid_personal/summ/indiv[0]}}) but still failed hunger.

### 4.3 X26: trips and threats; the end-to-end MLP fails (Confirmatory)

The human director redirected the line to trips, because food rarely harms settlers in the game. The trip village is described in Section 2.2. The coded rules mattered: they cut harm by a share of {{x26/verdicts/coded_vs_none_reduction:3}} against no rules.

| arm | harm / settler-hour | deaths / world | yield ratio vs coded |
|---|---|---|---|
| coded | {{x26/arms/coded/harm[0]:5}} | {{x26/arms/coded/deaths[0]}} | 1 |
| learned (MLP) | {{x26/arms/learned/harm[0]:5}} | {{x26/arms/learned/deaths[0]}} | {{x26/guard/learned/yld_ratio[0]:3}} |
| bayes | {{x26/arms/bayes/harm[0]:5}} | {{x26/arms/bayes/deaths[0]}} | {{x26/guard/bayes/yld_ratio[0]:3}} |

Neither engine passed. Learned had *more* harm than coded ({{x26/contrasts/learned-coded[0]:5}} {{x26/contrasts/learned-coded[1]:5}}). Bayes had less harm ({{x26/contrasts/bayes-coded[0]:5}} {{x26/contrasts/bayes-coded[1]:5}}) and more yield, but failed the deaths guardrail. Observation added nothing to learned ({{x26/contrasts/learned-noobs[0]:5}} {{x26/contrasts/learned-noobs[1]:5}}).

**X26b (Exploratory).** Two diagnostics:
- *The MLP ignored its evidence.* With every evidence input zeroed, its harm changed by {{x26b/learned - learned_zeroed (harm)[0]:5}} {{x26b/learned - learned_zeroed (harm)[1]:5}}. It had learned a biome-and-context prior, not a memory.
- *The coded rules win on deaths because they are health-aware.* A hurt settler stays home. When we added a health-aware harm price (a large extra cost when one more harm would kill), bayes kept its harm cut ({{x26b/bayes + health-aware/harm_vs_coded[0]:5}} {{x26b/bayes + health-aware/harm_vs_coded[1]:5}}), matched coded on deaths ({{x26b/bayes + health-aware/deaths_vs_coded[0]:3}} {{x26b/bayes + health-aware/deaths_vs_coded[1]:3}}) and kept a yield ratio of {{x26b/bayes + health-aware/yld_ratio[0]:3}}.

The lesson we drew was that learned components should sit inside a structured estimator, not replace it.

### 4.4 X27: learned parts inside the counter only match it (Confirmatory)

B\* is the counter with health-aware pricing, temperament and the two-source rule. Its priors and threat multipliers were the generator's own values: designer knowledge. We replaced each with a component fitted from trip outcomes only.

| learned part | harm minus B\* [95% CI] | verdict |
|---|---|---|
| L-attr (evidence weights) | {{x27/settings/base/table/L-attr/vs_Bstar[0]:5}} {{x27/settings/base/table/L-attr/vs_Bstar[1]:5}} | matches |
| L-mult (context multipliers) | {{x27/settings/base/table/L-mult/vs_Bstar[0]:5}} {{x27/settings/base/table/L-mult/vs_Bstar[1]:5}} | matches |
| L-prior (biome priors) | {{x27/settings/base/table/L-prior/vs_Bstar[0]:5}} {{x27/settings/base/table/L-prior/vs_Bstar[1]:5}} | worse |
| L-all (all three) | {{x27/settings/base/table/L-all/vs_Bstar[0]:5}} {{x27/settings/base/table/L-all/vs_Bstar[1]:5}} | worse |

No learned part beat B\*. L-mult recovered the night, storm and group effects but could not identify the armed and gear effects at all, fitting them as having no effect. Under the training policies those responses never varied within a region, so outcomes carried no information about them. The attribution fit put full weight on what a settler saw and zero weight on gossip. Gossip reported harms without the trips behind them, so it only inflated estimates.

Observation did not help the counter either: own-only minus full was {{x27/settings/base/observation/B* (own - full)[0]:5}} {{x27/settings/base/observation/B* (own - full)[1]:5}}. This was not for lack of witnesses: a share of {{x27/settings/base/witness_Bstar/seen_share:3}} of harms was seen by another settler, and {{x27/settings/base/witness_Bstar/told_share:3}} was gossiped.

**X27b (Exploratory).** Feeding B\*'s decision rule the *true* rates raised harm by {{x27b/oracle_minus_Bstar_harm[0]:5}} {{x27b/oracle_minus_Bstar_harm[1]:5}}, and deaths per world from {{x27b/Bstar[1]}} to {{x27b/oracle[1]}}. Better information was spent on going out more, because the harm price undervalued harm. B\* won partly because its estimates were biased upward. The binding constraint was the price, not the estimator.

### 4.5 X28: a real-cost price, the value of information, and exploration (Confirmatory)

X28 priced each harm at its real cost: a lost rest slot, plus the settler's remaining output times the chance of dying. The primary measure became total village output.

| arm | output / world | vs coded [95% CI] | deaths / world |
|---|---|---|---|
| coded | {{x28/table/coded/out:1}} | — | {{x28/table/coded/deaths:3}} |
| B\*-old (X27 price) | {{x28/table/B*-old/out:1}} | {{x28/table/B*-old/out_vs_coded[0]:1}} {{x28/table/B*-old/out_vs_coded[1]:1}} | {{x28/table/B*-old/deaths:3}} |
| full (own + seen + told + map) | {{x28/table/full/out:1}} | {{x28/table/full/out_vs_coded[0]:1}} {{x28/table/full/out_vs_coded[1]:1}} | {{x28/table/full/deaths:3}} |
| own+seen | {{x28/table/own+seen/out:1}} | {{x28/table/own+seen/out_vs_coded[0]:1}} {{x28/table/own+seen/out_vs_coded[1]:1}} | {{x28/table/own+seen/deaths:3}} |
| own | {{x28/table/own/out:1}} | {{x28/table/own/out_vs_coded[0]:1}} {{x28/table/own/out_vs_coded[1]:1}} | {{x28/table/own/deaths:3}} |
| oracle (true rates) | {{x28/table/oracle/out:1}} | {{x28/table/oracle/out_vs_coded[0]:1}} {{x28/table/oracle/out_vs_coded[1]:1}} | {{x28/table/oracle/deaths:3}} |

The full counter beat coded (pass) but not B\*-old ({{x28/full_vs_old[0]:1}} {{x28/full_vs_old[1]:1}}; fail).

The value-of-information ladder was the most useful result. Adding what a settler saw to its own evidence was worth {{x28/ladder/own+seen - own[0]:1}} {{x28/ladder/own+seen - own[1]:1}}, the first positive value of observation in the line. Adding gossip and the village map *cost* {{x28/ladder/full - own+seen[0]:1}} {{x28/ladder/full - own+seen[1]:1}}. The oracle failed the death guardrail: even a real-cost one-trip price underprices risks that compound across trips.

With 30% random responses in the training data (exploration), the armed and gear effects became identifiable. Five of six landed within ±30% of the truth; cold gear came out at {{x28/fit/recovery/cold gear/learned:3}} against {{x28/fit/recovery/cold gear/designer:3}}, just outside. The criterion "all six" failed. Learned multipliers from exploration matched the full counter ({{x28/lmult_vs_full[0]:1}} {{x28/lmult_vs_full[1]:1}}).

**X28c (Exploratory).** On fresh seeds, the gains held at 12 days and grew at 60 days: own+seen gained {{x28c/60 days/own+seen/out_vs_coded[0]:0}} {{x28c/60 days/own+seen/out_vs_coded[1]:0}} over coded, with {{x28c/60 days/own+seen/deaths_total}} deaths against coded's {{x28c/60 days/coded/deaths_total}}. Coded's village map accumulated false alarms (false aversion {{x28c/60 days/coded/false_aversion}} at 60 days). Two gaps were confirmed: every counter arm walked into forecast storms ({{x28c/60 days/own+seen/storm_harms_total}} storm harms for own+seen against 0 for coded), and none ever chose to wait for daylight.

### 4.6 X29: MAP-Elites individuality fails and selects death-prone settlers (Confirmatory)

We searched four per-settler genes (caution, health weight, trust, weight on what it saw) with MAP-Elites over two behaviour descriptors, boldness and social reliance. Each genome was evaluated as a homogeneous village on 20 fixed training worlds of 12 days. Coverage was {{x29/coverage}} and {{x29/n_feasible_evals}} of 2,000 evaluations were feasible. We built a village of 8 diverse elites.

The village beat coded on output ({{x29/table/elite village/out12_vs_coded[0]:1}} {{x29/table/elite village/out12_vs_coded[1]:1}}) and passed the death guardrails. It failed the primary individuality criterion: individuality minus random temperaments was {{x29/contrasts/elite - CTS random: indiv (12d)[0]:3}} {{x29/contrasts/elite - CTS random: indiv (12d)[1]:3}}. It also bought nothing over the homogeneous counter on output ({{x29/contrasts/elite - B* homogeneous: output (12d)[0]:1}} {{x29/contrasts/elite - B* homogeneous: output (12d)[1]:1}}).

**X29b (Exploratory).** Over 60 days the elite village died {{x29b/60d/elite_deaths}} times against {{x29b/60d/hom_deaths}} for the homogeneous counter ({{x29b/60d/diff_per_world[0]:3}} {{x29b/60d/diff_per_world[1]:3}} per world). The search was death-blind. On its training worlds coded had {{x29/coded_train/deaths}} deaths, so the feasibility limit admitted genomes with twice the base death rate, and 12-day games rarely show the difference. Half the elites had low health genes. The descriptors also largely re-measured the genes, so full coverage said little.

### 4.7 X30: storm and dusk rules plus response taste (Confirmatory; primary failed)

X30 added two hard rules to the own+seen counter (no trip in a forecast storm; no evening trip below 0.5 health) and a per-settler taste for going armed, with gear, in a group, or in the evening, at strength 0.15 (primary) or 0.3.

The primary arm cost {{x30/12 days/+rules+style0.15/out_vs_ownseen[0]:1}} {{x30/12 days/+rules+style0.15/out_vs_ownseen[1]:1}} output at 12 days ({{pct/x30_rules_style015_vs_ownseen_12:1}}%), failing the −3% non-inferiority bar. Almost all of the cost came from the storm rule; style cost {{=x30/12 days/+rules+style0.15/out - x30/12 days/+rules/out}} relative to rules alone. Under our assumed rates a storm trip is mostly a minor injury plus a full yield, so walking into storms "paid".

The other criteria passed. 60-day deaths fell from {{x30/60 days/own+seen/deaths_total}} to {{x30/60 days/+rules+style0.15/deaths_total}}; storm harms were 0; profile individuality rose ({{x30/12 days/+rules+style0.15/profL1_vs_ownseen[0]:4}} {{x30/12 days/+rules+style0.15/profL1_vs_ownseen[1]:4}} at 12 days, less than predicted). Style 0.3 raised it more ({{x30/12 days/+rules+style0.3/profL1_vs_ownseen[0]:4}}) for little extra output cost. Evening trip share stayed at {{x30/60 days/+rules+style0.15/evening_share:3}}: nobody waited for morning.

### 4.8 X31: a "go by day" planner fails (Confirmatory)

In the mod, a settler not on a trip does home work. X31 credited home slots with h times the mean trip yield (h = 0.5 primary, 0.25 sensitivity) and let the counter compare an evening trip with home work.

The planner cost output against rules alone: {{x31_h0.5/12 days/+rules+planner/out_vs_rules[0]:1}} {{x31_h0.5/12 days/+rules+planner/out_vs_rules[1]:1}} at 12 days (criterion 1 fail) and {{x31_h0.5/60 days/+rules+planner/out_vs_rules[0]:1}} {{x31_h0.5/60 days/+rules+planner/out_vs_rules[1]:1}} at 60 days. 60-day deaths were {{x31_h0.5/60 days/+rules+planner/deaths_total}} against {{x31_h0.5/60 days/+rules/deaths_total}} (criterion 2 pass; at h = 0.25 it failed, {{x31_h0.25/60 days/+rules+planner/deaths_total}} vs {{x31_h0.25/60 days/+rules/deaths_total}}). Evening share barely moved ({{x31_h0.5/60 days/+rules/evening_share:3}} to {{x31_h0.5/60 days/+rules+planner/evening_share:3}}; criterion 3 fail). Settlers dealt with dusk by choosing a different place, not by waiting.

A secondary finding mattered later. Once home work had value, the storm rule's cost shrank: own+seen out-produced +rules by only {{x31_h0.5/12 days/own+seen/out_vs_rules[0]:1}} at 12 days with h = 0.5 (output about {{x31_h0.5/12 days/+rules/out:0}}), and by {{x31_h0.25/12 days/own+seen/out_vs_rules[0]:1}} with h = 0.25. Most of X30's storm cost came from counting a home slot as worth nothing.

### 4.9 X32: gossip that carries trips helps (Confirmatory)

X28's gossip passed on bare harms, so it could only raise risk estimates. X32 made each settler tell the others about every trip it made, harmed or not, and listeners skipped trips they had seen themselves.

Trip gossip beat old gossip by {{x32/12 days/+trip gossip/out_vs_oldgossip[0]:1}} {{x32/12 days/+trip gossip/out_vs_oldgossip[1]:1}} at 12 days, and beat no gossip by {{x32/12 days/+trip gossip/out_vs_ownseen[0]:1}} {{x32/12 days/+trip gossip/out_vs_ownseen[1]:1}}, with 60-day deaths {{x32/60 days/+trip gossip/deaths_total}} against {{x32/60 days/own+seen/deaths_total}}. Both criteria passed. At 60 days output was level ({{x32/60 days/+trip gossip/out_vs_ownseen[0]:1}} {{x32/60 days/+trip gossip/out_vs_ownseen[1]:1}}). False aversion at 60 days was {{x32/60 days/+trip gossip/false_aversion:3}} with trip gossip, {{x32/60 days/own+seen/false_aversion:3}} without, and {{x32/60 days/+old gossip/false_aversion:3}} with old gossip. Old gossip cut deaths ({{x32/60 days/+old gossip/deaths_total}}) only by keeping settlers home, at a cost of {{x32/60 days/+old gossip/out_vs_ownseen[0]:1}} output.

So X28's "gossip hurts" was an artefact of what the gossip carried.

## 5 The real baseline and the combined candidate (X33–X34)

### 5.1 X33: the real rules (Confirmatory, descriptive)

Until X33, "coded" was our reconstruction of what hand rules might do. X33 read the mod's actual decision code, at a pinned commit, and copied its trip rules into a `real` arm: the storm rule, the hurt-dusk rule, the chance-based taste nudge, and the 240-second reflex, which is far shorter than a simulated slot. The real code had no lasting place memory, did not arm settlers for caves, and did not gear them for mountains.

| arm (60 days, 300 villages) | output | vs real | deaths (total) | false aversion |
|---|---|---|---|---|
| real (the mod's rules) | {{x33_x34/60 days/real/out:1}} | — | {{x33_x34/60 days/real/deaths_total}} | {{x33_x34/60 days/real/false_aversion:3}} |
| coded (our reconstruction) | {{x33_x34/60 days/coded (reconstructed)/out:1}} | {{x33_x34/60 days/coded (reconstructed)/out_vs_real[0]:0}} | {{x33_x34/60 days/coded (reconstructed)/deaths_total}} | {{x33_x34/60 days/coded (reconstructed)/false_aversion:3}} |
| own+seen (X28 counter) | {{x33_x34/60 days/own+seen/out:1}} | {{x33_x34/60 days/own+seen/out_vs_real[0]:0}} | {{x33_x34/60 days/own+seen/deaths_total}} | {{x33_x34/60 days/own+seen/false_aversion:3}} |
| **candidate** | {{x33_x34/60 days/candidate/out:1}} | {{x33_x34/60 days/candidate/out_vs_real[0]:0}} | {{x33_x34/60 days/candidate/deaths_total}} | {{x33_x34/60 days/candidate/false_aversion:3}} |

The registered prediction that the real rules would die *less* than our reconstruction was wrong. In this simulator they died far more. Every earlier comparison "vs coded" had used a stronger baseline than the real mod.

### 5.2 X34: the combined candidate (Confirmatory)

The candidate combined the danger counter with a real-cost price, personality-scaled caution, the two-source rule, trip gossip, the storm and dusk rules, and a response taste at 0.3.

All registered criteria passed:
- 12-day output vs real: {{x33_x34/12 days/candidate/out_vs_real[0]:1}} {{x33_x34/12 days/candidate/out_vs_real[1]:1}} (+{{pct/x34_cand_vs_real_12:1}}%); 60 days: {{x33_x34/60 days/candidate/out_vs_real[0]:0}} {{x33_x34/60 days/candidate/out_vs_real[1]:0}} (+{{pct/x34_cand_vs_real_60:1}}%).
- 60-day deaths: {{x33_x34/60 days/candidate/deaths_total}} vs {{x33_x34/60 days/real/deaths_total}}; per world {{x33_x34/60 days/candidate/deaths_vs_real[0]:2}} {{x33_x34/60 days/candidate/deaths_vs_real[1]:2}}.
- False aversion {{x33_x34/60 days/candidate/false_aversion:3}}, under the 0.10 cap.

The registered ablations (Exploratory reading):

| 60 days | output | deaths | false aversion | profile L1 |
|---|---|---|---|---|
| candidate | {{x33_x34/60 days/candidate/out:1}} | {{x33_x34/60 days/candidate/deaths_total}} | {{x33_x34/60 days/candidate/false_aversion:3}} | {{x33_x34/60 days/candidate/indiv_profL1:3}} |
| − gossip | {{x33_x34/60 days/cand-gossip/out:1}} | {{x33_x34/60 days/cand-gossip/deaths_total}} | {{x33_x34/60 days/cand-gossip/false_aversion:3}} | {{x33_x34/60 days/cand-gossip/indiv_profL1:3}} |
| − taste | {{x33_x34/60 days/cand-taste/out:1}} | {{x33_x34/60 days/cand-taste/deaths_total}} | {{x33_x34/60 days/cand-taste/false_aversion:3}} | {{x33_x34/60 days/cand-taste/indiv_profL1:3}} |
| − rules | {{x33_x34/60 days/cand-rules/out:1}} | {{x33_x34/60 days/cand-rules/deaths_total}} | {{x33_x34/60 days/cand-rules/false_aversion:3}} | {{x33_x34/60 days/cand-rules/indiv_profL1:3}} |

The rules bought most of the death cut against the counter alone. Gossip roughly halved wrongly avoided places. Taste raised profile individuality but cost output, and in this run, deaths.

At this point the natural conclusion was: "the biggest lever for the mod is a lasting per-settler danger memory". It accounted for most of the drop from {{x33_x34/60 days/real/deaths_total}} to {{x33_x34/60 days/own+seen/deaths_total}} deaths. The next section shows why we did not ship it.

## 6 Faithfulness audit (Exploratory)

### 6.1 Inventory: protections the simulator lacked

After X34 we read the mod's code again, this time asking what protects a settler that the simulator did not model. The inventory found:

- **Reflexes:** flee (a 24-block sprint) or fight; a shield guard; armour and shield damage reduction; putting armour on after being hurt.
- **Healing:** bandages and poultices below 70% and 50% health; healing from food.
- **Hunting limits:** weak settlers do not hunt prey that fights back; big game needs high health and a weapon.
- **Path safety:** lava excluded, drop limits and fall costs, drowning and air handling, a safe-drop rule for escapes.
- **Night and warmth:** settlers go to bed at night; a warmth ladder.
- **Help:** warnings and rescue between settlers.
- **Trip choice:** destinations are chosen nearest-first, not by a yield softmax. No step compares whole trips.

These would protect the candidate too, because it would sit on top of the same mod. The fair test is a world where they apply to every arm. The last item, nearest-first choice, also means our real arm's destination model was a simplification that the registration should have listed.

### 6.2 X35: protected worlds

X35 (fresh seeds, post hoc) scaled creature harms by PROT (flee, fight, armour), falls and drowning by ENV (pathfinding), and added healing per slot HEAL, for all arms.

| world | real deaths, 60 d | candidate deaths, 60 d | output vs real, 12 d | output vs real, 60 d |
|---|---|---|---|---|
| as X34 (HEAL .05, PROT 1, ENV 1) | {{x35/as X34, 60 days/real/deaths_total}} | {{x35/as X34, 60 days/candidate/deaths_total}} | {{x35/as X34, 12 days/candidate/out_vs_real[0]:1}} {{x35/as X34, 12 days/candidate/out_vs_real[1]:1}} | {{x35/as X34, 60 days/candidate/out_vs_real[0]:0}} {{x35/as X34, 60 days/candidate/out_vs_real[1]:0}} |
| moderate (HEAL .10, PROT .5, ENV .5) | {{x35/moderate, 60 days/real/deaths_total}} | {{x35/moderate, 60 days/candidate/deaths_total}} | {{x35/moderate, 12 days/candidate/out_vs_real[0]:1}} {{x35/moderate, 12 days/candidate/out_vs_real[1]:1}} ({{pct/x35_mod_cand_vs_real_12:1}}%) | {{x35/moderate, 60 days/candidate/out_vs_real[0]:0}} {{x35/moderate, 60 days/candidate/out_vs_real[1]:0}} ({{pct/x35_mod_cand_vs_real_60:1}}%) |
| strong (HEAL .20, PROT .25, ENV .25) | {{x35/strong, 60 days/real/deaths_total}} | {{x35/strong, 60 days/candidate/deaths_total}} | **{{x35/strong, 12 days/candidate/out_vs_real[0]:1}} {{x35/strong, 12 days/candidate/out_vs_real[1]:1}}** ({{pct/x35_strong_cand_vs_real_12:1}}%) | {{x35/strong, 60 days/candidate/out_vs_real[0]:0}} {{x35/strong, 60 days/candidate/out_vs_real[1]:0}} ({{pct/x35_strong_cand_vs_real_60:1}}%) |

With moderate protection the real rules lose about {{x35/moderate, 60 days/real/deaths_total}} settlers per 300 villages in 60 days, and the counter's output gain falls to {{pct/x35_mod_cand_vs_real_12:1}}% at 12 days and {{pct/x35_mod_cand_vs_real_60:1}}% at 60 days. With strong protection there are no deaths to prevent, and the counter's caution costs output over 12 days. The counter helps in proportion to how often trips really hurt and kill.

The taste component, which seemed to cost deaths in X34, did not show that cost here (as-X34 world: {{x35/as X34, 60 days/candidate/deaths_total}} deaths with taste, {{x35/as X34, 60 days/cand-taste/deaths_total}} without). Without taste the candidate produced more in every world. We read taste as costing a few percent of output, with an unclear effect on deaths.

### 6.3 Independent red team

A second Claude instance reviewed the simulation files, without access to the mod's source. Its main points:

1. **Oracle knowledge.** The candidate's priors were the generator's true means, and its multipliers were exact.
2. **Confound.** Health-aware pricing was bundled with the memory, so "memory is the lever" was not isolated.
3. **Asymmetric baseline.** The real arm went out by day at any health, while the mod has wound care.
4. **Mechanism.** The whole output gain was harms avoided, not smarter trips.
5. **Measurement.** False aversion was measured with a threshold, not with the decision rule, so it is only a proxy.
6. **Omission.** Nearest-first destination choice should have been in the registered simplifications.

### 6.4 X35b: the red team's checks

X35b (fresh seeds, post hoc) added a hurt gate to the real arm (stay home below 0.5 health, standing in for wound care) and two candidate variants: one without health pricing, and one with wrong priors (×0.5) and flattened multipliers.

| world, length | real + hurt gate: deaths | candidate: output vs gated real (deaths) | no health price (deaths) | wrong priors + multipliers (deaths) |
|---|---|---|---|---|
| as X34, 12 d | {{x35b/as X34, 12 days/real+hurt_gate/deaths}} | {{x35b/as X34, 12 days/candidate/vs_real_gate[0]:1}} {{x35b/as X34, 12 days/candidate/vs_real_gate[1]:1}} ({{x35b/as X34, 12 days/candidate/deaths}}) | {{x35b/as X34, 12 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/as X34, 12 days/cand no health price/deaths}}) | {{x35b/as X34, 12 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/as X34, 12 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/as X34, 12 days/cand wrong priors+mults/deaths}}) |
| as X34, 60 d | {{x35b/as X34, 60 days/real+hurt_gate/deaths}} | {{x35b/as X34, 60 days/candidate/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/candidate/deaths}}) | {{x35b/as X34, 60 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/cand no health price/deaths}}) | {{x35b/as X34, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} ({{x35b/as X34, 60 days/cand wrong priors+mults/deaths}}) |
| moderate, 12 d | {{x35b/moderate, 12 days/real+hurt_gate/deaths}} | {{x35b/moderate, 12 days/candidate/vs_real_gate[0]:1}} {{x35b/moderate, 12 days/candidate/vs_real_gate[1]:1}} ({{x35b/moderate, 12 days/candidate/deaths}}) | {{x35b/moderate, 12 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/moderate, 12 days/cand no health price/deaths}}) | {{x35b/moderate, 12 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/moderate, 12 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/moderate, 12 days/cand wrong priors+mults/deaths}}) |
| moderate, 60 d | {{x35b/moderate, 60 days/real+hurt_gate/deaths}} | {{x35b/moderate, 60 days/candidate/vs_real_gate[0]:1}} {{x35b/moderate, 60 days/candidate/vs_real_gate[1]:1}} ({{x35b/moderate, 60 days/candidate/deaths}}) | {{x35b/moderate, 60 days/cand no health price/vs_real_gate[0]:1}} ({{x35b/moderate, 60 days/cand no health price/deaths}}) | {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}} {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[1]:1}} ({{x35b/moderate, 60 days/cand wrong priors+mults/deaths}}) |

Three readings:

- **The hurt gate** roughly halved the real arm's deaths in the unprotected world ({{x35b/as X34, 60 days/real/deaths}} to {{x35b/as X34, 60 days/real+hurt_gate/deaths}}) at a small output cost. It did not close the gap.
- **Memory vs health pricing.** Output gains and harm cuts were the same with health pricing switched off (60-day harms per village: real {{x35b/as X34, 60 days/real/harms_per_village:1}}, candidate {{x35b/as X34, 60 days/candidate/harms_per_village:1}}, without health pricing {{x35b/as X34, 60 days/cand no health price/harms_per_village:1}}). But deaths rose from {{x35b/as X34, 60 days/candidate/deaths}} to {{x35b/as X34, 60 days/cand no health price/deaths}} without it. So "memory drives the harm and output gain" survives; "memory drives most of the death cut" does not.
- **Oracle priors.** With wrong priors and multipliers, the 60-day gain in the unprotected world fell from {{x35b/as X34, 60 days/candidate/vs_real_gate[0]:1}} to {{x35b/as X34, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}}, and under moderate protection from {{x35b/moderate, 60 days/candidate/vs_real_gate[0]:1}} to {{x35b/moderate, 60 days/cand wrong priors+mults/vs_real_gate[0]:1}}. At 12 days under moderate protection it was no longer distinguishable from zero. Priors fitted to real logs would matter.

### 6.5 Facts from the real game

**Storm frequency.** The game's temporal stability system draws the gap between storms uniformly, in game days: rare {{soak_summary/storm_gap_days/rare}}; sometimes {{soak_summary/storm_gap_days/sometimes}} (the default for the standard survival mode); often {{soak_summary/storm_gap_days/often}}; very often {{soak_summary/storm_gap_days/veryoften}}. Our simulator used 4–6 days, about "very often". At the default, the storm rule's cost should be several times smaller than we simulated. That is a scaling argument, not a run.

**Harm data.** The mod's navigation log from ordinary play ({{soak_summary/play_logs/nav_log_MB}} MB) held {{soak_summary/play_logs/death_records}} death record. A separate oddities log held {{soak_summary/play_logs/hurt_by_fall}} hurt-by-fall events. There was no trip harm log. Real trip deaths look rare, which places the game nearer the moderate-to-strong worlds of X35 than the as-X34 world.

**In-game soaks.** The mod-side workstream ran a storm-cost soak script: one world seed (1234), 3 settlers, storms set to "often", once with the storm rule off and twice with it on. We only scored the logs.

| run | length (s) | deaths | falls | storm holds | successful actions, first 1,145 s | successful actions, first 2,139 s |
|---|---|---|---|---|---|---|
| storm rule off | {{soak_summary/storm_off/seconds}} | {{soak_summary/storm_off/deaths}} | {{soak_summary/storm_off/falls}} | — | {{soak_summary/storm_off/ok_actions_1145s}} | {{soak_summary/storm_off/ok_actions_2139s}} |
| storm rule on, run 1 | {{soak_summary/storm_on_run1/seconds}} | {{soak_summary/storm_on_run1/deaths}} | {{soak_summary/storm_on_run1/falls}} | {{soak_summary/storm_on_run1/storm_holds}} | {{soak_summary/storm_on_run1/ok_actions_1145s}} | — |
| storm rule on, run 2 | {{soak_summary/storm_on_run2/seconds}} | {{soak_summary/storm_on_run2/deaths}} | {{soak_summary/storm_on_run2/falls}} | {{soak_summary/storm_on_run2/storm_holds}} | {{soak_summary/storm_on_run2/ok_actions_1145s}} | {{soak_summary/storm_on_run2/ok_actions_2139s}} |

Both storm-on runs ended early; this was later traced to a server crash, not to the rule. Storm holds count the rule's re-checks (every 60 s), not distinct trips. In run 2 one wolf caused {{soak_summary/storm_on_run2/flees_from_one_wolf}} of {{soak_summary/storm_on_run2/flees}} flees, an event the storm-off run did not have.

The comparisons point in opposite directions: in the first 1,145 s, both storm-on runs completed fewer actions than storm-off; over 2,139 s, run 2 completed more. Run-to-run noise (wolves, path luck) swamps any cost of a few percent. **The single-seed soaks cannot detect the storm rule's cost.** They show only that deaths were 0 in all three runs and that ordinary trip harm was minor falls. Measuring a few-percent cost would need several seeds per arm and runs that finish.

The real-game evidence is thin: three short soaks on one seed, one play log, and code reading. It is consistent with the protected worlds; it does not measure them.

## 7 What shipped and follow-ups (X36–X39)

### 7.1 What shipped

The mod's main branch now has the storm rule, the hurt-dusk rule, the response-taste nudge (a chance-based form that can only add a weapon, food or company, or put an evening trip off, never remove protection), and day jobs (X36). It has no danger counter.

### 7.2 X36: day jobs wait for morning (Confirmatory)

X31 suggested that "go by day" belongs to jobs, not to a home-vs-trip comparison. In X36, a day job (hunting, far foraging or mining in forest, savanna, mountain or cave) is deferred in the evening, and the settler does an anytime job (fields, fishing) instead.

| moderate world, 60 days | output | deaths | harms / village |
|---|---|---|---|
| real | {{x36/moderate, 60 days/real/out:1}} | {{x36/moderate, 60 days/real/deaths}} | {{x36/moderate, 60 days/real/harms:1}} |
| real + day jobs | {{x36/moderate, 60 days/real+dayjobs/out:1}} | {{x36/moderate, 60 days/real+dayjobs/deaths}} | {{x36/moderate, 60 days/real+dayjobs/harms:1}} |
| counter (+rules) | {{x36/moderate, 60 days/+rules/out:1}} | {{x36/moderate, 60 days/+rules/deaths}} | {{x36/moderate, 60 days/+rules/harms:1}} |
| counter + day jobs | {{x36/moderate, 60 days/+rules+dayjobs/out:1}} | {{x36/moderate, 60 days/+rules+dayjobs/deaths}} | {{x36/moderate, 60 days/+rules+dayjobs/harms:1}} |

For the real rules, day jobs changed output by {{x36/moderate, 60 days/real+dayjobs/out_vs_base[0]:1}} {{x36/moderate, 60 days/real+dayjobs/out_vs_base[1]:1}} and harms by {{x36/moderate, 60 days/real+dayjobs/harm_vs_base[0]:1}} {{x36/moderate, 60 days/real+dayjobs/harm_vs_base[1]:1}} per village ({{pct/x36_mod_real_dj_harms_60:1}}%). For the counter: output {{x36/moderate, 60 days/+rules+dayjobs/out_vs_base[0]:1}} {{x36/moderate, 60 days/+rules+dayjobs/out_vs_base[1]:1}}, harms {{x36/moderate, 60 days/+rules+dayjobs/harm_vs_base[0]:1}} {{x36/moderate, 60 days/+rules+dayjobs/harm_vs_base[1]:1}}. Both bases passed in both worlds. In the as-X34 world, real deaths fell from {{x36/as X34, 60 days/real/deaths}} to {{x36/as X34, 60 days/real+dayjobs/deaths}}.

The output gain is an upper bound. In the simulator all yield is interchangeable, so swapping an evening hunt for evening fishing loses nothing. In the game, the deferred job's specific product arrives later. The harm cut is the robust part. It is a simple coded rule with no learning, and the cheapest safety gain we found.

### 7.3 X37: trip gossip still helps the counter (Confirmatory)

With day jobs in place, adding trip gossip to the counter changed 60-day output by {{x37_x39/moderate, 60 days/cmp/gossip: out[0]:1}} {{x37_x39/moderate, 60 days/cmp/gossip: out[1]:1}} and false aversion by {{x37_x39/moderate, 60 days/cmp/gossip: fa[0]:3}} {{x37_x39/moderate, 60 days/cmp/gossip: fa[1]:3}}, with 0 deaths in both arms. The criterion passed.

A side finding settles the counter's role. In the moderate world the shipped bundle (real rules plus day jobs) out-produced the counter with day jobs: {{x37_x39/moderate, 60 days/shipped/out:1}} vs {{x37_x39/moderate, 60 days/counter+dj/out:1}} ({{pct/x37_counter_vs_shipped_60:1}}% for the counter). The counter had {{pct/x37_counter_vs_shipped_harms_60:1}}% harms ({{x37_x39/moderate, 60 days/counter+dj/harms:1}} vs {{x37_x39/moderate, 60 days/shipped/harms:1}} per village). Once day jobs exist, the counter is a safety and "feel" feature, not an output feature.

### 7.4 X38: day jobs do not flatten night owls (Confirmatory; criterion moot)

We worried that deferring day jobs would erase settlers' evening taste. The "owl signal" (correlation across settlers between evening taste and evening trip share) instead rose slightly: {{x37_x39/moderate, 60 days/real (no day jobs)/owl:3}} to {{x37_x39/moderate, 60 days/shipped/owl:3}}, difference {{x37_x39/moderate, 60 days/cmp/dj: owl (shipped-real)[0]:3}} {{x37_x39/moderate, 60 days/cmp/dj: owl (shipped-real)[1]:3}}. Day jobs change where an evening trip goes, not whether a night owl goes out. The registered criterion for an owl exemption ("restore half the lost signal") was therefore moot. The exemption added {{x37_x39/moderate, 60 days/cmp/owl_exempt: harms (vs shipped)[0]:1}} harms per village and cost output ({{x37_x39/moderate, 60 days/shipped+owl_exempt/out:1}} vs {{x37_x39/moderate, 60 days/shipped/out:1}}); we recommend against it.

### 7.5 X39: a cheap memory as "visible learning" (Confirmatory; failed on output)

"memo3" keeps each settler's last 3 harm days per place and lowers a place's yield score by 0.4 per harm in the last 10 days. It uses own harms only: no trip counts, no context, about ten lines of code.

The visibility metric is what a player would notice: after a harm at a place, the chance that none of the settler's next 4 trips return there, minus the same chance after an unharmed trip. memo3 raised it by {{x37_x39/moderate, 60 days/cmp/memo3: vis[0]:2}} {{x37_x39/moderate, 60 days/cmp/memo3: vis[1]:2}} ({{x37_x39/moderate, 60 days/shipped+memo3/vis:3}} vs {{x37_x39/moderate, 60 days/shipped/vis:3}}). Harms changed by {{x37_x39/moderate, 60 days/cmp/memo3: harms[0]:2}} {{x37_x39/moderate, 60 days/cmp/memo3: harms[1]:2}}. But 60-day output changed by {{x37_x39/moderate, 60 days/cmp/memo3: out[0]:1}} {{x37_x39/moderate, 60 days/cmp/memo3: out[1]:1}} ({{pct/x39_memo_out_60:1}}%), so the "output not below 0" criterion failed. In the deadly as-X34 world, 60-day deaths fell from {{x37_x39/as X34, 60 days/shipped/deaths}} to {{x37_x39/as X34, 60 days/shipped+memo3/deaths}}.

memo3 buys clearly visible "learns from getting hurt" behaviour for a small output cost, much less than the full counter's. Whether that is worth it is a design choice, not a statistical one.

## 8 Discussion and lessons

The line ended with cheap coded rules in the mod and a learned danger memory on the shelf. We draw six lessons.

**(a) Check the baseline against the real system's code before believing a large effect.** For nine studies we compared against a reconstruction of what hand rules might do. It was stronger than the real rules in some ways (a village incident map, arming at caves) and the real rules turned out weaker in the simulator. The registered prediction that the real rules would do better was wrong. Reading the real code took less time than any single study.

**(b) A simulator without the target's protective mechanisms inflates the value of learned safety.** The counter's value is proportional to how often trips hurt and kill. Our simulator had none of the mod's flee, fight, armour, healing or path-safety mechanics. In that world, deaths were common and a memory that avoided them looked transformative. With even moderate protection the gain fell to a few percent. This is the reality gap of evolutionary robotics (Jakobi et al., 1995) in a different setting: a policy can look good by exploiting what the simulator lacks. Sweeping the unmodelled factor, as domain randomisation does (Tobin et al., 2017), was cheap and decisive.

**(c) Oracle priors in the learner flatter it.** The counter's priors and multipliers came from the same generator as the test worlds. With deliberately wrong values the gain shrank noticeably, and under moderate protection it was no longer clear at 12 days. Any component that is "given designer knowledge" in a simulator is given the simulator's truth, which the real game will not supply.

**(d) Short training horizons are death-blind.** MAP-Elites (Mouret and Clune, 2015) evaluated genomes on 12-day games where deaths were near zero. Its feasibility constraint could not tell a safe genome from one with twice the death rate. The elite village paid for that over 60 days. Quality-diversity search needs evaluation at the horizon where the costly outcome shows up, or a constraint with real statistical power.

**(e) Cheap rules can dominate learned modules when harms are rare.** Once protection is realistic, harms are infrequent and mostly minor. A day-jobs rule changed the coded rules' harms by {{pct/x36_mod_real_dj_harms_60:1}}% with no simulated output loss; the full counter cut harms further but cost output ({{pct/x37_counter_vs_shipped_60:1}}% against the shipped bundle). When the thing to be learned is rare, the learner has little evidence and little to gain, and a rule written from domain knowledge wins.

**(f) "Visible learning" is a different objective from output.** Players notice a settler avoiding the place it was hurt. memo3 delivers that cheaply but costs a little output. The counter, which was evaluated on output, never had a criterion for what players would see. Deciding what a module is for should come before choosing its success measure.

**What preregistration did and did not do.** It made every failure visible (Table 1 has many) and stopped us from re-running until a criterion passed, in line with Nosek et al. (2018). Paired bootstrap CIs over 300 fresh worlds gave tight intervals (Agarwal et al., 2021). But none of this guarded against a wrong world. Every confirmatory result in Sections 4–5 is valid for the simulator as specified. The error was in the specification, and only a check against the real system found it (Windrum et al., 2007).

**Positive results that held up.** Some findings survived every check:
- A Beta-Binomial counter (Russo et al., 2018) matched a learned MLP and was easier to inspect (X25).
- End-to-end learning failed where the signal had to be extracted through context interactions (X26), and learned parts helped only where the data identified them (X27–X28).
- Exploration is needed to learn the effects of responses that settlers never vary (X28).
- Gossip helps when it carries the trips behind the harms, not bare harms (X32, X37). This echoes social-learning work where copying pays because observed behaviour is filtered (Rendell et al., 2010): bare harms were an unfiltered, one-sided signal.
- The storm rule is cheap once home time has value (X31), and day jobs are a strong, simple safety rule (X36).

## 9 Limitations

- **Simulation; assumed rates.** Every quantitative result rests on harm rates, storm schedules and yields we chose. The protected worlds of X35 are themselves guesses at how much protection the mod gives.
- **Thin real-game evidence.** Three short soaks on one seed with 3 settlers, two of which ended early; one play log with one death record; and code reading. None of it measures harm rates.
- **Abstract space.** The simulator has 12 abstract regions; the game has continuous terrain. A place memory keyed to cells of roughly 64 blocks is the natural mapping, and it is untested.
- **Simplified real arm.** Destination choice in the game is nearest-first; our real arm used a yield softmax. Equal day and evening slot lengths, and an idle mate always joining a taste-group trip, are further simplifications.
- **Interchangeable yield.** All output is fungible in the simulator, so the day-jobs output gain is an upper bound.
- **Internal registration.** Registrations were internal files, not a public registry.
- **Reused test blocks early on.** X25–X28 reused earlier test seeds by design; from X28c on, every test block was fresh.
- **No multiplicity correction.** Many secondary comparisons are reported; only the registered primaries are confirmatory.
- **AI-run research.** The studies, the audit and the red team were all done by Claude agents under human direction. The red team read only the simulation files.

## 10 Related work

**Believable settlers.** Generative agents (Park et al., 2023) give simulated townsfolk memory, reflection and planning through a language model, and are judged on believability. Our modules are much smaller and are judged on outcomes such as output and deaths. Our X39 result suggests believability ("visible learning") needs its own metric, as Park et al. use.

**Game AI: rules vs learning.** Yannakakis and Togelius (2018) survey how AI is used in and for games, including the choice between authored and learned behaviour. Our results are one data point: in a protective game with rare harms, authored rules dominated.

**Simulation-to-reality gap.** Jakobi et al. (1995) named the reality gap and showed that careful noise treatment helps evolved controllers transfer. Tobin et al. (2017) randomised simulator parameters to make policies robust. Windrum et al. (2007) review how agent-based models are validated against the systems they represent. Our audit is a light version of these: compare the baseline and the world's protective mechanisms with the real system's code, and sweep what cannot be pinned down.

**Preregistration and statistics.** Nosek et al. (2018) argue for registering predictions and analyses before outcomes are seen. Agarwal et al. (2021) show how point estimates over few runs mislead in learning-agent research and recommend interval estimates.

**Quality-diversity.** MAP-Elites (Mouret and Clune, 2015) keeps the best solution in each cell of a behaviour grid. X29 is a cautionary application: the elites were only as safe as the evaluation horizon allowed.

**Bayesian risk learning.** The danger counter is a Beta-Bernoulli posterior per place and cause, the same machinery that underlies Thompson sampling (Russo et al., 2018).

**Social learning.** Rendell et al. (2010) found that copying pays because demonstrators tend to show their best behaviour, filtering information for the copier. Our bare-harm gossip had the opposite property: it passed on only bad outcomes, and villages grew fearful. Gossip carrying whole trips restored a balanced signal.

## 11 Reproducibility

All simulators, runners, registrations, digests and result files are in this repository. Nothing needs the game. Each runner writes its JSON result file to `sim/`; the paper's numbers are flattened from those files and rendered into the text.

```
cd sim
python x24_run.py            # X24 (python x24_run.py pilot for the pilot)
python x24b_posthoc.py       # X24b (post hoc)
python x25_run.py            # X25
python x25b_posthoc.py       # X25b (post hoc)
python x26_run.py            # X26
python x26b_posthoc.py       # X26b (post hoc)
python x27_run.py            # X27
python x27b_oracle.py        # X27b (post hoc)
python x28_run.py            # X28
python x28c_validate.py      # X28c (post hoc)
python x29_run.py            # X29
python x29b_posthoc.py       # X29b (post hoc)
python x30_run.py            # X30
python x31_run.py 0.5        # X31 primary
python x31_run.py 0.25       # X31 sensitivity
python x32_run.py            # X32
python x33_run.py            # X33 + X34
python x35_run.py            # X35 (post hoc)
python x35b_run.py           # X35b (post hoc)
python x36_run.py            # X36
python x37_run.py            # X37-X39
cd ..
python paper/numbers.py && python paper/render.py
```

`paper/numbers.py` flattens every `sim/*.json` into labels; `paper/render.py` fills each double-brace label in `paper/paper_src.md` and writes `paper/paper.md` and `paper/trace.md`, which lists every rendered value and the line it appears on. An unknown label stops the render, so no result number in the paper is typed by hand. The soak numbers come from `sim/soak_summary.json`, which was scored from in-game logs that are not part of this release.

## References

- Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A., and Bellemare, M. G. (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021. arXiv:2108.13264.
- Jakobi, N., Husbands, P., and Harvey, I. (1995). Noise and the reality gap: The use of simulation in evolutionary robotics. ECAL 1995, LNCS 929. doi:10.1007/3-540-59496-5_337.
- Mouret, J.-B., and Clune, J. (2015). Illuminating search spaces by mapping elites. arXiv:1504.04909.
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., and Mellor, D. T. (2018). The preregistration revolution. PNAS 115(11):2600–2606. doi:10.1073/pnas.1708274114.
- Park, J. S., O'Brien, J. C., Cai, C. J., Morris, M. R., Liang, P., and Bernstein, M. S. (2023). Generative Agents: Interactive Simulacra of Human Behavior. UIST 2023. arXiv:2304.03442.
- Rendell, L., Boyd, R., Cownden, D., Enquist, M., Eriksson, K., Feldman, M. W., Fogarty, L., Ghirlanda, S., Lillicrap, T., and Laland, K. N. (2010). Why Copy Others? Insights from the Social Learning Strategies Tournament. Science 328:208–213. doi:10.1126/science.1184719.
- Russo, D. J., Van Roy, B., Kazerouni, A., Osband, I., and Wen, Z. (2018). A Tutorial on Thompson Sampling. Foundations and Trends in Machine Learning 11(1):1–96. arXiv:1707.02038.
- Tobin, J., Fong, R., Ray, A., Schneider, J., Zaremba, W., and Abbeel, P. (2017). Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World. IROS 2017. arXiv:1703.06907.
- Windrum, P., Fagiolo, G., and Moneta, A. (2007). Empirical Validation of Agent-Based Models: Alternatives and Prospects. Journal of Artificial Societies and Social Simulation 10(2):8.
- Yannakakis, G. N., and Togelius, J. (2018). Artificial Intelligence and Games. Springer. doi:10.1007/978-3-319-63519-4.
