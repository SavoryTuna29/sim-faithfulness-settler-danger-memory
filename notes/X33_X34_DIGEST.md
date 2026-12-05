# X33 + X34 digest: real hand-crafted baseline; combined ship candidate
2026-12-04. Pre-registered in PREREG_X33_X34.md, run once on fresh seeds 80000–80299. **Simulation; assumed rates.** the colony mod was read at <commit> and not edited.

Code: `food/x33_sim.py` is x32_sim plus the `real` arm. Runner: `food/x33_run.py`. Results: `food/x33_x34.json`.

## Results (300 worlds each)

| arm | 12-day output (vs real) | 60-day output (vs real) | 60-day deaths | false aversion (60 days) | profile L1 (60 days) |
|---|---|---|---|---|---|
| **real (the colony mod rules)** | 148.7 | 676.4 | **360** | 0 | .069 |
| coded (my old reconstruction) | 157.6 (+9.0) | 757.7 (+81) | 136 | .528 | .034 |
| own+seen (X28 counter) | 170.9 (+22.3) | 843.7 (+167) | 54 | .069 | .044 |
| **candidate** | **162.2 (+13.5 [11.6, 15.4])** | **800.0 (+124 [115, 132])** | **8** | **.037** | .086 |
| candidate − gossip | 161.6 | 803.4 | 8 | .078 | .088 |
| candidate − taste | 162.7 | 806.2 | **1** | .029 | .037 |
| candidate − rules | 171.2 | 834.0 | 60 | .034 | .095 |

## X33 (descriptive)
**The real rules die far more than my reconstruction did** (360 vs 136 over 60 days).
- They have no lasting memory of dangerous places. [mod source] remembers a danger spot for only 240 s.
- They don't arm settlers for caves or gear them for mountains.
- The storm and dusk rules (already ported) don't make up for that.

Prediction 4 (real dies less than the reconstruction) was **wrong**. All earlier comparisons "vs coded" were against a stronger baseline than the real mod.

## X34 against the criteria (candidate vs real)
- **Primary: PASS.** 12-day output +13.5 [+11.6, +15.4], about +9%. At 60 days it's +124 (+18%).
- **Deaths: PASS.** 8 vs 360 at 60 days; the paired CI lies well below 0.
- **False aversion: PASS.** 0.037 at 60 days, against a 0.10 cap.
- **Predictions 1–3: right.**

## Each piece's contribution (post hoc reading of the pre-registered ablations)
- **Rules:** −9 output at 12 days and −34 at 60 days, for −52 deaths and 0 storm harms. This is the safety floor.
- **Gossip with trips:** about level on output (−3 at 60 days) and deaths. It halves wrongly avoided places (.078 → .037), which a player would notice as settlers "not being superstitious".
- **Taste at 0.3:** **−6 output and +7 deaths at 60 days** (8 vs 1), for +130% profile individuality.
  - That's a real cost. In the utility form, a settler that likes going light or ungrouped takes slightly riskier options.
  - **Port it at a lower strength, or only on the "how" choice and never where the danger counter says no.** The mod's port is a chance-based nudge that can only add a weapon, food or company, or put an evening trip off. That's a safer shape, because it never removes protection the counter chose.

## Biggest lever for the colony mod
**Lasting, per-settler memory of where harm happened (the danger counter).** It's the main gap in the real rules, and it accounts for most of the 360 → 54 deaths (own+seen).

## Faithfulness (added 2026-12-04, after the lead's check; POST HOC)
**What X33's "real" arm leaves out.** A read-only inventory of the colony mod @ <commit> found harm protections the sim did not model.
- **Reflexes ([mod source]):**
  - flee (24-block sprint) or fight;
  - a shield guard;
  - armour and shield damage reduction ([mod source]);
  - Arm(), putting armour on after being hurt ([mod source]).
- **Healing:** bandages and poultices below 70% / 50% health (the mod, [mod source]), and healing from food ([mod source]).
- **Hunting limits:** weak settlers don't hunt prey that fights back (:2664); big game needs ≥80% health and a weapon (:1465-1494).
- **Path safety:**
  - lava excluded;
  - drop limits and fall costs ([mod source]);
  - drowning and air handling ([mod source]);
  - a safe-drop rule for escapes ([mod source]).
- **Night and warmth:** the bed at night (:3577) and the warmth ladder (:3048-3110).
- **Help:** warnings and rescue ([mod source]).
- **Trip choice:** where a settler goes is **nearest-first**, not a yield softmax ([mod source]). No step compares whole trips.

All of these would protect the candidate too, because it would sit on top of the same mod. So the fair check is a world where they apply to every arm.

**X35 (post hoc robustness, fresh seeds 90000–90299, `food/x35_run.py`, `x35.json`).** Creature harms are scaled by PROT (flee, fight, armour), falls and drowning by ENV (pathfinder), and healing per slot by HEAL (bandages, food), for all arms:

| world | real deaths (60 days) | candidate deaths | output vs real, 12 days | output vs real, 60 days |
|---|---|---|---|---|
| as X34 (HEAL .05, PROT 1, ENV 1) | 332 | 9 | +12.7 [10.8, 14.6] | +120 [112, 129] (+18%) |
| moderate (HEAL .10, PROT .5, ENV .5) | 11 | 0 | +1.7 [0.2, 3.2] (+1%) | +24 [19, 29] (+2.7%) |
| strong (HEAL .20, PROT .25, ENV .25) | 0 | 0 | **−2.6 [−4.0, −1.2]** | +8 [4, 12] (+0.9%) |

**What this means.**
- **The headline "8 vs 360 deaths, +18% output" holds only if trips are as deadly as I assumed.**
  - With moderate protection, the real rules lose about 11 settlers per 300 villages in 60 days. The counter's gain falls to about 1–3% output, plus the deaths avoided.
  - With strong protection there are no deaths to prevent, and the counter's caution costs output over 12 days.
- **Taste:** without it the candidate gives more output in every world. The extra deaths seen with taste in X34 didn't reappear here (9 vs 10 deaths with and without taste). The safe reading is that taste costs a few percent of output, and its effect on deaths is unclear.
- **Honest strength of the claim:** the danger counter helps in proportion to how often trips actually hurt and kill settlers in the colony mod. That rate is unknown. The death records in the mod's logs ([mod source]written from [mod source]when the mod is on) and the storms-on soak's the mod's logs are what would settle it. **Don't build on the 360 → 8 figure.**

## Second-instance red team and X35b (post hoc)
The red team's report is in `reviews/` of the paper materials. It read the simulation files only, with no access to the mod's source. Its main points:
1. The candidate has oracle-grade knowledge: the prior is the true mean, and the multipliers are exact.
2. Health-aware pricing confounds the "memory is the lever" claim.
3. The real arm goes out by day at any health.
4. The whole output gain is harms avoided, not smarter trips: about 45% from deaths and 75% from injuries, offset by about −20 of avoidance costs.
5. False aversion is measured with a threshold, not with the decision rule, so it's only a proxy.
6. Nearest-first destination choice should have been listed among the prereg's simplifications.

**X35b, fresh seeds 91000–91299** (`food/x35b_run.py`, `x35b.json`), output vs the real arm with a hurt gate:

| world, length | real + hurt gate (deaths) | candidate | candidate without health pricing | candidate with wrong priors and multipliers |
|---|---|---|---|---|
| as X34, 12 days | 0 (16) | +16.8 [14.8, 18.8] (3) | +16.9 (7) | +12.9 [11.0, 14.9] (5) |
| as X34, 60 days | 0 (164) | +127.6 (8) | +129.3 (33) | +103.5 (17) |
| moderate, 12 days | 0 (2) | +2.0 [0.6, 3.5] (1) | +2.0 (1) | +1.0 [−0.5, 2.4] (0) |
| moderate, 60 days | 0 (17) | +26.1 [21.4, 30.5] (0) | +25.4 (1) | +12.0 [7.4, 16.5] (2) |

- **A hurt gate in the real arm** (stay home below 0.5 health, standing in for the mod) halves the real arm's deaths when unprotected (339 → 164). It doesn't close the gap, and it costs a little output.
- **Memory vs health pricing.** The output gain and the harm cut (about 120 → 75 harms per village) come from the memory: they're the same with health pricing off. Health pricing adds the extra death cut (33 → 8). So **"memory drives the harm and output gain" survives; "memory drives most of the death cut" does not.**
- **Without oracle knowledge** (priors ×0.5, multipliers flattened), the gain falls by about 20% when unprotected, and by about half under moderate protection, where it's no longer significant at 12 days. **Real-log priors matter.**

**Claims safe to pass on** (as the red team worded them):
- "In a simulation with assumed, unprotected harm rates, a per-settler danger memory reduced trip harms by about 40%. The output gain scales with the real harm rate: about 1–3% under moderate protection, and none or negative under strong protection."
- "Gossip carrying trips cuts wrongly avoided places, at no cost."
- "Keep the storm rule."

**Don't pass on:** 360 → 8, +18%, or the taste death cost.

## Real-game facts from the mod session (2026-12-04, the colony mod <commit>, read-only)
- **Storm frequency** (SystemTemporalStability): the gap between storms is uniform, in game days.
  - rare 25 ± 5; sometimes 15 ± 5 (survive-and-build default); often 7.5 ± 2.5; veryoften 4.5 ± 1.5.
  - The gap shrinks as storms accumulate.
  - **My sim used 4–6 days, about "veryoften".** At the defaults, the storm rule's output cost should be roughly 2–3× smaller than measured. That's my scaling estimate, not a run.
- **Harm data:**
  - the mod's logs (85 MB) holds **1 death record**;
  - the mod's logs has 14 hurt-by-fall events;
  - there's no trip harm log yet.
- **Reading:** real trip deaths look rare, which is closer to the X35 "moderate"-to-"strong" worlds than to X34's. **That points to a small or zero output gain from the danger counter in the current mod.**
  - The cases for it would rest on fewer injuries and on settlers that visibly learn, not on output.
  - A storms-on soak (temporalStorms "often", the mod's log-path variable set) would give the real rates. It's the mod session's call; I don't run the colony mod tools.

## In-game storm-cost soak (mod session's tools/storm-cost-soak.ps1; read-only scoring, 2026-12-04 11:30 pm)
Setup: seed 1234, 3 settlers, mock mind, temporalStorms "often", with the storm rule off and then on.
- **Storm-off:** ran the full 60 min (about 1.3 game days). 0 deaths, 8 falls, 2 flees, all alive.
- **Storm-on:** **stopped after about 19.5 min.** There is no summary.txt and status.txt says "running". The server log ends at 11:29 pm with no crash or stop line, so the cause is unknown.
  - Deaths 0, falls 3.
  - **125 trips held by the storm rule** (a settler 42, a settler 48, a settler 35), within about 6 game hours. The rule re-checks every 60 s, so this counts re-checks, not distinct trips.
- **Matched first 1,145 s:** successful actions 794 (on) vs 815 (off), which is −2.6%. Blocks broken 329 vs 356 (−8%), crafts 25 vs 27, placements 25 vs 17.
- **Reading:** one seed, one short window, with ordinary run-to-run noise. That's consistent with a small output cost (a few percent) while a storm is due, and no storm harm can show without a player online. **Not conclusive.** A full-length storm-on re-run is needed. Ordinary trip harm in the real game is minor falls, with 0 deaths, which supports the X35 "protected world" reading.

**Storm-on re-run (<soak run storm-on>, scored 12:15 am on 12-05).**
- **Stopped early again:** 2,139 of 3,600 s. status.txt says "running", the log ends at 12:06 am, and there's no crash line, so the server was probably stopped from outside.
- **Outcomes:** 0 deaths, 2 falls, 145 storm holds.
- **50 flees,** 49 of them from a single wolf. That's a world event the storm-off run didn't have.
- **Matched 2,139 s window:** 1,020 successful actions with the rule on vs 914 off (**+11.6%**). In the first 1,145 s it was 752 vs 815 (−7.7%). The earlier truncated run gave −2.6% over the same window.
- **Reading:** run-to-run noise (wolf encounters, path luck) swamps any storm-rule cost in single 3-settler soaks. **No measurable cost; the in-game cost is below what this design can detect.** That's consistent with the sim's revised estimate of about 1–3% at default storm rates. Measuring it needs several seeds per arm and no outside stops.
- **Deaths: 0 in all three runs.**
