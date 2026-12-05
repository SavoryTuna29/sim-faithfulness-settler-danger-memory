# PREREG X32: gossip that carries trips, with deduplication
Registered 2026-12-04, before any X32 run. Offline: `food/x32_sim.py` is x31_sim plus cfg hooks that are off by default. No mod contact. **Simulation; assumed rates.**

## Why
- **X28: gossip hurt.** My gossip passed on bare harms (place, threat) with no trips behind them, so every told harm pushed risk up and nothing pulled it down. A harm that had been both seen and told was counted twice.

## Change (`gossip_trips`)
Each evening, every settler tells the others about **every trip it made that day, harmed or not**: (place, context, the list of harms).
- **Listener k, for each report from j:**
  - **Deduplication:** if k was at the same place in the same slot, k already saw that trip. The report isn't counted, and k only uses it to update its estimate of j's reliability (was the place right?).
  - **Otherwise:** told exposure in that context grows by rel(j), and told harms by rel(j).
- **Unreliable tellers:** the same two unreliable settlers misreport the place 40% of the time, as before.
- **Counter:**
  - The told harms enter the numerator, weighted by wt · trust, as before.
  - **New:** the told exposure enters the denominator with the same weight.
- **`no_map`:** the shared village harm map is switched off, so the gossip arms differ only in how gossip is done.

## Arms
Fresh seeds 70000–70299, at 12 and 60 days, run once. h = 0, the X28/X30 accounting.
- coded;
- **own+seen** (X28's best; no gossip, no map);
- **+old gossip** (X28's bare-harm gossip, wt = 1 as tuned, no map);
- **+trip gossip** (wt = 1, no map).

All other counter settings are as X28 own+seen: real price, CTS, the two-source rule.

## Measures
- output;
- deaths (raw totals and a paired CI);
- harm per settler-hour;
- false aversion (the share of safe places avoided);
- individuality (avoid-set Jaccard).

## Success
1. **Trip gossip beats old gossip on output** (the 12-day paired CI lies above 0).
2. **Trip gossip vs own+seen: the 12-day output CI lies above 0** ("gossip now helps"), and its 60-day raw death total is ≤ own+seen's.

## Predictions (credence)
1. Trip gossip beats old gossip (0.8).
2. Trip gossip beats own+seen on output (0.45). It's more data, but it comes with the unreliable tellers' noise.
3. Trip gossip has lower false aversion than both (0.6).

## Deviations
None. The results are in X32_DIGEST.md: both criteria passed.
