I've finished reading and checking sources. Here is the report.

# Red team 2 report: paper/paper.md

**Overall verdict.** The paper is honest and unusually complete, and it reads well as a negative-result or methods case study. The main weakness is that the audit runs in the same assumed simulator, and the "cheap rules held up" half of the claim is held to a lower standard than the "learned memory shrank" half. The novelty is modest. It fits best as an experience report (AIIDE, CoG or FDG short or experience track) rather than as a full research paper.

---

## MUST FIX

**M1. The rules are not audited as hard as the counter (l. 19, 34, 380, 395, 427).** The counter was exposed to oracle priors (X35b) and three protection levels. The shipped rules were not:
- X36's primary test ran in one world (`moderate`) that was itself a post hoc guess (prereg X36 l. 23).
- The soaks could not detect the storm rule's cost (l. 372).
- Day jobs' output gain is admitted to be an upper bound.

The strongest counter-reading is this: *both* components were judged in an unvalidated simulator, the paper only went looking for flaws in the one that won, and the rules "held up" because no one tried to knock them down.

*Fix:* Change "cheap rules held up" to "cheap rules were not contradicted by the same checks". Add a short paragraph in ┬º8 stating the asymmetry. In Table 1, mark that X36ΓÇôX39's "moderate world" comes from X35, which was post hoc.

**M2. The audit risks a circular argument (l. 32, 324, 421).** Protection levels are free parameters. "The counter helps in proportion to how often trips hurt" is close to true by construction, so the result says "if danger is low, safety learning gains little". The only anchor to the real game is 1 death record in 85 MB of logs, with no denominator: settler-days, number of settlers, and whether that log records deaths at all are all unknown. Three soaks with 0 deaths do not tell moderate protection apart from strong.

*Fix:*
- l. 32: change "consistent with the protected worlds, not with the deadly one" to "too thin to place the game among the protected worlds, but hard to reconcile with the as-X34 world".
- l. 360: give exposure (settler-hours, number of settlers) or say it is unknown.
- Say explicitly that X35 is a sensitivity sweep, not a measurement.

**M3. The abstract and Methods say "run once on fresh test seeds" (l. 15, 28), which is false for X25, X27 and X28.** Line 94 admits these studies reused earlier test blocks, so X27 and X28 were designed after their test seeds had already produced results in X26.

*Fix:* In l. 15 and l. 28, write "fresh test seeds (X28c onward; X25ΓÇôX28 reused earlier blocks)". Add a column to Table 1 marking reused blocks.

**M4. The storm-frequency facts are uncited and partly wrong (l. 358).** The game's own `temporalStorms` setting also has a *very rare* level. The wiki also describes storms getting more frequent over time (about 10% more common each storm, capped at double), so the gap is not a fixed uniform draw. The wiki also states the default spacing differently (about 10 days, or 10ΓÇô20 days) from the 15 ┬▒ 5 days given here.

*Fix:* Cite the source (the game's code or config, by version), list all levels, and mention the escalation. "Several times smaller" may shrink to about 2├ù late in a world. See the [World Configuration wiki page](https://wiki.vintagestory.at/World_Configuration/en) and the [Temporal storm wiki page](https://wiki.vintagestory.at/Temporal_storm).

## SHOULD FIX

**S1. Overclaims in the introduction (l. 30).** "Double-digit output gains" is wrong for 12 days, where the gain is +9.1%. *Fix:* "+9% at 12 days and +18% at 60 days".

**S2. Line 296 credits most of the 360ΓåÆ54 drop to memory, but ┬º6.4 (l. 353) contradicts this.** *Fix:* Add a forward pointer at l. 296: "(┬º6.4 shows health pricing, not memory, drove most of the death cut)".

**S3. Abstract l. 19: "-39.3% harms for the coded rules" is ambiguous.** "Coded" means the reconstruction elsewhere, but the figure here is for the *real* rules. *Fix:* "for the mod's real rules (X36, moderate world)". The abstract should also give the strong-protection 60-day figure (+0.9%) for symmetry.

**S4. Table 1 has gaps.**
- X25 final shows no **Pass/Fail** and is labelled "Confirmatory (untuned)". *Fix:* use **Fail** (hunger guardrail).
- X33 is "Confirmatory (descriptive)" but contains a registered prediction that failed (prereg X33_X34 l. 52). *Fix:* add "prediction 4 **wrong**".
- X36 says "both worlds", but only the moderate world was primary. *Fix:* say "primary: moderate; as-X34 sensitivity".
- The X37 side finding (-3.2% for the counter against the shipped bundle) drives lesson (e) but is missing from the table. *Fix:* add an Exploratory row.
- The title says "fifteen preregistered studies", but the table also lists X35, X35b and the soaks. *Fix:* one sentence saying 15 studies plus 3 post hoc analyses.

**S5. The lessons generalise from one simulator and one mod (┬º8, l. 415ΓÇô438).**
- (b) and (e) are stated as general laws. *Fix:* rephrase as "in our settingΓÇª".
- (e)'s "no simulated output loss" relies on a yield measure the paper calls fungible and an upper bound (l. 395). *Fix:* add that caveat inside (e).
- (a)'s claim "reading the real code took less time than any single study" is anecdotal. *Fix:* cut it or support it.
- Add a closing sentence: these are hypotheses for other colony games, not findings.

**S6. Missing related work.**
- *Sim-to-real:* Koos, Mouret and Doncieux (2013), "The Transferability Approach" (IEEE TEC 17(1)), which is directly about simulators being exploited ([IEEE](https://ieeexplore.ieee.org/document/6151107)); Jakobi (1997), "minimal simulation" (Adaptive Behavior); Peng et al. (2018), dynamics randomisation.
- *Simulation validity:* Sargent, "Verification and validation of simulation models"; Grimm et al., the ODD protocol (2006/2020).
- *Weak baselines:* Lipton and Steinhardt (2018), "Troubling Trends in ML Scholarship"; Melis et al. (2018), where well-tuned baselines win; Armstrong et al. (2009), "Improvements that don't add up". Lesson (a) is this literature's point and should cite it.
- *Exploiting the simulator:* Lehman et al. (2020), "Surprising creativity of digital evolution"; Krakovna et al. on specification gaming.
- *Game AI and believability:* Bates (1994), believable agents; Togelius et al. (2012), "Assessing believability"; Orkin (2006), GOAP in F.E.A.R., and Isla (2005), behaviour trees in Halo 2 (industry authored-AI practice).
- *Safe RL:* Garc├¡a and Fern├índez (2015), a survey of safe RL.
- *Preregistration and evaluation in ML:* Henderson et al. (2018), "Deep RL that Matters"; the NeurIPS 2020 preregistration workshop.

**S7. The Rendell et al. reading (l. 437, 466) is a stretch.** The tournament's headline finding is that copying wins because copiers pick up behaviour others found successful; the gossip analogy is loose. *Fix:* say "loosely analogous".

**S8. The paper is too long for its claim.** ┬º4 (l. 153ΓÇô259) spends about 100 lines on studies whose conclusions were overtaken by later ones. *Fix:* move ┬º4.1ΓÇô4.8 into a compact table plus an appendix, and keep X26b, X27b, X29b and X32 in the main text.

## NIT

- **l. 1:** The title is 30 words long. Suggestion: "Checking the simulator against the game: a learned settler danger memory that shrank under audit".
- **l. 7:** Write "X24ΓÇôX39 except X35" as "X24ΓÇôX34 and X36ΓÇôX39".
- **l. 94:** X33ΓÇôX34 and X37ΓÇôX39 share seed blocks, so "every study used a new block" should be "every registration".
- **l. 320 vs l. 352:** Unprotected real-arm deaths appear as 332, 339 and 360 without explanation. Say they come from different seed blocks.
- **l. 352:** "Roughly halved (339 to 164)": 339 is not in the table above it. Add it to the table.
- **l. 3:** Confirm with the director that publishing the handle "SavoryTuna" is intended. It also appears in `LICENSE`.
- **Privacy otherwise clean:** No paths, machine names, email or mod name appear in `paper/`. The "pinned commit" (l. 265) and "main branch" (l. 380) could identify the mod if a hash is ever released, so keep hashes out.

## Citation check

I confirmed five of the ten references by search, all correctly described and with correct identifiers:
- **Windrum et al. (2007):** [JASSS 10(2):8](https://www.jasss.org/10/2/8.html).
- **Rendell et al. (2010):** [Science 328:208](https://ui.adsabs.harvard.edu/abs/2010Sci...328..208R).
- **Nosek et al. (2018):** [PNAS 115(11):2600ΓÇô2606](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500).
- **Russo et al. (2018):** [FnTML 11(1):1ΓÇô96](https://nowpublishers.com/article/Details/MAL-070). The DOI 10.1561/2200000070 could be added.
- **Jakobi et al. (1995):** [doi 10.1007/3-540-59496-5_337](https://dx.doi.org/10.1007/3-540-59496-5_337).

Agarwal, Tobin, Park, Mouret and Yannakakis are well-known works that match my own knowledge, but I did not search for them.

As instructed, I edited nothing and created no files.
