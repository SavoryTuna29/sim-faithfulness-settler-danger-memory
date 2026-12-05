# X29 build notes

Files: `x29_sim.py` (a copy of `x28_sim.py` plus the genome hook and logging), `x29_run.py` (the prereg pipeline), `x29.json`, `X29_RESULTS.md`, and `x29_run.log` (console log).
Run with `python x29_run.py`. The script sets low CPU priority itself (SetPriorityClass 0x4000), as the existing scripts do.

## What changed in x29_sim.py (default behaviour unchanged)
- `cfg["genomes"]` (8 dicts) applies only when arm == "bayes". For settler i:
  - CAU[i] = caution and "C" is switched on, so the real-price multiplier is 0.4 + 1.2·caution.
  - The death term `q*rem` is multiplied by 2·health.
  - ws = 2·seen and wt = trust. These replace BP's ws/wt in est_risk, where ws multiplies both seen harms and seen exposure.
  - The village map is off (mp = 0), as with wt0.
  - "T" and "S" are removed from indiv, so kt = ks = 1.
- New logging in `st` (it uses no RNG):
  - `risk_taken[i]`: the sum of true_risk[r, bundle] over trips;
  - `slots_alive[i]`;
  - `ev_own/ev_seen/ev_told[i]`: end-of-run harm-event counts, copies of the existing own_h/seen_h/told_h counters;
  - `ws_eff/wt_eff[i]`: the weights those counts get.
- Reproduction check, run at the start of x29_run.py on seeds 20000–20019:
  - every x28 output key is identical in x29 (with no genomes) for "own+seen" and "coded", in both 12-day and 60-day games;
  - B* genomes are identical to own+seen with indiv="" (no CTS).
  - All checks PASS. As a control, comparing two different seeds correctly reports a mismatch.

## Deviations / simplest readings (post hoc labels where relevant)
1. **The avoid-snapshot λ for genome settlers.** The x28 avoid set uses λ_i = 1 + 3·CAU when "C" is on. With genomes, caution takes CTS's C role everywhere, so λ_i = 1 + 3·caution. At caution 0.5 this gives 2.5 = LAM, so B* stays exactly own+seen (which the check confirms). This affects only the avoid-set part of individuality, not behaviour.
2. **The bundle used for boldness.** Boldness uses true_risk (unclipped, summed over causes) at the bundle as realised on the trip: group drops to 0 if fewer than 2 settlers group. Boldness = risk_taken / slots_alive per settler, averaged over settlers, then over worlds.
3. **The counts behind social reliance.** "Seen harms" and "told harms" are counts of harm events (per cause), not the reliability-weighted `told` matrix. Social reliance = (ws·seen + wt·told) / (own + ws·seen + wt·told), and 0 if the total is 0. It is computed per settler and world, then averaged.
4. **One fixed set of training worlds.** The 20 training worlds are drawn once, with the search RNG (seed 29), from seeds 0–999. Every genome and coded's feasibility baseline use the same 20.
5. **The 200 random genomes are used twice.** The 200 genomes that set the bin edges are also the search's 200 starting genomes, evaluated once.
6. **Binning.** There are 8 equal-width bins between the 2.5th and 97.5th percentiles. Values outside that range go into the end bins. Infeasible genomes are never inserted. Parents for mutation are chosen uniformly from the current elites; mutation adds N(0, 0.1) to each gene, clipped to [0, 1].
7. **Distance for farthest-point sampling.** Distance in descriptor space is Euclidean, after dividing each descriptor by its bin-edge span (2.5th–97.5th percentile), so the two axes are comparable. If fewer than 8 elites had reached the median-fitness pool, genomes would be reused cyclically. See X29_RESULTS.md for whether that happened.
8. **The final arms.**
   - B* homogeneous = genomes all {0.5, 0.5, 0, 0.5}, with no CTS.
   - CTS random = x28c's own+seen cfg: bayes=BP, indiv="CTS", reevid, price real, wt0.
   - Elite village = the 8 chosen genomes, assigned to settlers 0–7 in farthest-point order.
   - All arms use seeds 40000–40299, with DAYS set on the module (12, then 60) as x28c_validate.py does.
9. **Individuality.** It is computed as in x26_run.py (code copied: `jd` plus the profile L1). The success test uses the 12-day games; the 60-day value is reported too.
10. **Operationalising the predictions.**
    - Prediction 3b uses point estimates: elite output ≥ 0.97 × B* output.
    - Prediction 4: "high trust" means trust ≥ 0.5, "trust-0" means trust ≤ 0.1 (the genome is continuous), and a "niche row" is a boldness bin.
    - Prediction 4 holds if at least one high-trust elite exists, and in more than half of the rows that hold both kinds, the high-trust mean fitness is lower.
11. **The harm guardrail.** Harm per settler-hour vs coded is reported (paired CI) but, following the prereg's Success list, it is not a success criterion. Hunger: n/a.
12. **Evaluation worlds.** MAP-Elites used 20 evaluation worlds, as specified. The timed estimate was about 15 minutes (≈0.02 s per 12-day world), so the 40-minute cut to 10 worlds was not needed.
13. **The run and a crash after the outputs were written.** The single run took 753 s with 20 evaluation worlds. It crashed on the last line, a console `log("done", json.dumps(...))`, because a numpy bool can't be JSON-serialised. That was AFTER x29.json and X29_RESULTS.md had been fully written (the JSON dump has a numpy-safe `default`). The line is now fixed in x29_run.py (it casts to bool). The final A/B was NOT re-run, so it stays run once, as the prereg requires. The traceback is in x29_run.log.
14. **Observed, not a change:** fewer than 8 qualified elites never happened (32 were in the pool), so no genome was reused. Coded had 0 deaths on the 20 training worlds, so feasibility meant at most 1 death in 20 worlds; 1545 of the 2000 evaluations were feasible.
