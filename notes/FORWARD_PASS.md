# Food/danger module: JSON weight format and forward pass (X24; sketch, not wired in)
**Files** (all in `vs_learned/food/`):
- `x24_weights.json`: four models.
  - `learned_food` and `learned_reg` are the candidates for the mod.
  - `noobs_*` are the ablation.
- [mod source]: a C# forward pass plus the decision rule.
- `x24_testvectors.json`: inputs and expected outputs for checking a port.

## Format (one object per model)
| key | meaning |
|---|---|
| `kind` | `food` or `reg` |
| `inputs` | feature names in order. This is the contract with the feature extractor. |
| `transform` | `log1p(max(x,0))`, applied to every raw input |
| `mu`, `sd` | per-input standardisation after the transform: z = (t − mu)/sd |
| `W1` [n_in × 16], `b1` [16] | hidden layer, `tanh` |
| `W2` [16], `b2` | output, `sigmoid` → P(harmful) |
| `val_bce` | validation loss at export (for provenance) |

**Forward pass:** p = σ( Σ_k tanh( Σ_i z_i·W1[i,k] + b1[k] )·W2[k] + b2 ). The Python forward pass in `x24b_posthoc.py` reads only this JSON, and it reproduced x24's learned results exactly.

## Feature definitions (the mod would have to log or compute these per settler)
**Food (per settler, per food type, at decision time):**

| feature | definition |
|---|---|
| own_eats | how many times this settler ate the type |
| own_blame | Σ over its own sicknesses of this type's timing share (lognormal delay, median 8 h, σ 0.7), among its eats in the 36 h before |
| own_clean | its eats over 24 h old with no sickness within 24 h after |
| seen_eats, seen_blame, seen_clean | the same, for other settlers' meals and sicknesses that this settler saw |
| told_blame | Σ of gossip claims naming this type, each weighted by the listener's estimate of the teller's reliability: (agree + 1)/(checked + 2), default 0.75 |
| told_n | the number of those claims |
| prior | the category base rate |
| days | days elapsed |
| is_staple | 1 for a staple, else 0 |
| total_sick | sicknesses it had itself, plus sicknesses it saw |

**Region:**

| feature | definition |
|---|---|
| own_visits, own_inc | its own visits to the region, and its own incidents there |
| seen_visits, seen_inc | co-present visits and incidents it saw |
| told_inc | reliability-weighted gossip claims of incidents |
| map_inc | the village incident map: X14 counts |
| prior | the prior (0.2) |
| days | days elapsed |

## Decision rule (from `FoodDangerRule`)
1. Compute confidence = n_eff/(n_eff + 3).
2. Below confidence 0.2, the coded verdict stands.
3. If P ≥ 0.9 and confidence ≥ 0.5, veto the option.
4. Otherwise, add −2·P to the coded ranking's value.

**Cost:** about 210 multiply-adds and 16 tanh per call. That's around 1 µs in C#, which is far under the 1 ms budget.

**Caution:** the weights are trained on a proxy with assumed rates. Before any in-mod use, the sim must be re-fitted to the colony mod's real food-harm rates and delays, and the model retrained (see the draft question to the mod session).

**Port check, done 2026-11-30:**
- The sketch compiles under .NET 10 in a scratch project, outside the mod.
- It matches all 24 test vectors to within 4.5e-10.
- It costs 0.31 µs per call on the local machine, measured over 1M calls in Release.
