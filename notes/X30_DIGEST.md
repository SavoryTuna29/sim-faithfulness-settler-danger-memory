# X30 digest: storm and dusk rules, plus per-settler response styles
2026-12-04. Pre-registered in PREREG_X30.md, run once on fresh seeds 50000–50299. **Simulation; assumed rates.** No mod contact.

Code: `food/x30_sim.py` is x28_sim plus three cfg hooks that are off by default. With the hooks off it gives the same result as x28 (checked on seed 30001). Runner: `food/x30_run.py`. Results: `food/x30.json`.

## Results (300 worlds each)

| arm | 12-day output | vs own+seen | 60-day output | 60-day deaths | storm harms (60 days) | profile L1 (12 / 60 days) |
|---|---|---|---|---|---|---|
| coded | 159.0 | −13.5 | 754.8 | 159 | 0 | 0.057 / 0.034 |
| own+seen (X28) | 172.6 | 0 | 850.0 | 50 | 3640 | 0.083 / 0.044 |
| +rules | 164.3 | −8.3 [−9.4, −7.2] | 814.1 | 8 | 0 | 0.077 / 0.039 |
| **+rules+style0.15** | 163.8 | −8.7 [−10.1, −7.4] | 811.3 | **5** | 0 | 0.090 / 0.058 |
| +rules+style0.3 | 163.3 | −9.3 [−10.7, −7.8] | 807.7 | 5 | 0 | **0.113 / 0.087** |

Every rules arm still beats coded: 12-day output CIs vs coded all lie above 0 (+4.2 to +5.3), and 60-day output is +53 to +59.

## Against the pre-registered criteria (primary arm +rules+style0.15)
1. **Output non-inferiority (≥ −3% of own+seen, which is −5.2): FAIL.** The cost is −8.7 (−5.1%). Almost all of it comes from the storm rule, not from style: style costs only −0.46 vs +rules. Under my assumed rates, a storm trip is mostly a minor injury plus a full yield, so walking into storms "pays". The rule trades about 5% output for safety.
2. **Deaths: PASS.** 60-day deaths fell from 50 to 5, and the paired CI is below 0. 60-day output vs coded is above 0.
3. **Storm harms = 0: PASS.** The rule is wired in.
4. **Profile individuality up vs own+seen: PASS**, but smaller than predicted:
   - 12 days: +9%, CI [+0.005, +0.009]. Prediction 2 (≥ +50%) was wrong.
   - 60 days: +30%.
   - style0.3 gives +37% at 12 days and +96% at 60 days, for −1.0 output vs +rules.

**Predictions:**
- Rules cut deaths: right.
- Rules cost < 2% output: wrong (5%).
- Style0.15 at +50% L1: wrong.
- Style0.3 costs more than 3%: wrong. It costs about 0.6% vs +rules.

## What this means for the colony mod (my reading, not a pre-registered claim)
- **Response style is a cheap individuality knob.** A fixed per-settler taste for going armed, packing gear, going in company, or going out in the evening shows up in behaviour, and costs under 1% output at s = 0.3. It's the behaviour-level individuality that X29 lacked.
  - Avoid-set individuality is unchanged.
  - In the mod, tastes would come from traits (brave → armed, prudent → gear, sociable → group, night-owl → evening). That fits the soft personality-job drift decision.
- **The storm and dusk rules are the safety floor.** Their cost depends on the real storm harm rate. If temporal storms in the real game are as dangerous as players expect (drifters), the simulated cost overstates it. This is one more reason to send the read-only harms question (`food/DRAFT_QUESTION_TO_MOD.md`, still unsent, the human director's call).
- **"Go by day" is still unused.** Evening share stays at about 0.50 in every arm. The dusk rule only affects hurt settlers. A real "wait for morning" choice would need the planner to compare tonight with tomorrow morning, and this one-slot planner can't do that. It's next on the list.

## Mod sketch (for the mod's developers to adopt or not; the study did not edit the mod)
```csharp
// per settler, fixed at spawn from traits, each in [-1, 1]
float tArmed, tGear, tGroup, tEvening;
// in trip scoring, after the harm-priced utility:
util += S * meanYield * (tArmed*armed + tGear*gear + tGroup*group + tEvening*(isEvening?1:0)); // S ~ 0.3
// hard rules before scoring:
if (stormForecastThisSlot) stayHome();
if (isEvening && health < 0.5f) stayHome();
```
