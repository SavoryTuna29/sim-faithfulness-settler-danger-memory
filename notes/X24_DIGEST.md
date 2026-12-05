# X24 digest: the learned food/danger module vs the coded rules, offline (scripted; x24_run.py)
**Simulation; assumed rates.** Proxy village, PREREG_X24.md. Paired seed bootstrap over 300 test worlds per arm.

## base

| arm | harm/sh (primary) | toxic eats/sh | hungry share | work/sh | deaths/world | false aversion food / region | hours to learn | individuality |
|---|---|---|---|---|---|---|---|---|
| none | 0.0306 [0.03012, 0.03102] | 0.0349 | 0.0000 | 0.0472 | 5.40 | 0.000 / 0.000 | 220 | 0.000 |
| coded | 0.0174 [0.01717, 0.0177] | 0.0176 | 0.0067 | 0.0442 | 1.24 | 0.121 / 0.001 | 73 | 0.318 |
| learned | 0.0090 [0.00868, 0.00928] | 0.0058 | 0.0023 | 0.0432 | 0.23 | 0.058 / 0.023 | 22 | 0.167 |
| noobs | 0.0156 [0.01521, 0.01593] | 0.0142 | 0.0018 | 0.0445 | 0.95 | 0.086 / 0.011 | 72 | 0.554 |

| contrast | primary diff [95% CI] | deaths diff | hungry diff | false aversion food diff |
|---|---|---|---|---|
| learned-coded | -0.00844 [-0.00886, -0.00807] | -1.02 [-1.14333, -0.89333] | -0.00439 [-0.00591, -0.00295] | -0.063 [-0.07124, -0.05457] |
| learned-noobs | -0.00659 [-0.00695, -0.00624] | -0.72 [-0.84333, -0.60333] | 0.00055 [-0.00046, 0.00162] | -0.027 [-0.03407, -0.02012] |
| noobs-coded | -0.00186 [-0.00231, -0.00141] | -0.29 [-0.45, -0.13667] | -0.00494 [-0.00638, -0.00358] | -0.036 [-0.04081, -0.03055] |
| coded-none | -0.01316 [-0.01363, -0.01266] | -4.16 [-4.34333, -3.97333] | 0.00673 [0.00549, 0.00802] | 0.121 [0.11698, 0.12559] |

Guardrails (learned vs coded): deaths pass, hungry pass, work pass (ratio [0.9788, [0.9719, 0.9852]]). **Learned wins: True. Social learning adds: True.**

## harsh

| arm | harm/sh (primary) | toxic eats/sh | hungry share | work/sh | deaths/world | false aversion food / region | hours to learn | individuality |
|---|---|---|---|---|---|---|---|---|
| none | 0.0304 [0.02995, 0.03087] | 0.0348 | 0.0000 | 0.0471 | 5.33 | 0.000 / 0.000 | 220 | 0.000 |
| coded | 0.0174 [0.0171, 0.01769] | 0.0177 | 0.0064 | 0.0439 | 1.27 | 0.119 / 0.001 | 74 | 0.319 |
| learned | 0.0092 [0.00889, 0.00951] | 0.0061 | 0.0027 | 0.0430 | 0.23 | 0.058 / 0.025 | 23 | 0.157 |
| noobs | 0.0159 [0.01547, 0.01628] | 0.0144 | 0.0017 | 0.0444 | 1.06 | 0.085 / 0.012 | 73 | 0.566 |

| contrast | primary diff [95% CI] | deaths diff | hungry diff | false aversion food diff |
|---|---|---|---|---|
| learned-coded | -0.00820 [-0.00861, -0.00783] | -1.04 [-1.17, -0.92667] | -0.00361 [-0.00522, -0.00203] | -0.061 [-0.06873, -0.05363] |
| learned-noobs | -0.00667 [-0.00711, -0.00623] | -0.83 [-0.96667, -0.69667] | 0.00102 [-0.00017, 0.0022] | -0.026 [-0.03318, -0.01928] |
| noobs-coded | -0.00153 [-0.00198, -0.00108] | -0.21 [-0.36675, -0.06] | -0.00464 [-0.00599, -0.00326] | -0.035 [-0.03961, -0.03002] |
| coded-none | -0.01302 [-0.01354, -0.01249] | -4.06 [-4.23008, -3.89] | 0.00636 [0.00518, 0.0076] | 0.119 [0.11564, 0.12336] |

Guardrails (learned vs coded): deaths pass, hungry pass, work pass (ratio [0.9803, [0.9739, 0.9871]]). **Learned wins: True. Social learning adds: True.**

## Model

```
{
 "learned_food": {
  "n_train": 274601,
  "pos_rate": 0.237,
  "val_bce": 0.1511,
  "epochs": 19,
  "val_auc": 0.9791
 },
 "noobs_food": {
  "n_train": 274601,
  "pos_rate": 0.237,
  "val_bce": 0.3081,
  "epochs": 19,
  "val_auc": 0.9106
 },
 "learned_reg": {
  "n_train": 265580,
  "pos_rate": 0.2,
  "val_bce": 0.1828,
  "epochs": 30,
  "val_auc": 0.9497
 },
 "noobs_reg": {
  "n_train": 265580,
  "pos_rate": 0.2,
  "val_bce": 0.4086,
  "epochs": 21,
  "val_auc": 0.7486
 }
}
{
 "base_learned": {
  "food": {
   "auc": 0.9667,
   "brier": 0.0625,
   "n": 248542
  },
  "reg": {
   "auc": 0.9245,
   "brier": 0.0772,
   "n": 236690
  }
 },
 "base_noobs": {
  "food": {
   "auc": 0.9018,
   "brier": 0.1077,
   "n": 239295
  },
  "reg": {
   "auc": 0.7931,
   "brier": 0.1252,
   "n": 228440
  }
 },
 "harsh_learned": {
  "food": {
   "auc": 0.9653,
   "brier": 0.064,
   "n": 248345
  },
  "reg": {
   "auc": 0.9233,
   "brier": 0.0774,
   "n": 236820
  }
 },
 "harsh_noobs": {
  "food": {
   "auc": 0.9021,
   "brier": 0.1076,
   "n": 238211
  },
  "reg": {
   "auc": 0.7935,
   "brier": 0.1256,
   "n": 227260
  }
 }
}
```
numpy forward pass 6.0 µs per call (Python overhead; the C# sketch is the real budget).

_Analysis: see the end of this file, after the post-hoc sections._


## X24b (POST HOC, labelled): learned vs a tuned hand rule with the same social inputs
Hand rule: coded + taboo a food or region when reliability-weighted told blame ≥ T_told or seen blame ≥ T_seen. Tuned on training worlds 0–99 (best: T_told=1.5, T_seen=1.0), tested on the registered 300 test worlds.

| setting | learned primary | coded+social primary | diff [95% CI] | deaths diff | false aversion food (L / C+S) | region (L / C+S) | JSON reproduces x24 |
|---|---|---|---|---|---|---|---|
| base | 0.00898 | 0.01039 | -0.00141 [-0.00172, -0.0011] | -1.08 [-1.24667, -0.92658] | 0.058 / 0.394 | 0.023 / 0.003 | True |
| harsh | 0.0092 | 0.01045 | -0.00125 [-0.00158, -0.00089] | -1.12333 [-1.28333, -0.97] | 0.058 / 0.407 | 0.025 / 0.003 | True |

## X24b (POST HOC, labelled): learned vs a tuned hand rule with the same social inputs + a starving-overrides-taboo rule, tuned with the hunger guardrail too
Hand rule: coded + taboo a food or region when reliability-weighted told blame ≥ T_told or seen blame ≥ T_seen. Tuned on training worlds 0–99 (best: T_told=3.0, T_seen=1000000000.0), tested on the registered 300 test worlds.

| setting | learned primary | coded+social primary | diff [95% CI] | deaths diff | false aversion food (L / C+S) | region (L / C+S) | JSON reproduces x24 |
|---|---|---|---|---|---|---|---|
| base | 0.00898 | 0.01533 | -0.00635 [-0.00673, -0.00602] | -0.77 [-0.88667, -0.65325] | 0.058 / 0.128 | 0.023 / 0.001 | True |
| harsh | 0.0092 | 0.01549 | -0.00628 [-0.00666, -0.00589] | -0.76 [-0.87333, -0.64667] | 0.058 / 0.129 | 0.025 / 0.001 | True |

## Analysis (VS learned-AI track). Simulation; assumed rates.
**Registered result:** the learned module beats the coded rules on the primary measure in both settings, and all guardrails pass.

| | coded | learned | difference [95% CI] |
|---|---|---|---|
| harm per settler-hour | 0.0174 | 0.0090 | −0.0084 [−0.0089, −0.0081], i.e. −49% |
| deaths per world | 1.24 | 0.23 | |
| hungry share | 0.0067 | 0.0023 | |
| work (learned ÷ coded) | | | 0.979 |

**Predictions:**
1. Learned < coded: yes.
2. Learned < learned-noobs: yes, 0.0090 vs 0.0156. Most of the gain comes from observing others. Without it, learning from its own experience alone only edges out taste aversion (−0.0019).
3. False aversion: food yes, 0.058 vs 0.121. Regions no: learned taboos 2.3% of safe regions, against 0.1% for the coded ≥ 2 incidents map.
4. Harsh gossip: the gap does **not** shrink (−0.0066 → −0.0067). Gossip weighted by reliability barely suffers when half the tellers are unreliable. This prediction is half wrong.
5. Individuality: coded 0.32 > learned 0.17. Shared information makes settlers agree. The no-observation arm is the most individual (0.55), but it pays for that in harm.
6. Guardrails pass.

**The fair comparison (post hoc, X24b):** most of the gain could simply be *information*. So I gave a hand-written rule the same social inputs and tuned its thresholds on training worlds:
- **Tuned only against harm**, the rule got close: 0.0104 vs learned 0.0090. But it only got there by tabooing 39% of safe foods. Settlers were hungry 16% of the time, and it had 1.3 deaths per world against learned's 0.23.
- **Held to the same hunger and death limits**, even with a "starving overrides taboos" rule, the best hand rule is weak: 0.0153.

So the learned module's real advantage is *calibration*. It weighs clean meals against blame and knows when the evidence is thin. That is exactly what threshold rules get wrong. A carefully hand-built Bayesian counter could probably match it. The point is that the learning gives that calibration without anyone hand-designing it.

**Caveats:**
- The model is trained on the same generator it's tested on, so it's in-distribution. Every rate here is assumed.
- Its region aversions are higher than the coded map's.
- It has not been near the game. The real test needs the colony mod's actual food-harm rates (`food/DRAFT_QUESTION_TO_MOD.md`, a draft, not sent).

**Port check:** the JSON weights through a plain forward pass reproduce x24 exactly. The C# sketch matches the test vectors to within 5e-10 and costs 0.31 µs per call.
