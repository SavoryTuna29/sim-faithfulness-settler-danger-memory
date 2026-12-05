"""X28 village (x27 + rest-after-harm, real-cost harm price, exploration in behaviour policies; PREREG_X28.md).
X27 village (copy of x26_sim + X27 hooks: learned priors/multipliers/attribution, both-slot gossip fix, witness stats,
visible injuries, trip logs). PREREG_X27.md. Simulation; assumed rates.
Arms: none | coded | learned | noobs | bayes; cfg: indiv ("CTS"), reevid, bayes params, lam."""
import numpy as np

NS, DAYS, R = 8, 12, 12
BIOMES = ["forest"] * 3 + ["plain"] * 2 + ["savanna"] * 2 + ["mountain"] * 2 + ["river"] * 2 + ["cave"]
BNAMES = ["forest", "plain", "savanna", "mountain", "river", "cave"]
CAUSES = ["wolf", "bear", "hyena", "drifter", "storm", "cold", "heat", "fall", "drown"]
C = {c: i for i, c in enumerate(CAUSES)}; NC = len(CAUSES)
PRED = [C["wolf"], C["bear"], C["hyena"]]
BASE = {"forest": dict(wolf=0.04, bear=0.03, drifter=0.01, fall=0.01), "plain": dict(wolf=0.01, drifter=0.01, fall=0.01),
        "savanna": dict(hyena=0.05, heat=0.10, drifter=0.01, fall=0.01), "mountain": dict(bear=0.03, cold=0.10, fall=0.06, drifter=0.01),
        "river": dict(drown=0.04, drifter=0.01, fall=0.01), "cave": dict(drifter=0.12, fall=0.01)}
# context bundles: (armed, gear, group); slot context: night (evening slot), storm
BUNDLES = [(a, g, gp) for a in (0, 1) for g in (0, 1) for gp in (0, 1)]
COST = lambda a, g, gp: (0.9 if a else 1.0) * (0.85 if g else 1.0) * (0.75 if gp else 1.0)
LAM, TEMP, HURT = 2.5, 0.3, 0.3
CLS = {c: ("res" if C[c] in PRED else "tra" if c in ("drifter", "storm") else "ter") for c in CAUSES}   # X40 cause classes
DAYJOB = np.array([b in ("forest", "savanna", "mountain", "cave") for b in BIOMES])   # X36
HEAL, PROT, ENV = 0.05, 1.0, 1.0   # X35: world protections (healing per slot; creature-harm factor from fleeing/fighting), same for every arm
DEATH_COST = 20.0   # X26b: a death forfeits about 20 trips of yield


def mult(night, storm, a, g, gp):
    m = np.ones(NC)
    for p in PRED: m[p] = (3 if night else 1) * (0.35 if gp else 1) * (0.5 if a else 1)
    m[C["drifter"]] = (4 if night else 1) * (5 if storm else 1) * (0.5 if a else 1) * (0.6 if gp else 1)
    m[C["storm"]] = 1.0 if storm else 0.0
    m[C["cold"]] = (0.15 if g else 1) * (1.5 if night else 1); m[C["heat"]] = 0.15 if g else 1
    m[C["fall"]] = 2.5 if night else 1; m[C["drown"]] = 2 if night else 1
    return m


PRIOR = np.zeros((len(BNAMES), NC))      # designer knowledge: expected base rate per (biome, cause)
for bi, b in enumerate(BNAMES):
    for c, v in BASE[b].items(): PRIOR[bi, C[c]] = v * (1.25 if C[c] in PRED else 1.0)
    PRIOR[bi, C["storm"]] = 0.15
BIO = np.array([BNAMES.index(b) for b in BIOMES])
KI = lambda night, storm, bi: (int(night) * 2 + int(storm)) * 8 + bi      # 32 trip contexts
CTX32 = [(n, s_, *BUNDLES[b]) for n in (0, 1) for s_ in (0, 1) for b in range(8)]
MULT32 = np.array([mult(n, s_, a, g, gp) for n, s_, a, g, gp in CTX32])     # 32 x NC, designer multipliers
NF = NC + len(BNAMES) + 5 + 12           # learned input width


class Mem:
    def __init__(s):
        z = lambda *sh: np.zeros(sh)
        s.ot, s.otn, s.oh, s.ohn, s.ohp = z(R), z(R), z(R, NC), z(R, NC), z(R, NC)   # own trips, own night trips, own harms (all/night/protected)
        s.st, s.stn, s.sh, s.shn = z(R), z(R), z(R, NC), z(R, NC)                     # seen
        s.told = z(R, NC); s.rel = {}
        s.oexp, s.sexp = z(R, NC), z(R, NC)            # multiplier-weighted exposure (bayes only: designer structure)
        s.src = [[set() for _ in range(NC)] for _ in range(R)]
        s.octx, s.sctx, s.tctx = z(R, 32), z(R, 32), z(R, 32)            # own / seen trip counts per context (X27)

    def rel_est(s, j):
        a, c = s.rel.get(j, (0, 0)); return 0.75 if c == 0 else (a + 1) / (c + 2)


def features(m, mapc, day, night, storm, kt=1.0, ks=1.0, social=True, reev=False):
    """Rows for every (region, cause, bundle): shape (R*NC*8, NF), log1p on counts. Order: r, c, bundle."""
    w = np.ones((R, NC))
    if reev:
        n_src = np.array([[len(m.src[r][c]) for c in range(NC)] for r in range(R)])
        w = np.where((n_src < 2) & (mapc < 2), 0.5, 1.0)
    ev = [np.repeat(m.ot[:, None], NC, 1), np.repeat(m.otn[:, None], NC, 1), m.oh * w, m.ohn * w, m.ohp * w]
    if social:
        ev += [ks * np.repeat(m.st[:, None], NC, 1), ks * np.repeat(m.stn[:, None], NC, 1), ks * m.sh * w, ks * m.shn * w, kt * m.told * w, mapc * w]
    else:
        ev += [np.zeros((R, NC))] * 6
    ev += [np.full((R, NC), day)]
    E = np.log1p(np.maximum(np.stack(ev, -1), 0))                       # R, NC, 12
    oc = np.broadcast_to(np.eye(NC)[None], (R, NC, NC)); ob = np.broadcast_to(np.eye(len(BNAMES))[BIO][:, None], (R, NC, len(BNAMES)))
    base = np.concatenate([oc, ob, E], -1)                                # R, NC, NC+6+12
    ctx = np.array([[night, storm, a, g, gp] for a, g, gp in BUNDLES], float)   # 8, 5
    X = np.concatenate([np.broadcast_to(base[:, :, None], (R, NC, 8, base.shape[-1])), np.broadcast_to(ctx[None, None], (R, NC, 8, 5))], -1)
    return X.reshape(-1, NF)


def run_world(seed, arm, model=None, cfg=None, log=None, logfrac=0.1):
    cfg = cfg or {}; rng = np.random.default_rng(seed); wr = np.random.default_rng(seed + 7_000_000); pr = np.random.default_rng(seed + 9_000_000); lr = np.random.default_rng(seed + 5_000_000)
    IND = set(cfg.get("indiv", "")); REEV = cfg.get("reevid", False); BP = cfg.get("bayes", {}); social = arm != "noobs"
    theta = np.zeros((R, NC)); yld = wr.uniform(0.8, 1.6, R)
    for r, b in enumerate(BIOMES):
        for c, v in BASE[b].items(): theta[r, C[c]] = v * (wr.uniform(0, 2.5) if C[c] in PRED else 1.0)
        theta[r, C["storm"]] = 0.15
    unrel = set(wr.choice(NS, 2, replace=False).tolist())
    DYN = cfg.get("dyn"); drng = np.random.default_rng(seed + 17_000_000); theta0 = theta.copy()
    pres = drng.random((R, NC)) < 1 / 3 if DYN else None
    TAU = cfg.get("tau", {"ter": 20.0, "tra": 1.0, "res": 5.0}); CM = cfg.get("causemem"); EV = [[] for _ in range(NS)]   # X40 events [day, r, cls, w]
    def cscore(i, day):
        sc = np.zeros(R)
        for d0, r0, cl, w in EV[i]: sc[r0] += w * np.exp(-(day - d0) / TAU[cl])
        return sc
    storms, d = set(), int(wr.integers(2, 5))
    while d < DAYS: storms.add((d, int(wr.integers(0, 2)))); d += int(wr.integers(4, 7))
    CAU, TRU, SLF = pr.random(NS), pr.random(NS), pr.random(NS)
    MEMO = [[[] for _ in range(R)] for _ in range(NS)]
    HV = cfg.get("home_val", 0.0)
    STY = np.random.default_rng(seed + 13_000_000).uniform(-1, 1, (NS, 4)); SS = cfg.get("style", 0.0)   # X30: per-settler response taste (armed, gear, group, evening)
    lam = [1 + 3 * CAU[i] if "C" in IND else LAM for i in range(NS)]
    M = [Mem() for _ in range(NS)]; alive = [True] * NS; health = [1.0] * NS
    mapc = np.zeros((R, NC)); MULTS = {}
    st = dict(harm=0, by_cause=np.zeros(NC), deaths=0, deaths_by=np.zeros(NC), yld=0.0, sh=0.0, n_trips=0, armed=0, gear=0, group=0, night=0,
              seq=[[] for _ in range(NS)], home=0, home_eve=0, deferred=0, dj_eve=0, fa=[], prof=np.zeros((NS, 5)), ntr=np.zeros(NS), avoid={})

    def M_(night, storm):
        k = (night, storm)
        if k not in MULTS: MULTS[k] = np.stack([mult(night, storm, *b) for b in BUNDLES], 1)   # NC x 8
        return MULTS[k]

    def est_risk(i, day, night, storm):
        """Estimated per-trip risk for every (region, bundle): R x 8 (sum over causes)."""
        m = M[i]; kt = 0.25 + 1.25 * TRU[i] if "T" in IND else 1.0; ks = 1.2 - 0.8 * SLF[i] if "S" in IND else 1.0
        if arm in ("learned", "noobs"):
            X = features(m, mapc, day, night, storm, kt, ks, social, REEV)
            p = model(X).reshape(R, NC, 8); return p.sum(1)
        # bayes: Beta-Binomial per (region, cause) on the base rate, exposure weighted by the known multiplier
        s0, ws, wt, kap = BP.get("s0", 2), BP.get("ws", 1), BP.get("wt", 1), BP.get("kap", 0.5)
        MU = cfg.get("mults", MULT32)
        if cfg.get("ws_c") is not None: ws = np.asarray(cfg["ws_c"])[None]
        if cfg.get("wt_c") is not None: wt = np.asarray(cfg["wt_c"])[None]
        if cfg.get("own_only"): ws, wt = 0.0, 0.0
        if cfg.get("wt0"): wt = 0.0                     # X28 own+seen: no gossip
        w = np.ones((R, NC))
        if REEV:
            n_src = np.array([[len(m.src[r][c]) for c in range(NC)] for r in range(R)]); w = np.where((n_src < 2) & (mapc < 2), 0.5, 1.0)
        m0 = np.clip((cfg["prior"] if cfg.get("prior") is not None else PRIOR)[BIO], 1e-4, 0.9)
        if cfg.get("s0_bc") is not None: s0 = cfg["s0_bc"][BIO]
        mp = 0.0 if (cfg.get("own_only") or cfg.get("wt0") or cfg.get("no_map")) else mapc
        oexp, sexp = m.octx @ MU, m.sctx @ MU
        texp = m.tctx @ MU if cfg.get("gossip_trips") else 0.0   # X32: told exposure
        H = w * (m.oh + ws * ks * m.sh); Hs = np.maximum(H + wt * kt * w * m.told, w * mp)
        a = s0 * m0 + Hs; b = s0 * (1 - m0) + (np.maximum(0.0, oexp + ws * ks * sexp + wt * kt * w * (texp - m.told) - H) if cfg.get("gossip_trips") else np.maximum(0.0, oexp + ws * ks * sexp - H))
        mu = a / (a + b); sd = np.sqrt(a * b / ((a + b) ** 2 * (a + b + 1)))
        th = np.minimum(mu + kap * sd, 0.95); th[:, C["storm"]] = m0[:, C["storm"]]   # storm risk is forecast public knowledge
        if cfg.get("oracle"): th = theta.copy()                                         # X27b post hoc: true rates (headroom check)
        return th @ MU[KI(night, storm, 0):KI(night, storm, 0) + 8].T

    st.update(w_harms=0, w_seen=0, w_told=0, w_vis=0, own_h=np.zeros(NS), seen_h=np.zeros(NS), told_h=np.zeros(NS))
    triplog = cfg.get("triplog"); rest = [False] * NS; xr = np.random.default_rng(seed + 11_000_000); XP = cfg.get("explore", 0.0)
    for day in range(DAYS):
        if DYN:   # X40 assumed dynamics, common across arms
            for r in range(R):
                for c in PRED:
                    if theta0[r, c] > 0: pres[r, c] = (drng.random() >= 0.1) if pres[r, c] else (drng.random() < 0.05)
                    theta[r, c] = theta0[r, c] * pres[r, c]
                theta[r, C["drifter"]] = theta0[r, C["drifter"]] * (5.0 if drng.random() < 0.1 else 1.0)
        today_pred = False; day_harms = []; day_trips = []
        for slot in (0, 1):
            night = slot == 1; storm = (day, slot) in storms; Mt = M_(night, storm)
            true_risk = theta @ Mt                                    # R x 8
            order = rng.permutation(NS); plan = {}
            for i in order:
                if not alive[i]: continue
                if rest[i]: rest[i] = False; plan[i] = None; continue        # X28: rest the slot after a harm
                if log is not None and lr.random() < logfrac:   # separate stream: logging never changes behaviour
                    X = features(M[i], mapc, day, night, storm, social=True); Xo = features(M[i], mapc, day, night, storm, social=False)
                    y = (theta[:, :, None] * Mt[None]).clip(0, 0.95).reshape(-1)
                    sel = lr.random(len(y)) < 0.15; log.append((X[sel], Xo[sel], y[sel]))
                if arm == "none":
                    r = int(rng.choice(R, p=_sm(yld))); plan[i] = (r, int(xr.integers(8)) if XP and xr.random() < XP else 0); continue
                if arm == "real":      # X33: the colony mod @ <commit>, [mod source] (storm, hurt-dusk, taste); no lasting place avoidance ([mod source])
                    if storm or (night and health[i] < 0.5): plan[i] = None; continue
                    if cfg.get("hurt_gate") and health[i] < 0.5: plan[i] = None; continue   # X35b: the mod-like, tends wounds at home
                    tv = STY[i]; RT = 0.3
                    if night and tv[3] < 0 and xr.random() < RT * -tv[3]: plan[i] = None; continue
                    ys = yld - 0.4 * np.array([sum(day - dd <= 10 for dd in MEMO[i][q]) for q in range(R)]) if cfg.get("memo3") else (yld - 0.4 * cscore(i, day) if CM else yld)   # X39 / X40: last-3-harms memory
                    r = int(rng.choice(R, p=_sm(ys)))
                    if cfg.get("dayjobs") and night and DAYJOB[r] and not (cfg.get("owl_exempt") and tv[3] > 0 and xr.random() < 0.3 * tv[3]):   # X36 (+X38 owl exemption)
                        ok = np.flatnonzero(~DAYJOB); r = int(ok[rng.choice(len(ok), p=_sm(ys[ok]))]); st["deferred"] += 1
                    a, g, gp = (int(tv[q] > 0 and xr.random() < RT * tv[q]) for q in range(3))
                    plan[i] = (r, BUNDLES.index((a, g, gp)), "real"); continue
                if arm == "coded":
                    if (night and health[i] < 0.5) or storm: plan[i] = None; continue
                    ok = [r for r in range(R) if mapc[r].sum() < 2] or list(range(R))
                    r = ok[int(rng.choice(len(ok), p=_sm(yld[ok])))]
                    a = int(BIOMES[r] == "cave"); g = int(BIOMES[r] in ("mountain", "savanna")); gp = int(today_pred)
                    if XP and xr.random() < XP: a, g, gp = (int(v) for v in xr.integers(0, 2, 3))
                    plan[i] = (r, BUNDLES.index((a, g, gp))); continue
                if cfg.get("storm_rule") and storm: plan[i] = None; continue                      # X30: no trips into a forecast storm
                if cfg.get("dusk_rule") and night and health[i] < 0.5: plan[i] = None; continue    # X30: the hurt stay home at dusk
                risk = est_risk(i, day, night, storm)                  # R x 8
                lam_i = lam[i] + (DEATH_COST if cfg.get("health_aware") and health[i] <= HURT + 1e-9 else 0.0)   # X26b post hoc: a harm now would kill
                if cfg.get("price") == "real":       # X28: harm priced at its real cost
                    rem = (DAYS - day) * 2 - slot; q = 0.0 if cfg.get("no_q") else (1.0 if health[i] <= HURT + 1e-9 else (0.3 if health[i] <= 2 * HURT + 1e-9 else 0.0))
                    price = (1.0 + q * rem * 1.0) * ((0.4 + 1.2 * CAU[i]) if "C" in IND else 1.0)
                    util = yld[:, None] * np.array([COST(*b) for b in BUNDLES])[None] * (1 - np.minimum(risk, 1)) - price * risk
                else:
                    util = yld[:, None] * np.array([COST(*b) for b in BUNDLES])[None] - lam_i * risk
                if SS: util = util + SS * yld.mean() * (np.array(BUNDLES, float) @ STY[i, :3] + night * STY[i, 3])[None]   # X30: taste
                util[risk >= 0.9] = -np.inf
                if cfg.get("dayjobs") and night: util[DAYJOB] = -np.inf     # X36
                flat = np.concatenate([util.reshape(-1), [HV * yld.mean() if cfg.get("planner") else 0.0]])   # X31: home work as the alternative
                k = int(rng.choice(len(flat), p=_sm(flat))); plan[i] = None if k == R * 8 else divmod(k, 8)
            # group realisation
            gcount = {}
            for i, p in plan.items():
                if p is not None and BUNDLES[p[1]][2]: gcount[p[0]] = gcount.get(p[0], 0) + 1
            present = {}
            for i, p in plan.items():
                if p is None: continue
                r, bi = p[0], p[1]; a, g, gp = BUNDLES[bi]
                if gp and gcount.get(r, 0) < 2 and len(p) < 3: gp = 0   # X33: the real code drags a mate along
                present.setdefault(r, []).append((i, a, g, gp))
            harms = {}
            for i in range(NS):
                if not alive[i]: continue
                st["sh"] += 12; health[i] = min(1.0, health[i] + HEAL)
                if plan.get(i) is None:
                    st["home"] += 1; st["prof"][i, 4] += 1; st["ntr"][i] += 1; st["yld"] += HV * yld.mean()   # X31: home work
                    st["home_eve"] += night
            for r, lst in present.items():
                for i, a, g, gp in lst:
                    m = M[i]; mv = mult(night, storm, a, g, gp); p = np.minimum(theta[r] * mv, 0.95)
                    if PROT != 1.0 or ENV != 1.0: p = p.copy(); p[PRED + [C["drifter"]]] *= PROT; p[[C["fall"], C["drown"]]] *= ENV
                    hit = rng.random(NC) < p; st["n_trips"] += 1; st["armed"] += a; st["gear"] += g; st["group"] += gp; st["night"] += night; st["dj_eve"] += int(night and DAYJOB[r])
                    st["prof"][i] += [a, g, gp, night, 0]; st["ntr"][i] += 1
                    if triplog is not None:      # evidence BEFORE this trip, for fitting (X27)
                        triplog.append((seed, r, BIO[r], KI(night, storm, BUNDLES.index((a, g, gp))), m.oh[r].copy(), m.sh[r].copy(), m.told[r].copy(),
                                        mapc[r].copy(), m.octx[r].copy(), m.sctx[r].copy(), hit.astype(np.int8)))
                    day_trips.append((i, r, KI(night, storm, BUNDLES.index((a, g, gp))), np.flatnonzero(hit), frozenset(x[0] for x in lst)))
                    m.ot[r] += 1; m.otn[r] += night; m.oexp[r] += mv; m.octx[r, KI(night, storm, BUNDLES.index((a, g, gp)))] += 1
                    st["seq"][i].append((r, bool(hit.any())))
                    if hit.any() and cfg.get("memo3"): MEMO[i][r] = (MEMO[i][r] + [day])[-3:]
                    if CM:
                        if hit.any(): EV[i] += [[day, r, CLS[CAUSES[c]], 1.0] for c in np.flatnonzero(hit)]
                        else:
                            for e in EV[i]:
                                if e[1] == r and e[2] == "res": e[3] *= 0.7
                    if hit.any():
                        harms[i] = (r, np.flatnonzero(hit)); health[i] -= HURT * hit.sum(); st["harm"] += hit.sum(); st["by_cause"] += hit
                        day_harms.append((i, r, np.flatnonzero(hit))); st["own_h"][i] += hit.sum(); rest[i] = True
                        for c in np.flatnonzero(hit):
                            m.oh[r, c] += 1; m.ohn[r, c] += night; m.ohp[r, c] += int(a or gp); mapc[r, c] += 1; m.src[r][c].add("self")
                            if c in PRED: today_pred = True
                    else:
                        st["yld"] += yld[r] * COST(a, g, gp)
                for k, a, g, gp in lst:                          # co-present observation
                    for i, a2, g2, gp2 in lst:
                        if i == k: continue
                        mk = M[k]; mk.st[r] += 1; mk.stn[r] += night; mk.sexp[r] += mult(night, storm, a2, g2, gp2)
                        mk.sctx[r, KI(night, storm, BUNDLES.index((a2, g2, gp2)))] += 1
                        if i in harms and rng.random() < 0.8:
                            for c in harms[i][1]: mk.sh[r, c] += 1; mk.shn[r, c] += night; mk.src[r][c].add(("w", i)); st["seen_h"][k] += 1
                            harms[i] = (harms[i][0], harms[i][1], True) if len(harms[i]) == 2 else harms[i]
            for i in range(NS):
                if alive[i] and health[i] <= 0:
                    alive[i] = False; st["deaths"] += 1
                    if i in harms: st["deaths_by"][harms[i][1][0]] += 1
            for hv in harms.values():
                st["w_harms"] += len(hv[1]); st["w_seen"] += len(hv[1]) * (len(hv) == 3)
            # gossip (evening): X27 fix, both slots' harms
            if slot == 1 and CM and cfg.get("cm_gossip"):   # X40: harms told with their cause, weight 0.5
                for j, r, cs in day_harms:
                    for k in range(NS):
                        if k != j and alive[k]: EV[k] += [[day, r, CLS[CAUSES[c]], 0.5] for c in cs]
            if slot == 1 and cfg.get("gossip_trips") and arm != "noobs":   # X32: every trip told, deduplicated against what the listener saw
                for j, r, ki, cs, pres in day_trips:
                    if not alive[j]: continue
                    rr = int(rng.integers(R)) if (j in unrel and rng.random() < 0.4) else r
                    for k in range(NS):
                        if k == j or not alive[k]: continue
                        mk = M[k]
                        if k in pres: a_ = mk.rel.setdefault(j, [0, 0]); a_[1] += 1; a_[0] += int(rr == r); continue
                        rel = mk.rel_est(j); mk.tctx[rr, ki] += rel; st["told_h"][k] += len(cs)
                        for c in cs: mk.told[rr, c] += rel; mk.src[rr][c].add(("t", j))
            elif slot == 1:
                for j, r, cs in day_harms:
                    if not alive[j]: continue
                    if cfg.get("visible"):           # visible injuries: seen at home that evening (harm, cause, region; no exposure)
                        for k in range(NS):
                            if k != j and alive[k] and rng.random() < 0.5:
                                for c in cs: M[k].sh[r, c] += 1; M[k].src[r][c].add(("w", j)); st["seen_h"][k] += 1
                                st["w_vis"] += len(cs)
                    st["w_told"] += len(cs)
                    for c in cs:
                        rr, cc = (int(rng.integers(R)), int(rng.integers(NC))) if (j in unrel and rng.random() < 0.4) else (r, c)
                        for k in range(NS):
                            if k == j or not alive[k] or arm == "noobs": continue
                            mk = M[k]; rel = mk.rel_est(j); mk.told[rr, cc] += rel; mk.src[rr][cc].add(("t", j)); st["told_h"][k] += 1
                            if any(i == j for i, *_ in present.get(rr, [])) and any(i == k for i, *_ in present.get(rr, [])):
                                a_ = mk.rel.setdefault(j, [0, 0]); a_[1] += 1; a_[0] += int(rr == r and cc == c)
        # daily avoid snapshot (false aversion, individuality)
        safe = theta.sum(1) - theta[:, C["storm"]] < 0.03
        if DYN and day < DAYS // 2: safe = np.zeros(R, bool)   # X40: long-run window only
        for i in range(NS):
            if not alive[i]: continue
            if arm == "none": av = set()
            elif arm == "coded": av = {r for r in range(R) if mapc[r].sum() >= 2}
            elif arm == "real":
                pen = 0.4 * (cscore(i, day) if CM else np.array([sum(day - dd <= 10 for dd in MEMO[i][q]) for q in range(R)], float) if cfg.get("memo3") else np.zeros(R))
                av = {r for r in range(R) if pen[r] >= 0.4}
            else:
                dr = est_risk(i, day, False, False)[:, 0]; av = {r for r in range(R) if dr[r] * lam[i] >= 0.5}
            st["avoid"][i] = av
            if safe.any(): st["fa"].append(sum(r in av for r in np.flatnonzero(safe)) / safe.sum())
    st["theta"] = theta; st["sty"] = STY
    return st


def _sm(u):
    u = np.asarray(u, float) / TEMP; u = u - u[np.isfinite(u)].max(); p = np.where(np.isfinite(u), np.exp(u), 0.0); return p / p.sum()
