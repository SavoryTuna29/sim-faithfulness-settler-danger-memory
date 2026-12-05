# Response to red-team reports RT1 and RT2 (revision v2 of `paper/paper_src.md`)

Section numbers refer to v2. Every new number is a `{{label}}` from `paper/LABELS.md`. `paper.md` and `trace.md` have not been re-rendered in this pass (no code was run), so they still show v1.

## RT1

- **#1 Soak cause invented.** Fixed. §6.5 now says the scored logs show no crash line, and that the mod's maintainers later traced both early stops to a .NET stack-overflow crash in the game server right after a settler's walk planning (suspected deep recursion in path planning), unrelated to the storm rule. It says this diagnosis is theirs and cannot be verified from the released files. The point is repeated in §9.
- **#2 Pre-existing vs shipped rules.** Fixed. §2.1 now separates "Before X24" (reflexes with the 240 s danger spot, armour and healing, pathfinding safety costs, the night rule for settlers without food, nearest-first targeting) from "Ported later" (storm, hurt-at-dusk and taste rules, from X30's sketch, after X30 and before X33; day jobs after X36; ported by a separate mod-side workstream). §3 (arms) and §5 say that X33's `real` arm already contains X30-derived rules.
- **#3 −39.3% attributed to "coded".** Fixed. The abstract and lesson (e) now say "the mod's real rules (X36, post hoc moderate world, 60 days)".
- **#4 Soak and play-log caveats.** Fixed. §6.5, §9 and the abstract now disclose the scripted ("mock") mind, that no player was online so storm monsters never spawn, 3 settlers and one seed, that the play log has no exposure denominator, and that death records are written only when that logging is on.
- **#5 "Fresh seeds" claims.** Fixed. The abstract, §1 and §3 (Seeds) now say that X25, X27 and X28 reused earlier blocks, that X27–X28 were designed after their block had produced X26 results, and that own+seen was chosen on a reused block before X28c re-tested it. Table 1 has a new seeds column.
- **#6 X25b target.** Fixed. Table 1 and Appendix A now say individuality ≥ coded but harm `{{x25b/.../harm_ratio}}`× > 1.10×, so the Part 2 target was not met.
- **#7 Overclaims about the early studies.** Fixed. §1 now says the counter "usually beat" the reconstruction "although X26, X27, X29, X30 and X31 failed their registered primaries". "Survived every check" is now "survived the checks we applied, all inside the simulator", with a note that X25–X28 were never re-run against the real baseline or in protected worlds.
- **#8 Simulation results read as facts about the game.** Fixed. §10 and lesson (e) now say "in our simulated protected worlds". "Robust" is now "the more trustworthy part, within the assumed rates" (§7.1). "Strong, simple safety rule" is replaced by "cut harms with no simulated output loss".
- **#9 Post hoc moderate world.** Fixed. This is disclosed in the abstract, in a Table 1 row and note, in §6.2 and §7.1, and as a limitation in §9.
- **#10 Unverified shipping claim.** Fixed. §2.1, §7 and §9 now say "according to the mod's maintainers; not verified in this release; day jobs untested in-game". §7 also notes that the storm rule shipped although X30's registered output criterion failed.
- **#11 X29 death mechanism.** Fixed. §4 (X29b) now reports that deaths followed low caution more than low health genes (health–deaths correlation `{{x29b/60d/corr_health_deaths}}`, pointing to `notes/X29_RESULTS.md`). The "half the elites had low health genes" claim is removed, and the causal wording is softened to "consistent with" in the abstract and §4. The exact caution counts (15 of 58) are not quoted because they are not labelled.
- **#12 Table 1 incomplete.** Fixed. Rows added for X24 social-learning-adds (Pass), X26 bayes-vs-learned (prefer bayes), X26 individuality target (met trivially, coded `{{…coded_indiv}}`) and X31 secondary (Pass). The X28 "full vs B\*-old" row is now marked as a prediction (credence 0.6), wrong.
- **#13 False-aversion definition.** Fixed. §2.3 now gives the per-study definitions (X24–X25 taboo share; X26–X28 true risk < 0.02; X32 on, a threshold proxy). It flags that X34 and X37 use the proxy as a confirmatory criterion and that `real` scores 0 by construction. The proxy is also listed in §9.
- **#14 Hurt gate in the moderate world.** Fixed. §6.4 now reports that the gate raised 60-day deaths from `{{x35b/moderate, 60 days/real/deaths}}` to `{{…real+hurt_gate/deaths}}`.
- **#15 "Several times smaller".** Fixed. The text now says "roughly 2–3× smaller" (§6.5).
- **#16 Hashes, paths and sanitisation artefacts in the released repo.** Partly fixed (no change needed for two parts). The commit hashes are already replaced by `<commit>` in all files. "the the colony mod" and "real the colony mod" no longer occur. **Not fixed:** source paths such as [mod source] and [mod source] remain in `prereg/PREREG_X33_X34.md`, `notes/X33_X34_DIGEST.md` and the `sim/x33/35/36/37_sim.py` comments. The paper states that registrations are released unchanged, so the lead should decide whether to redact them and add a dated note to that effect. No timestamped results directory was found.
- **#17 "No result number typed by hand".** Fixed. The Provenance note and §11 now state that result numbers are rendered except a listed set of counts in words. "0 deaths in both arms" (X37) and "storm harms were 0" (X30) are now labels. "~1–3%" is replaced by labels or by "a few percent". The abstract's "0 deaths" is now "no deaths", with the soak labels shown in the §6.5 table. "Five of six" is listed in §11.
- **#18 Abstract horizons.** Fixed. The abstract now gives both 12- and 60-day figures for moderate and strong protection.
- **#19 Gossip wording.** Fixed. The text now says "slightly helpful" (abstract), "helps slightly" (§4), and notes the 60-day output was level.
- **#20 "Independent" red team.** Fixed. The text now says "separate red team (another instance of the same model)", plus "briefed by the lead" in §6.3.
- **#21 240 s reflex in the `real` arm.** Fixed. §3 (arms) and §5 now say that the reflex was *not* modelled.
- **#22 Handle and licence.** Not changed, by the lead author's ruling: the handle "SavoryTuna" is intended, and the author line and licence are kept.
- **#23 Stale names in render.py and label name.** No change needed. The `render.py` docstring has no stale names in this copy, and `numbers.py` already defines `pct/x30_rules_style015_vs_ownseen_12`, which the paper uses.
- **#24 "We did not edit the mod".** Fixed. §1 and §2.1 now say that a separate mod-side workstream made the shipped changes.

## RT2

- **M1 Rules not audited as hard.** Fixed. "Cheap rules held up" is now "were not contradicted by the same checks" (§1, §8). A new paragraph, "An asymmetric audit", opens §8. Table 1 marks X36's moderate world as post hoc.
- **M2 Circularity and the real-game anchor.** Fixed. The wording is now "too thin to place the game among the protected worlds, but hard to reconcile with the as-X34 world" (§1, §6.5). The play-log exposure is stated as unknown. §6.2 calls X35 a sensitivity sweep, not a measurement, and says the proportionality is close to true by construction.
- **M3 "Fresh test seeds".** Fixed. See RT1 #5. Table 1 has a seeds column marking reused blocks.
- **M4 Storm frequency.** Fixed. §6.5 now attributes the gaps to the mod's maintainers reading the game's code (game version not pinned). It mentions that the interval shortens as storms accumulate. It cites the wiki's Temporal storm and World Configuration pages, which list a "very rare" level and give a default of about 10 days, and says the sources differ. It uses "roughly 2–3× smaller, and less so late in a world".
- **S1 "Double-digit output gains".** Fixed. The text now gives +9.1% at 12 days and +18.3% at 60 days via labels (§1).
- **S2 Memory credited with the 360→54 drop.** Fixed. §5 now points forward to §6.4 (health pricing drove most of the death cut) and to §6.2.
- **S3 −39.3% ambiguous.** Fixed. See RT1 #3. The abstract also gives the strong-protection 60-day figure.
- **S4 Table 1 gaps.**
  - Fixed: X25 final is now **Fail** (hunger).
  - Fixed: X33 now shows "prediction 4 **wrong**".
  - Fixed: X36 now says "primary world: moderate, post hoc from X35; also as-X34".
  - Fixed: a new X37 side-finding row (Exploratory) gives the counter's output change against the shipped bundle as a label.
  - Fixed: the title, plus a sentence under the table, now distinguish the 15 preregistered studies from the post hoc rows.
- **S5 Lessons over-generalised.** Fixed.
  - Lessons (b) and (e) now say "in our setting" or "in our simulated protected worlds".
  - Lesson (e) now carries the fungible-yield, upper-bound caveat.
  - The anecdote in (a), "reading the real code took less time…", is cut.
  - A sentence now says the lessons are hypotheses for other colony games, not findings.
- **S6 Missing related work.** Fixed for 12 works, each verified by search with a full reference: Koos et al. 2013, Jakobi 1997, Peng et al. 2018, Sargent 2013, Grimm et al. 2020, Lipton and Steinhardt 2018, Melis et al. 2018, Armstrong et al. 2009, Lehman et al. 2020, Henderson et al. 2018, García and Fernández 2015, and Bates 1994. They appear in §8, §10, the References and `paper/G25_related_work.md`. **Not added** (not verified in this pass): Togelius et al. 2012, Orkin 2006, Isla 2005, Krakovna et al., and the NeurIPS 2020 preregistration workshop.
- **S7 Rendell reading.** Fixed. The text now says "loosely analogous" (§8, §10).
- **S8 Length.** Fixed in structure, but the total word count is only approximately on target.
  - Done: §4 is now Table 2 plus short paragraphs that keep X26b, X27b, X29b and X32. The X24–X31 details have moved to Appendix A, and the rest of the paper is tightened.
  - Word count: about 8,200 words in the source. I estimate about 6,300 rendered for the main text and about 7,600 including references and the appendix. This estimate is from `wc` on the source minus label expansion, since nothing could be rendered. The total may still be slightly above the 7,000 target.
- **Nit, title.** Fixed. The title is now the suggested "Checking the simulator against the game: a learned settler danger memory that shrank under audit".
- **Nit, "X24–X39 except X35".** Fixed. The text now says "X24–X34 and X36–X39".
- **Nit, "every study used a new block".** Fixed. The text now says "every registration used a new block", and notes that X33–X34 and X37–X39 each share one.
- **Nit, unprotected real-arm deaths 332/339/360.** Fixed. §6.2 now has a sentence explaining that the X33, X35, X35b and X36 totals come from different seed blocks.
- **Nit, 339 not in the X35b table.** Fixed. The ungated real-arm deaths for both worlds are now stated directly under the table.
- **Nit, "SavoryTuna".** Kept, as intended (lead ruling 5).
- **Nit, privacy otherwise clean; pinned commit and main branch.** No change needed. No hashes appear in `paper/`.
- **Citation check, Russo DOI.** Fixed. Added doi:10.1561/2200000070.

## Lead-author rulings 1–10

All applied as described above:
1. Soak crash: RT1 #1.
2. Before vs shipped: RT1 #2 and #10.
3. Mock mind: RT1 #4.
4. Storm frequency: RT2 M4.
5. Handle: RT1 #22.
6. Length: RT2 S8.
7. Framing: RT2 M1 and M2, RT1 #9.
8. Related work: RT2 S6.
9. Red team naming: RT1 #20.
10. Hand-typed numbers: RT1 #17.
