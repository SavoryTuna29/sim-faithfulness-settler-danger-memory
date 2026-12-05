# X40 digest: cause-aware danger memory (the human director's idea)
2026-12-05. Pre-registered in PREREG_X40.md, run once on fresh seeds 120000–120299 in the moderate world. **Simulation; the spawn and residency dynamics are ASSUMED,** pending real game facts.

Code: `food/x40_sim.py` (x37_sim plus hooks, which give the same result when off), `food/x40_run.py`. Results: `food/x40.json`.

## 60-day results

| arm (shipped rules + day jobs + …) | output | harms per village | deaths | long-run wrongly avoided places | visibility |
|---|---|---|---|---|---|
| no memory (shipped) | 953.6 | 49.9 | 1 | 0 | 0.02 |
| memo3 (X39) | 946.2 | 49.7 | 1 | 0.062 | 0.27 |
| **causemem (own only)** | **948.0** | 49.2 | 0 | **0.006** | 0.19 |
| causemem + gossip (primary) | 938.9 | 46.6 | 0 | 0.030 | 0.19 |
| counter + day jobs (reference; its avoid metric differs) | 918.5 | 31.5 | 0 | 0.34 | 0.09 |

## Against the criteria (primary: causemem+gossip vs memo3, 60 days)
1. **False aversion lower: PASS.** −0.032 [−0.037, −0.027].
2. **Output not lower: FAIL.** −7.4 [−10.6, −4.1], about −0.8%.
3. **Harms not higher: PASS.** −3.0 [−3.9, −2.1].

**Secondary:** harms are lower than with no memory (−3.3 [−4.2, −2.4]): PASS.

The τ sweep (transient 0.5–3 days, resident 2–10 days) gives the same direction in every setting.

## Reading
- **The director's intuition holds in the sim.**
  - Forgetting a harm by what caused it cuts long-run wrongly avoided places about **10× compared with memo3** (0.006 vs 0.062, own-memory version).
  - Settlers still visibly avoid a place right after a harm (visibility 0.19).
  - **The own-only version costs nothing vs memo3** (output +1.8 [−0.8, +4.4], harms level), and it's 0.6% below no memory.
- **Gossip on top** cuts harms a further 6%, but costs about 1% output and brings back some wrong avoidance (0.006 → 0.030). That's why the pre-registered primary arm failed on output.
- **Recommendation:** if a danger memory is built, use the **cause-aware, own-experience version**. Add gossip only for talk, or at a lower weight.
- **The full counter abandons places under changing dangers:** 34% of currently safe places, by its own threshold rule. That fits the director's concern, though the metric isn't identical.
- **What must come from the game:** how long residents stay, how often transients spawn, and what the mod logs as the cause of a harm.

## Real game facts (from the mod's maintainers, VS 1.22.3 asset configs; despawn semantics partly unverified)
- **Creatures despawn relative to PLAYERS, not settlers.**
  - Wolves and bears go after ≥300 s once no player is within 16 blocks and the light is below 8. Their life is capped at 14–21 days.
  - Drifters go within seconds to 30 s once no player is near.
- **Wolves and bears have no home anchor or territory.** Spawns are runtime, around players, in darkness (block light ≤7), and climate-limited. There are no dens.
- **So "a bear hurt me here" predicts "dangerous animals are possible in this terrain and climate away from light",** not "this bear again". A specific animal is short-lived away from players.
- **The mod has no persistent harm log with causes yet.** The damage source has a type (entity, fall, drown, weather) and the attacker's code and id, so a log line is a small addition.

**Implications for X40:**
- The "resident" class should decay *fast*, like transients, when far from the player. The sweep's short setting (transient 0.5 days, resident 2 days) gave the same direction: wrongly avoided places 0.028, harms −3.3 vs memo3.
- What persists in the real game is **terrain and darkness**. A real-game memory could key the lasting part on place features (dark, biome, terrain), and treat creature encounters as short-lived.
- **The first build step is the harm log** (who, cause, attacker code, position, health, time). It gives the real rates every danger design needs.
