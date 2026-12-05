# Red team 1 report: paper/paper.md

**Scope checked:** I compared 60+ traced values with their JSON paths and the sentences around them. That covered X24, X25, X26/26b, X27/27b, X28/28c, X29/29b, X30, X31, X32, X33ΓÇô34, X35, X35b, X36, X37ΓÇô39 and `soak_summary`. I also compared every PREREG Success section with its digest, and grepped for privacy leaks. The large majority of numbers are correct and attached to the right arm, world and horizon. The problems are in labelling, framing and things the paper leaves out.

## MUST FIX

**1. Line 370: the cause of the soak failure is made up.** The paper says "Both storm-on runs ended early; this was later traced to a server crash, not to the rule."
- Evidence: `notes/X33_X34_DIGEST.md:122` says of run 1: "no crash or stop line, so the cause is unknown." Line 129 says of run 2: "no crash line, so the server was probably stopped from outside."
- Fix: "Both storm-on runs ended early; the logs show no crash or stop line, and the cause is unknown (run 2 was probably stopped externally)."

**2. Line 48 contradicts lines 19, 34 and 380 on what "shipped".**
- Line 48 says that before this work the mod "had a storm rule and a hurt-dusk rule". The abstract (19) and ┬º7.1 (380) list those same rules as what shipped, and line 34 says the rules shipped were the ones "the studies supported".
- Evidence: the storm/dusk rules and the taste nudge come from X30's mod sketch (`X30_DIGEST.md:40-49`). `X33_X34_DIGEST.md:22` says "The storm and dusk rules (already ported)".
- Consequence: X33's "real" arm already contained rules from this line of work. It is not "the mod before the study".
- Fix: state which rules existed before X24 and which were ported after X30. Say in ┬º5.1 that the X33 baseline already included X30-derived rules.

**3. Lines 19 and 427: the ΓêÆ39.3% harm cut is attached to the wrong arm.** Both say "ΓêÆ39.3% harms for the coded rules".
- ┬º3.4 (line 105) defines "coded" as the reconstruction used in X24ΓÇôX32. X36's base is `real`: `pct/x36_mod_real_dj_harms_60` = real+dayjobs vs real, from 87.92 to 53.41.
- Fix: "the mod's real rules (moderate world, 60 days)".

**4. Lines 360ΓÇô374 and 18: the in-game evidence leaves out conditions that undercut it.**
- The soaks used a **mock mind** (`soak_summary.json` `_provenance`; digest line 120). The digest (line 126) also says "no storm harm can show without a player online."
- Both facts weaken "0 deaths in three soaks" and the "consistent with protected worlds" reading (lines 32 and 374).
- The 85 MB nav log has no exposure denominator (play time or settler-days are unknown). Death records are written only "when the mod is on" (digest line 75).
- Fix: disclose all three in ┬º6.5 and ┬º9.

## SHOULD FIX

**5. Lines 15, 28 and 78 say every study ran on "fresh" seeds; line 94 contradicts this.**
- Line 78 says each test used "300 fresh seeds that had never been used before". Lines 94 and 448 say X25ΓÇôX28 reused earlier test blocks.
- The X28 reference arm (own+seen) was chosen on the reused 20000 block before X29/X30 were built on it. X28c only partly repairs this.
- Fix: reword lines 15, 28 and 78.

**6. Lines 126 and 171: X25b did not meet the X25 Part 2 target.**
- The text says it "met the individuality target (0.33)".
- The registered target is joint: harm Γëñ1.10├ù *and* individuality ΓëÑ0.318. X25b had harm 1.125├ù (`X25_DIGEST.md:59`), so the target failed.
- Fix: "individuality ΓëÑ coded but harm 1.125├ù (target failed)".

**7. Lines 30, 16 and 433: overclaims about the early studies.**
- Line 30 says "For nine studies the picture looked goodΓÇª consistently beat the hand-coded rules." But in X26, bayes *failed* its registered primary against coded (deaths guardrail, line 127). The primaries of X27, X29, X30 and X31 also failed.
- Line 433 says some findings "survived every check". X25ΓÇôX28 were never re-run against the real baseline or in protected worlds.
- Fix: "survived the checks we applied". Rewrite line 30.

**8. Lines 456, 427, 395 and 438: simulation results read as facts about the game.**
- Line 456 says "in a protective game with rare harms, authored rules dominated". The protection is a guessed X35 parameter, not the game.
- Lines 395 and 438 ("robust", "strong, simple safety rule") are simulator-only.
- Fix: add "in our simulated protected worlds".

**9. The "moderate" world is undisclosed post hoc.**
- X35's moderate world (HEAL 0.10, PROT 0.5, ENV 0.5) was chosen post hoc and is uncalibrated. Yet it is the *primary* world for the confirmatory studies X36ΓÇôX39 (PREREG_X36:23, PREREG_X37_X39:6).
- So those Pass/Fail verdicts depend on an assumed parameter set.
- Fix: disclose in ┬º7 and ┬º9.

**10. Lines 380 and 19 ("main branch now hasΓÇª"): the shipping claim is unverified.**
- This release contains no mod code or diff. The claim rests on internal notes.
- Day jobs have never been run in-game. The storm rule shipped even though its preregistered output criterion failed (X30).
- Fix: "according to the mod's maintainers; not verified in this release; day jobs untested in-game".

**11. Line 235 and abstract line 16: the X29 death mechanism is unsupported.**
- "Half the elites had low health genes" implies the health genes caused the extra deaths.
- `x29b.json` shows a 60-day correlation between health and deaths of only ΓêÆ0.12. Deaths followed low *caution*: the settler with caution 0.21 had 15 of the 58 deaths (`X29_RESULTS.md:94`).
- Abstract line 16's "because the search saw only short games" is a post hoc causal claim.
- Fix: report the caution finding, and soften "because" to "consistent with".

**12. Table 1 (line 116) is incomplete despite its title "Every preregistered primary outcome".**
- It omits X26's registered bayes-vs-learned rule ("prefer bayes") and X26's individuality target (met trivially).
- It omits X24's "social learning adds" rule; that result appears only in the text.
- It omits X31's secondary (storm cost <2.5%, passed).
- The X28 row "full vs B\*-old" is a *prediction*, not a rule.
- Fix: add the missing rows and mark the X28 row as a prediction.

**13. Line 65: the false-aversion definition is not one metric.**
- The definition differs by study: taboo share in X24, true risk <0.02 in X26, a threshold proxy in X34 (red-team point 5).
- The proxy is nonetheless a confirmatory criterion in X34 and X37. The real arm scores 0 by construction.
- Fix: give per-study definitions and flag that X34 and X37 rely on a proxy.

**14. Line 352: the hurt-gate claim leaves out the moderate world.**
- In the moderate world at 60 days, the hurt gate *raised* real-arm deaths from 14 to 17 (`x35b.json`). Mention it.

**15. Line 358: "several times smaller" overstates the source.**
- The digest says "roughly 2ΓÇô3├ù smaller ΓÇª my scaling estimate".
- Fix: "roughly 2ΓÇô3├ù".

**16. Privacy in the released repo (paper.md itself is clean).**
- `prereg/PREREG_X33_X34.md`, `PREREG_X37_X39.md`, both digests and `sim/x33/35/36/37_sim.py` contain mod commit hashes (<commit>, <commit>, <commit>).
- They also contain source paths ([mod source], [mod source]) and a timestamped local results directory (`soak-results\20261205-0007-storm-on`).
- Hashes plus file paths could identify the mod by code search.
- Sanitisation left artefacts: "the the colony mod repo" (PREREG_X33_X34:2) and "real the colony mod" (X37_X39_DIGEST:32).
- Fix: remove or replace the hashes and paths before release.

## NIT

17. **Line 499:** "no result number in the paper is typed by hand" is false. Hand-typed results include "0 deaths in both arms" (399), "Five of six" (225), "storm harms were 0" (243), "~1ΓÇô3%" (145) and "0 deaths" (18). Soften the sentence or trace these values.

18. **Line 18:** the abstract quotes only the strong-world 12-day result (ΓêÆ1.3%). The 60-day result is +0.9%. Give both horizons.

19. **Line 16:** "turned gossip from harmful to helpful". X32's gain was +1.6 [0.2, 3.0] at 12 days and level at 60 days. Say "slightly helpful".

20. **Lines 7 and 328:** "independent" red team. It was another instance of the same model, briefed by the lead, and X28c/X29b came from earlier reviews. Say "separate".

21. **Line 265:** listing the 240-second reflex among the things copied into the `real` arm implies it was modelled. The prereg says it was not.

22. **Line 3 and LICENSE:** the handle "SavoryTuna" ties the work to an online identity. Confirm it is intended. "Copyright ΓÇª Claude research agents" may also not be a valid rights holder.

23. **`paper/render.py:1`:** the docstring refers to `paper_simtool/` and `pst_numbers.py`, which are stale internal names. **`paper/numbers.py:27`:** the label `pct/x30_rules_vs_ownseen_12` actually measures +rules+style0.15. Rename it.

24. **Line 26** says "We did not edit the mod". Add that a separate mod-side workstream made the shipped changes.

**Already disclosed adequately:** the reconstructed baseline (┬º3.4, ┬º5.1); oracle priors (lines 193, 332, 423); the health-pricing confound (line 353); nearest-first destination choice (line 445); interchangeable yield (line 446); no multiplicity correction.
