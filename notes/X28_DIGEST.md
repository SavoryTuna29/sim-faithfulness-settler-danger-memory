# X28 digest (scripted; x28_run.py). Simulation; assumed rates.
Primary: total village output per world (300 paired worlds). Guardrails vs coded: deaths, harm.

| arm | output/world | vs coded [CI] | harm/sh | deaths/world | guardrails |
|---|---|---|---|---|---|
| coded | 159.1 | [0.0, [0.0, 0.0]] | 0.00916 | 0.03 | {'deaths': True, 'harm': True} |
| B*-old | 170.7 | [11.6009, [9.5139, 13.7093]] | 0.00739 | 0.037 | {'deaths': True, 'harm': True} |
| full | 165.3 | [6.1998, [4.2698, 8.2748]] | 0.00796 | 0.027 | {'deaths': True, 'harm': True} |
| own+seen | 171.44 | [12.3392, [10.4066, 14.3282]] | 0.00797 | 0.017 | {'deaths': True, 'harm': True} |
| own | 169.4 | [10.3027, [8.3006, 12.296]] | 0.0078 | 0.033 | {'deaths': True, 'harm': True} |
| oracle | 169.03 | [9.9305, [8.0083, 11.827]] | 0.01012 | 0.167 | {'deaths': False, 'harm': False} |
| L-mult-x | 165.85 | [6.7486, [4.6874, 8.8481]] | 0.00786 | 0.043 | {'deaths': True, 'harm': True} |

Value-of-information ladder (output differences): {"own+seen - own": [2.0366, [0.7978, 3.3269]], "full - own+seen": [-6.1394, [-7.5814, -4.6695]], "oracle - full": [3.7307, [1.8929, 5.62]], "full - own": [-4.1028, [-5.6808, -2.4862]], "oracle - own": [-0.3722, [-1.8044, 1.0471]]}

full minus B*-old: output [-5.401, [-7.346, -3.4722]], deaths [-0.01, [-0.0367, 0.0167]]
L-mult-x minus full: [0.5488, [-1.0536, 2.1199]] (matches within 5%: True)

Exploration recovery (learned vs designer; target within 30%): {"wolf armed": {"learned": 0.476, "designer": 0.5, "within30": true}, "bear armed": {"learned": 0.46, "designer": 0.5, "within30": true}, "hyena armed": {"learned": 0.433, "designer": 0.5, "within30": true}, "drifter armed": {"learned": 0.483, "designer": 0.5, "within30": true}, "cold gear": {"learned": 0.102, "designer": 0.15, "within30": false}, "heat gear": {"learned": 0.184, "designer": 0.15, "within30": true}}

_Analysis (VS learned-AI track). Simulation; assumed rates._

**The objective was total village output.** Every counter version beats the coded rules on output, by +6 to +12 per world (+4% to +8%), with the death and harm guardrails passing. The one exception is the oracle.

**Predictions:**
1. Half held. full beats coded (+6.2 [4.3, 8.3]). But full does **not** beat B*-old (−5.4 [−7.3, −3.5]).
2. **Failed.** The real price doesn't lower deaths against B*-old (−0.01, CI spans 0).
3. **Mixed, and the most useful result.** Value of information, step by step:

| step | output difference [95% CI] | what it means |
|---|---|---|
| own → own+seen | **+2.0 [0.8, 3.3]** | what a settler *saw* is worth having. This is the first positive value of observation in the proxy line. |
| own+seen → full | **−6.1 [−7.6, −4.7]** | adding gossip and the village map *costs* output. Both report harms without the trips they came from, which inflates the danger and causes over-avoidance. This is the same signal as X27's fitted w_t = 0. |
| full → oracle | +3.7 [1.9, 5.6] | but the oracle only equals own (−0.4, CI spans 0), and it fails the guardrails: deaths 0.17 vs coded 0.03 |

So even the real-cost price still underprices the risk of dying. A myopic, one-trip rule with exact rates takes risks that compound across trips.

4. **Failed narrowly, 5 of 6.** Exploration (30% of training trips with random responses) made the response effects identifiable. armed came out ×0.43–0.48 against 0.5 for all four threat causes, and gear came out ×0.18 against 0.15 for heat. Cold gear landed at ×0.10 against 0.15, which is −32%, just outside the ±30% band. In X27, without exploration, they were unidentifiable (×1.0).
5. **Held.** L-mult-x matches full (+0.5 [−1.1, +2.1]).

**Best tested setting:** **own+seen** (real price, no gossip, no map): output 171.4 (+12.3 over coded), deaths 0.017, harm below coded. It's tied with B*-old (170.7).

**What X24–X28 add up to:** see TRACK_B_SUMMARY.md. The proxy line is now parked. The next real gain needs the colony mod's actual rates.


## X28c (POST HOC validation, labelled; prompted by the independent red-team review by a second Claude instance)
**Fresh test seeds 30000–30299, never used before, run once, with 12-day and 60-day games** (`food/x28c_validate.py`, `food/x28c.json`).

**12 days:**

| arm | output vs coded |
|---|---|
| B*-old | +11.8 [9.4, 14.1] |
| full | +6.2 [4.1, 8.2] |
| own+seen | +12.9 [11.0, 14.9] |

Deaths in total: coded 7, B*-old 6, full 9, own+seen 12. That's not distinguishable.

**60 days:**

| arm | output vs coded | deaths in total |
|---|---|---|
| coded | — | 156 |
| B*-old | +74 [64, 84] | 93 |
| full | +37 [29, 45] | 23 |
| own+seen | +86 [78, 94] | 44 |

All three counter arms have significantly fewer deaths than coded. The safety does not fade over long games. Over 60 days, coded's false aversion grows to 0.53 (its village map accumulates), against 0.07 for own+seen.

**Confirmed gaps:**
- every counter arm walks into forecast storms (about 3,300–3,500 storm harms per 300 villages over 60 days, against coded's 0);
- evening-trip share is about 50% in every arm, so "go by day" is never chosen.
