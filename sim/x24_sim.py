"""X24 proxy village for the learned food/danger module (PREREG_X24.md). Simulation; assumed rates.
Library: World simulation with arms none | coded | learned | noobs, feature extraction, snapshot logging.
"""
import math
import numpy as np
from scipy.special import betainc
import collections

STAPLES = ["bread", "porridge"]
NOVEL = ["berries_red", "berries_blue", "mushroom_cap", "mushroom_puff", "rawmeat", "fish"]
TYPES = STAPLES + NOVEL
TOX_W = np.array([1, 1, 3, 3, 2, 1], float)          # draw weights for which novel types are toxic
NS, DAYS, R = 8, 10, 10
MEALS = (7, 12, 19); TRIP, GOSSIP = 10, 20
MED, SIG = 8.0, 0.7
P_TOX, P_SAFE, P_SPOIL_DAY, P_SPOIL_SICK, P_UNREL_H = 0.7, 0.02, 0.04, 0.5, 0.03 / 24
P_DANGER, P_SAFE_R, Y_DANGER, Y_SAFE = 0.2, 0.01, 1.5, 1.0
V_NOVEL, V_STAPLE, LAM, TEMP = 1.2, 1.0, 2.0, 0.3
FOOD_F = ["own_eats", "own_blame", "own_clean", "seen_eats", "seen_blame", "seen_clean", "told_blame", "told_n",
          "prior", "days", "is_staple", "total_sick"]
REG_F = ["own_visits", "own_inc", "seen_visits", "seen_inc", "told_inc", "map_inc", "prior", "days"]
FOOD_SOCIAL = [3, 4, 5, 6, 7]       # inputs zeroed for the no-observation arm
REG_SOCIAL = [2, 3, 4, 5]
TH = {"told": 1.5, "seen": 1.0}; HUNGER_OVERRIDE = False   # coded_social thresholds (X24b, post hoc)


def dpdf(d):
    if d <= 0: return 0.0
    return math.exp(-(math.log(d) - math.log(MED)) ** 2 / (2 * SIG ** 2)) / (d * SIG * math.sqrt(2 * math.pi))


def _tox_prior(n=200000, seed=123):
    rng = np.random.default_rng(seed); c = np.zeros(len(NOVEL))
    for _ in range(n // 100):
        for _ in range(100):
            c[rng.choice(len(NOVEL), 2, replace=False, p=TOX_W / TOX_W.sum())] += 1
    return c / (n)


PRIOR = dict(zip(NOVEL, _tox_prior(20000))); PRIOR.update({s: 0.0 for s in STAPLES})


class Mem:
    def __init__(s):
        s.own_eats = []; s.own_sick = []; s.seen_eats = []; s.seen_sick = []
        s.own_blame = dict.fromkeys(TYPES, 0.0); s.seen_blame = dict.fromkeys(TYPES, 0.0)
        s.told_blame = dict.fromkeys(TYPES, 0.0); s.told_n = dict.fromkeys(TYPES, 0.0)
        s.rel = {}                                   # teller -> [agree, checked]
        s.own_v = np.zeros(R); s.own_i = np.zeros(R); s.seen_v = np.zeros(R); s.seen_i = np.zeros(R); s.told_i = np.zeros(R); s.told_c = np.zeros(R)
        s.taboo = set(); s.pending_claims = []; s.src = [set() for _ in range(R)]       # (kind, value) to tell tonight

    def rel_est(s, j):
        a, c = s.rel.get(j, (0, 0)); return 0.75 if c == 0 else (a + 1) / (c + 2)


def shares(eats, t):
    """Timing-only blame shares over eats in [t-36, t) (list of (te, f)); returns dict f -> share."""
    w = {}
    for te, f in eats:
        if t - 36 <= te < t:
            w[f] = w.get(f, 0.0) + dpdf(t - te)
    tot = sum(w.values())
    return {f: v / tot for f, v in w.items()} if tot > 0 else {}


def food_feats(m, f, now, social=True):
    own = [te for te, ff in m.own_eats if ff == f]
    own_clean = sum(1 for te in own if te < now - 24 and not any(te < ts <= te + 24 for ts in m.own_sick))
    if social:
        seen = [(te, j) for te, j, ff in m.seen_eats if ff == f]
        seen_clean = sum(1 for te, j in seen if te < now - 24 and not any(jj == j and te < ts <= te + 24 for ts, jj in m.seen_sick))
        v = [len(own), m.own_blame[f], own_clean, len(seen), m.seen_blame[f], seen_clean, m.told_blame[f], m.told_n[f],
             PRIOR[f], now / 24, float(f in STAPLES), len(m.own_sick) + len(m.seen_sick)]
        neff = len(own) + len(seen) + m.told_n[f] * 0.75
    else:
        v = [len(own), m.own_blame[f], own_clean, 0, 0, 0, 0, 0, PRIOR[f], now / 24, float(f in STAPLES), len(m.own_sick)]
        neff = len(own)
    return v, neff


def reg_feats(m, r, now, mapc, social=True):
    if social:
        v = [m.own_v[r], m.own_i[r], m.seen_v[r], m.seen_i[r], m.told_i[r], mapc[r], 0.2, now / 24]
        neff = m.own_v[r] + m.seen_v[r] + m.told_c[r] + mapc[r]
    else:
        v = [m.own_v[r], m.own_i[r], 0, 0, 0, 0, 0.2, now / 24]; neff = m.own_v[r]
    return v, neff


def tr(x):
    """Input transform shared by training and the C# forward pass: log1p on counts (all non-negative)."""
    return np.log1p(np.maximum(np.asarray(x, float), 0.0))


def softmax_pick(rng, utils):
    u = np.array(utils) / TEMP; u -= u.max(); p = np.exp(u); p /= p.sum()
    return rng.choice(len(utils), p=p)


def run_world(seed, arm, models=None, harsh=False, log=None, cfg=None):
    """arm in none|coded|learned|noobs. models: dict(food=f(X)->p, reg=f(X)->p) for learned/noobs.
    log: list to append training snapshots (feature vector, label, kind)."""
    rng = np.random.default_rng(seed); wr = np.random.default_rng(seed + 7_000_000)    # world draws independent of behaviour
    toxic = set(np.array(NOVEL)[wr.choice(len(NOVEL), 2, replace=False, p=TOX_W / TOX_W.sum())])
    danger = set(wr.choice(R, 2, replace=False).tolist())
    unrel = set(wr.choice(NS, 4 if harsh else 2, replace=False).tolist())
    spoiled = {(d, s) for d in range(DAYS) for s in STAPLES if wr.random() < P_SPOIL_DAY}
    social = arm != "noobs"
    cfg = cfg or {}; IND = set(cfg.get("indiv", ())); TAU = cfg.get("decay"); REEV = cfg.get("reevid", False); BP = cfg.get("bayes", {})
    pr = np.random.default_rng(seed + 9_000_000); CAU, TRU, SLF = pr.random(NS), pr.random(NS), pr.random(NS)   # temperament (X25)
    mapd = np.zeros(R)                        # decayed map copy used as model input when TAU is set
    M = [Mem() for _ in range(NS)]; alive = [True] * NS; health = [1.0] * NS; full = [0.8] * NS
    mapc = np.zeros(R); pending = []        # (t_sick, i, cause)
    st = dict(harm=0, food_sick=0, incidents=0, tox_eats=0, sh=0.0, hungry_h=0, work=0.0, deaths=0,
              fa_food=[], fa_reg=[], first_tox={}, learn_t={}, snaps_p=[], snaps_y=[], snaps_k=[])
    today_region = {}

    def judge(i, kind, key, now, record=True):
        """Return (utility penalty, or None if vetoed; avoid flag). Logs training snapshots when record and log."""
        m = M[i]; need = arm in ("learned", "noobs", "bayes") or (log is not None and record)
        mapin = mapd if TAU else mapc
        if kind == "food":
            coded_bad = key in m.taboo; truth = float(key in toxic)
            if need: x, neff = food_feats(m, key, now, social); xo, _ = food_feats(m, key, now, False)
        else:
            coded_bad = mapc[key] >= 2; truth = float(key in danger)
            if need: x, neff = reg_feats(m, key, now, mapin, social); xo, _ = reg_feats(m, key, now, mapin, False)
        if log is not None and record: log.append((kind, x, xo, truth))
        if arm == "none": return 0.0, False
        if arm == "coded": return (None, True) if coded_bad else (0.0, False)
        if arm == "coded_social":   # post hoc (X24b): the coded rule given the same social inputs, hand thresholds
            if kind == "food": bad = coded_bad or m.told_blame[key] >= TH["told"] or m.seen_blame[key] >= TH["seen"]
            else: bad = coded_bad or m.told_i[key] >= TH["told"] or m.seen_i[key] >= TH["seen"]
            return (None, True) if bad else (0.0, False)
        if IND or arm == "bayes":
            x = list(x); kt = 0.25 + 1.25 * TRU[i] if "T" in IND else 1.0; ks = 1.2 - 0.8 * SLF[i] if "S" in IND else 1.0
            kp = 0.5 + CAU[i] if "P" in IND else 1.0
            for c_, k_ in ((([6, 7], kt), ([3, 4, 5], ks), ([8], kp)) if kind == "food" else (([4], kt), ([2, 3], ks), ([6], kp))):
                for c in c_: x[c] *= k_
        if arm == "bayes":
            s0, ws, wt = BP.get("s0", 2), BP.get("ws", 1), BP.get("wt", 1)
            if kind == "food":
                m0 = x[8] * 0.7 + (1 - x[8]) * 0.02
                a = s0 * m0 + x[1] + ws * x[4] + wt * x[6]; b = s0 * (1 - m0) + x[2] + ws * x[5]; th = BP.get("thf", 0.35)
            else:
                m0 = 0.048 * (x[6] / 0.2); inc = x[1] + ws * x[3]
                a = s0 * m0 + max(inc + wt * x[4], x[5]); b = s0 * (1 - m0) + max(0.0, x[0] + ws * x[2] - inc); th = BP.get("thr", 0.1)
            p = float(1 - betainc(a, b, th))
        else:
            p = float(models[kind](tr([x]))[0])
        conf = neff / (neff + 3); lam = 1 + 2 * CAU[i] if "C" in IND else LAM
        if REEV and kind == "reg" and len(m.src[key]) < 2 and mapin[key] < 2:
            p = min(p, 0.49, 0.95 / lam) if cfg.get("reevid_personal") else min(p, 0.49)   # X25 post hoc: below the personal avoid line
        if record: st["snaps_p"].append(p); st["snaps_y"].append(truth); st["snaps_k"].append(kind)
        if conf < 0.2:
            if arm == "noobs" and kind == "reg": return 0.0, False      # no-observation fallback: no village map
            return (None, True) if coded_bad else (0.0, False)
        if p >= 0.9 and conf >= 0.5: return None, True
        return -lam * p, p >= 1 / lam

    def sick(i, t, cause):
        if not alive[i]: return
        if cause != "unrelated": st["food_sick"] += 1; st["harm"] += 1
        if cause in toxic and cause not in st["first_tox"]: st["first_tox"][cause] = t
        health[i] -= 0.25
        m = M[i]; m.own_sick.append(t); sh = shares(m.own_eats, t)
        for f, v in sh.items(): m.own_blame[f] += v
        # coded taste aversion: most recent novel food within 24 h
        rec = [(te, f) for te, f in m.own_eats if t - 24 <= te < t and f in NOVEL]
        if rec: m.taboo.add(max(rec)[1])
        claim = max(sh, key=sh.get) if sh else None
        if claim is not None: m.pending_claims.append(("food", claim, t))
        for k in range(NS):
            if k != i and alive[k] and rng.random() < 0.6:
                mk = M[k]; mk.seen_sick.append((t, i))
                ssh = shares([(te, f) for te, j, f in mk.seen_eats if j == i], t)
                for f, v in ssh.items(): mk.seen_blame[f] += v

    for h in range(DAYS * 24):
        d, hod = divmod(h, 24)
        for i in range(NS):
            if not alive[i]: continue
            st["sh"] += 1
            full[i] = max(0.0, full[i] - 0.035); health[i] = min(1.0, health[i] + 0.1 / 24)
            if full[i] == 0: health[i] -= 0.02
            if full[i] < 0.3: st["hungry_h"] += 1
            if rng.random() < P_UNREL_H: pending.append((h + 0.5, i, "unrelated"))
        for ev in [e for e in pending if e[0] < h + 1]:
            pending.remove(ev); sick(ev[1], ev[0], ev[2])
        if hod in MEALS:
            for i in range(NS):
                if not alive[i]: continue
                offer = [s for s in STAPLES if rng.random() < 0.5] + list(rng.choice(NOVEL, rng.integers(2, 4), replace=False))
                opts, us = [], []
                for f in offer:
                    pen, _ = judge(i, "food", f, h)
                    if pen is None: continue
                    opts.append(f); us.append((V_STAPLE if f in STAPLES else V_NOVEL) + pen)
                if not opts and arm == "coded_social" and HUNGER_OVERRIDE and full[i] < 0.3:   # X24b: starving overrides taboos
                    opts = list(offer); us = [V_STAPLE if f in STAPLES else V_NOVEL for f in offer]
                if not opts or max(us) <= 0: continue
                f = opts[softmax_pick(rng, us)]
                M[i].own_eats.append((h, f)); full[i] = min(1.0, full[i] + 0.3)
                if f in toxic: st["tox_eats"] += 1
                p = P_TOX if f in toxic else (P_SPOIL_SICK if (d, f) in spoiled else P_SAFE)
                if rng.random() < p: pending.append((h + float(np.exp(rng.normal(math.log(MED), SIG))), i, f))
                for k in range(NS):
                    if k != i and alive[k] and rng.random() < 0.5: M[k].seen_eats.append((h, i, f))
        if hod == TRIP:
            today_region = {}
            for i in range(NS):
                if not alive[i]: continue
                opts, us = [], []
                for r in range(R):
                    pen, _ = judge(i, "reg", r, h)
                    if pen is None: continue
                    opts.append(r); us.append((Y_DANGER if r in danger else Y_SAFE) + pen)
                if not opts or max(us) <= 0: continue
                today_region[i] = opts[softmax_pick(rng, us)]
            inc = {}
            for i, r in today_region.items():
                M[i].own_v[r] += 1
                if rng.random() < (P_DANGER if r in danger else P_SAFE_R):
                    inc[i] = r; st["incidents"] += 1; st["harm"] += 1; health[i] -= 0.35; M[i].own_i[r] += 1; mapc[r] += 1; mapd[r] += 1
                    M[i].src[r].add("self")
                    M[i].pending_claims.append(("reg", r, h))
                else:
                    st["work"] += Y_DANGER if r in danger else Y_SAFE
            for i, r in today_region.items():
                for k, rk in today_region.items():
                    if k != i and rk == r:
                        M[k].seen_v[r] += 1
                        if i in inc and rng.random() < 0.8: M[k].seen_i[r] += 1; M[k].src[r].add(("w", i))
        if hod == GOSSIP:
            for j in range(NS):
                if not alive[j]: continue
                for kind, val, t in M[j].pending_claims:
                    if j in unrel and rng.random() < 0.4:
                        val = TYPES[rng.integers(len(TYPES))] if kind == "food" else int(rng.integers(R))
                    for k in range(NS):
                        if k == j or not alive[k] or arm == "noobs": continue
                        mk = M[k]; rel = mk.rel_est(j); a = mk.rel.setdefault(j, [0, 0])
                        if kind == "food":
                            mk.told_blame[val] += rel; mk.told_n[val] += 1
                            if any(ts == t and jj == j for ts, jj in mk.seen_sick):
                                ssh = shares([(te, f) for te, jj, f in mk.seen_eats if jj == j], t)
                                if ssh: a[1] += 1; a[0] += int(max(ssh, key=ssh.get) == val)
                        else:
                            mk.told_i[val] += rel; mk.told_c[val] += 1; mk.src[val].add(("t", j))
                            if today_region.get(k) is not None and today_region.get(k) == today_region.get(j):
                                a[1] += 1; a[0] += int(today_region[j] == val)
                M[j].pending_claims = []
            if TAU:
                fdec = math.exp(-24 / TAU); mapd *= fdec
                for mk in M: mk.own_i *= fdec; mk.seen_i *= fdec; mk.told_i *= fdec; mk.told_c *= fdec
            # daily avoidance snapshot (false aversion, learning speed)
            av = {}
            for i in range(NS):
                if not alive[i]: continue
                sf = [f for f in TYPES if judge(i, "food", f, h, False)[1]]
                sr = [r for r in range(R) if judge(i, "reg", r, h, False)[1]]
                av[i] = set(sf) | {("r", r) for r in sr}
                st["fa_food"].append(sum(f not in toxic for f in sf) / (len(TYPES) - 2))
                st["fa_reg"].append(sum(r not in danger for r in sr) / (R - 2))
            for f in toxic:
                if f in st["first_tox"] and f not in st["learn_t"] and av and sum(f in s for s in av.values()) >= len(av) / 2:
                    st["learn_t"][f] = h - st["first_tox"][f]
            st["final_avoid"] = av
        for i in range(NS):
            if alive[i] and health[i] <= 0: alive[i] = False; st["deaths"] += 1
    st["toxic"] = sorted(toxic); src = collections.Counter()
    for i, av in st.get("final_avoid", {}).items():
        for e in av:
            if isinstance(e, tuple) and e[1] not in danger:
                r = e[1]; m = M[i]
                src["real incident there" if mapc[r] >= 1 else ("told only" if m.told_c[r] > 0 else "no incident evidence")] += 1
                if mapc[r] == 0 and m.told_c[r] > 0: src["told only, from an unreliable teller"] += int(any(t[0] == "t" and t[1] in unrel for t in m.src[r]))
    st["fa_reg_src"] = dict(src)
    return st
