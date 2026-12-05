# PREREG X33 + X34: the real hand-crafted baseline, and the combined ship candidate
Registered 2026-12-04, before any X33 or X34 run. Offline: `food/x33_sim.py` is x32_sim plus a `real` arm. **Simulation; assumed rates.** I read the colony mod repo at commit <commit> and did not edit it.

## X33: what the real hand-crafted rules do (copied, file:line)

| real rule (the colony mod @ <commit>) | in the sim (`real` arm) |
|---|---|
| [mod source]: no trip beyond the mod while a temporal storm is on or due within the mod (3 h) | storm slot → home |
| [mod source]: no trip in the evening (17:30–04:30, `:54-58`) below the mod (0.5) | evening slot with health < 0.5 → home |
| [mod source]: taste from Bravery, Prudence, Sociability and NightOwl, each in [−1, 1]. With chance the mod (0.3) × strength, it takes a weapon, packs food, or asks a mate along. An evening trip is put off with chance 0.3 × −evening taste. | the same probabilities. The taste vector is the sim's per-settler uniform[−1, 1]^4. |
| [mod source]: a place where it met danger is avoided for 240 s within 14 blocks | **no persistent place avoidance.** 240 s is far shorter than a sim slot. |
| [mod source]: after dark, only the truly starving go out for food | n/a: no hunger in this harness. Night (after 21:00) is outside the sim's two slots. |
| no rule arms settlers for caves, or gears them for mountains and savanna | none. The X24–X32 "coded" reconstruction had these, plus a village harm-map avoidance; the real code has neither. |

- **Where it chooses to go:** a softmax on yield, as in the reconstruction.
- **Simplifications, written down now:**
  - Day and evening slots are equal length. In the game, the evening runs 17:30–21:00 against a 06:00–17:30 day.
  - A taste-group trip counts as grouped even if no other settler picks the same place, because the real code drags an idle mate along.
  - The storm schedule and harm rates remain my assumptions. The mod session has been asked for the real numbers, which hadn't arrived at registration.

**X33 is descriptive, with no pass/fail.** On X34's seeds it reports real vs reconstructed coded vs own+seen (X28's counter): output, deaths, and false aversion.

## X34: the combined ship candidate vs the REAL baseline
**Candidate:**
- the danger counter with the real-cost price;
- personality-scaled caution (CTS);
- the two-source rule;
- trip-carrying deduplicated gossip, with no village map;
- the storm and dusk rules as a floor (the same as the real code);
- taste at 0.3 (utility form, X30).

h = 0, as in X24–X32.

- **Seeds:** fresh, 80000–80299. Run once, at 12 and 60 days.
- **Primary:** the 12-day output paired CI vs real lies above 0.
- **Guardrails:**
  - the 60-day raw death total is ≤ real's, and the paired CI isn't above 0;
  - false aversion: the 60-day mean is ≤ 0.10 in absolute terms. Real avoids nothing, so "≤ real" would be trivially failed. 0.10 is just above own+seen's 0.07 in X32.
- **Also reported:**
  - 60-day output;
  - harm per settler-hour;
  - profile individuality;
  - each piece's contribution: the candidate minus one piece, for gossip, taste and rules.

**Predictions:**
- the candidate beats real at 12 days (0.85);
- its 60-day deaths are ≤ real's (0.8);
- its false aversion is ≤ 0.10 (0.7);
- the real baseline has fewer deaths than the reconstructed coded (0.6), because the storm and dusk rules outweigh the lost map.

## Deviations
None. The results are in X33_X34_DIGEST.md: all X34 criteria passed, and prediction 4 was wrong (real 360 deaths vs reconstructed 136).
