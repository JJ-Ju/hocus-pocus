"""Round L rules: R12 (the coat fails along the bars' arrises before rust builds, at 50 px/m), A7 (every exterior
surface weathers: the props), F6 (Derelict's top ends carry dirt over the zone where driven rain is highest),
Y3 (Decayed: decay over most of the painted wall, spalls a minority). Each rule's text is in weather_rules.json."""
import numpy as np

import weather_measure as wm

PAINTED = (1, 2)
# R12 bands by rust amount (the user, round K; research roundL A): the uprights' failed length, the lead of the exposed
# steel over the rust, the paint left on the uprights
R12C = {"a": (0.25, 0.5, 0.61, 0.75, 1.0, 1.25), "failed_min": (0.0, 0.25, 0.75, 0.85, 0.92, 0.97),
        "failed_max_typical": 0.10, "typical_a": 0.25, "lead": 1.3, "lead_hi": 1.1, "lead_to": 1.0,
        "areas_by_rust": (0.614, 1.25),          # round N: Derelict's and Decayed's rust amounts (the vacant steps between)
        "areas": {"derelict": {"paint": (0.35, 0.60), "exposed": (0.15, 0.35), "rust": (0.20, 0.40)},
                  "decayed": {"paint": (0.0, 0.25), "exposed": (0.25, 0.50), "rust": (0.35, 0.65)}},
        "min_px": 500, "from": 0.2}   # L3: research roundL A B1.4 (failed length), B4.2 and B4.4 (areas)
A7C = {"E": 8.0, "min_px": 1000, "ratio": {10: (0.35, 2.5), 13: (0.35, 2.5), 15: (0.35, 2.5), 14: (0.25, 2.5),
                                           9: (0.35, 2.5), 12: (0.35, 2.5), 8: (0.15, 1.5)},
       "reach_m": 1.0, "names": {10: "FRP", 13: "plastic", 15: "roof-edge band", 14: "signs", 9: "boards", 12: "fabric",
                                 8: "aluminium sashes"},
       "stand_E": 18.0, "stand_rust": 0.25, "stand_min_px": 300}   # L3: the steel above the roof (B2.9-B2.10)
F6C = {"E": (14.0, 18.0), "zone_m": (8.0, 10.0), "min_x": (0.90, 1.00), "min_px": 2000}   # L3: B3.2's zone
Y3C = {"vacant": 20.0, "decay": 0.60, "spall_max": 0.10, "dirt_D": wm.TIER_EDGES[2], "peel": 0.30, "growth_D": wm.TIER_EDGES[1],
       "spall_a": 0.5}


def res(rid, ok, value, detail=""):
    return {"id": rid, "pass": (None if ok is None else bool(ok)), "value": value, "detail": detail}


def _preset(cfg):
    return str(cfg.get("preset") or "")


def _rust(cfg):
    ov = cfg.get("override") or {}
    return float(ov.get("rust", (cfg.get("amounts") or {}).get("rust", 0)) or 0)


def rule_R12(cfg, planes, R):
    """R12 (50 px/m): on the uprights (bars and posts, their joints and feet, not panels): the share of their length with
    the coat failed at the arrises (edge_l > 0.02) by rust amount: <= 10 % up to 0.25 (Typical keeps its bars whole),
    >= 25 / 75 / 85 / 92 / 97 % at 0.5 / 0.61 / 0.75 / 1.0 / 1.25; the steel shows before the rust builds: the failed
    length >= 1.3x the edge-rusted length up to rust 1.0 (1.1x above); the uprights' area at Derelict 35-60 % paint,
    15-35 % exposed steel, 20-40 % rust; at Decayed <= 25 % paint, 25-50 % exposed, 35-65 % rust."""
    import gate_r as gr
    import rust_flow as rf
    a = _rust(cfg)
    if a < R12C["from"] - 1e-6:
        return res("R12", True, {"rust": a}, "applies from rust 0.2")
    n = fail = rus = 0
    ar = ae = ap = 0.0
    for p in planes.values():
        if "steel" not in p or "edge_l" not in p or not (np.asarray(p["steel"]) > 0).any():
            continue
        st, M, _ = gr._geo(p)
        dom = rf.edge_domain(M) & st
        el = np.nan_to_num(np.asarray(p["edge_l"], np.float64))
        er = np.nan_to_num(np.asarray(p["edge_r"], np.float64)) if "edge_r" in p else np.zeros(st.shape)
        rc = np.clip(np.nan_to_num(np.asarray(p["rcov"], np.float64)), 0, 1) if "rcov" in p else np.clip(er, 0, 1)
        bc = np.clip(np.nan_to_num(np.asarray(p["bcov"], np.float64)), 0, 1) if "bcov" in p else np.clip(el - er, 0, 1)
        n += int(dom.sum())
        fail += int((dom & (el > 0.02)).sum())
        rus += int((dom & (er > 0.02)).sum())
        ar += float(rc[dom].sum())
        ae += float(bc[dom].sum())
        ap += float(np.clip(1.0 - rc[dom] - bc[dom], 0, 1).sum())
    if n < R12C["min_px"]:
        return res("R12", None, {"rust": a}, "no uprights with edge maps")
    F, Rr = fail / n, rus / n
    areas = {"paint": round(ap / n, 3), "exposed": round(ae / n, 3), "rust": round(ar / n, 3)}
    keys = R12C["a"]
    need = float(np.interp(a, keys, R12C["failed_min"]))
    ok = F >= need - 1e-9
    if a <= R12C["typical_a"] + 1e-6:
        ok = ok and F <= R12C["failed_max_typical"]
    lead_need = R12C["lead"] if a <= R12C["lead_to"] + 1e-6 else R12C["lead_hi"]
    lead = F / Rr if Rr > 0 else None
    if Rr > 0.005:
        ok = ok and lead >= lead_need
    swept = "rust" in (cfg.get("override") or {})
    bands = None
    if not swept:                                    # round N: a years-vacant entry between Derelict's and Decayed's
        import gate_j as gj_                         # bands, by its rust amount
        ar_ = R12C["areas_by_rust"]
        bands = gj_.vac_row(R12C["areas"], cfg, w=(a - ar_[0]) / (ar_[1] - ar_[0]))
    if bands is not None:
        for k_, (lo, hi) in bands.items():
            ok = ok and lo - 1e-9 <= areas[k_] <= hi + 1e-9
    return res("R12", ok, {"rust": round(a, 3), "failed": round(F, 3), "need_failed": round(need, 3), "edge_rusted": round(Rr, 3),
                           "lead": None if lead is None else round(lead, 2), "need_lead": lead_need, "areas": areas,
                           "area_bands": bands})


def rule_A7(cfg, planes, R):
    """A7 (from E 8): every exterior surface weathers: each prop class (FRP tank, plastic downpipes and panels, the
    roof-edge band, signs, boards, fabric, aluminium sashes; 1,000 px or more on a plane) changes colour by 0.35-2.5x the
    painted wall around it (the mean dE from clean, within 1 m, or the plane's for an isolated prop; sashes 0.15-1.5x,
    signs 0.25-2.5x); from E 18 the tank's stand (steel above the roof, 300 px or more) rusted over >= 25 % of it."""
    E = float(cfg.get("E", 0))
    rows = []
    bad = []
    for p in planes.values():
        if "props" not in p or "labw" not in p or "labc" not in p:
            continue
        props = np.asarray(p["props"])
        if not (props > 0).any():
            continue
        ppm = float(p.get("ppm", 50))
        dL = np.sqrt(((np.asarray(p["labc"], np.float64) - np.asarray(p["labw"], np.float64)) ** 2).sum(-1))   # dE
        wall = np.isin(p["cls"], PAINTED) & np.isfinite(p["D"]) if "D" in p else np.isin(p["cls"], PAINTED)
        num = wm.gauss(np.where(wall, dL, 0.0).astype(np.float32), A7C["reach_m"] * ppm)
        den = wm.gauss(wall.astype(np.float32), A7C["reach_m"] * ppm)
        wmean = float(dL[wall].mean()) if wall.any() else 0.0
        for c in sorted(set(np.unique(props)) - {0}):
            m = props == c
            if m.sum() < A7C["min_px"]:
                continue
            ref = np.where(den[m] > 0.02, num[m] / np.maximum(den[m], 1e-6), wmean)
            r_ = float(dL[m].mean()) / max(float(ref.mean()), 0.3)
            band = A7C["ratio"].get(int(c), (0.35, 2.5))
            ok = band[0] <= r_ <= band[1]
            rows.append({"plane": p.get("name"), "class": A7C["names"].get(int(c), int(c)), "px": int(m.sum()),
                         "dE": round(float(dL[m].mean()), 2), "wall_dE": round(float(ref.mean()), 2), "ratio": round(r_, 2),
                         "band": band})
            if not ok:
                bad.append(len(rows) - 1)
    stand = []
    for p in planes.values():                            # L3: the tank's stand (steel above the roof) rusts
        if "steel" not in p or "rcov" not in p or p.get("top_row") is None:
            continue
        st_ = (np.asarray(p["steel"]) > 0) & (np.arange(p["steel"].shape[0])[:, None] < int(p["top_row"]))
        if st_.sum() < A7C["stand_min_px"]:
            continue
        rc_ = float(np.clip(np.nan_to_num(np.asarray(p["rcov"], np.float64)), 0, 1)[st_].mean())
        stand.append({"plane": p.get("name"), "px": int(st_.sum()), "rust_area": round(rc_, 3)})
        if E >= A7C["stand_E"] and rc_ < A7C["stand_rust"]:
            bad.append("stand:%s" % p.get("name"))
    if not rows:
        return res("A7", None, None, "no props")
    if E < A7C["E"]:
        return res("A7", True, {"props": rows, "stand": stand}, "applies from E %g" % A7C["E"])
    return res("A7", not bad, {"props": rows, "stand": stand, "bad": bad})


def rule_F6(cfg, planes, R):
    """F6 (from E 14): on each exposed front, the two top-end zones (within 6 m of a wall end and 6 m of the top; painted
    wall, arris rows out) each carry mean D >= 0.9x the wall mean (>= 1.0x from E 18): driven rain is highest at the top
    corners and stays high along the top and the ends."""
    import gate_j as gj
    E = float(cfg.get("E", 0))
    if E < F6C["E"][0]:
        return res("F6", True, {"E": E}, "applies from E %g" % F6C["E"][0])
    need = F6C["min_x"][1] if E >= F6C["E"][1] else F6C["min_x"][0]
    vals, ok = {}, True
    for p in planes.values():
        if "D" not in p or not p.get("exposed", True) or p.get("kind") == "gable":
            continue
        wall = gj._wall(p) & np.isfinite(p["D"])
        ppm = float(p.get("ppm", 50))
        H, W = wall.shape
        edge = (p["edge"] > 0) if "edge" in p else np.zeros((H, W), bool)
        first, (x0, x1) = gj._tops_and_ends(p, wall)
        if x0 is None:
            continue
        rows = np.arange(H)[:, None]
        dtop = np.where(first[None, :] >= 0, (rows - first[None, :]) / ppm, -1.0)
        xx = np.arange(W)[None, :]
        D = np.nan_to_num(p["D"].astype(np.float64))
        base = wall & ~edge
        wmn = float(D[base].mean())
        r_ = []
        for side, dx in (("left", (xx - x0) / ppm), ("right", (x1 - xx) / ppm)):
            z = base & (dtop >= 0) & (dtop <= F6C["zone_m"][1]) & (dx >= 0) & (dx <= F6C["zone_m"][0])
            if z.sum() < F6C["min_px"]:
                continue
            x_ = float(D[z].mean()) / max(wmn, 1e-6)
            r_.append(round(x_, 3))
            ok = ok and x_ >= need
        vals[p.get("name")] = r_
    if not vals:
        return res("F6", None, None, "no exposed fronts")
    return res("F6", ok, {"E": round(E, 2), "top_end_over_wall": vals, "need": need})


def rule_Y3(cfg, planes, R):
    """Y3 (vacant 20 years or more, Decayed): decay shows on >= 60 % of the painted wall (dirt at T3+ (D >= 0.10), the
    coat flaked (alpha >= 0.3) or growth at T2+), and spalls (breaks, alpha >= 0.5) stay on <= 10 % of it: the
    majority is surface, concrete loss a minority (decayed-preset-evaluation.md §1.5)."""
    V = float(cfg.get("vacant", 0) or 0)
    if V < Y3C["vacant"]:
        return res("Y3", True, {"vacant": V}, "applies from %g years vacant" % Y3C["vacant"])
    n = dec = sp = 0
    for p in planes.values():
        if "D" not in p:
            continue
        wall = np.isin(p["cls"], PAINTED) & np.isfinite(p["D"])
        D = np.nan_to_num(p["D"].astype(np.float64))
        d_ = wall & (D >= Y3C["dirt_D"])
        if "peel_a" in p:
            d_ |= wall & (np.nan_to_num(p["peel_a"].astype(np.float64)) >= Y3C["peel"])
        if "L_bio" in p:
            d_ |= wall & (np.nan_to_num(p["L_bio"].astype(np.float64)) >= Y3C["growth_D"])
        s_ = wall & (np.nan_to_num(np.asarray(p.get("dmg_a", np.zeros(wall.shape)), np.float64)) >= Y3C["spall_a"])
        n += int(wall.sum())
        dec += int(d_.sum())
        sp += int(s_.sum())
    if n == 0:
        return res("Y3", None, None, "no painted wall")
    ds, ss = dec / n, sp / n
    return res("Y3", ds >= Y3C["decay"] and ss <= Y3C["spall_max"], {"vacant": V, "decay": round(ds, 3), "spalled": round(ss, 4),
                                                                     "need_decay": Y3C["decay"], "spall_max": Y3C["spall_max"]})


RULES = [rule_R12, rule_A7, rule_F6, rule_Y3]


Y1C = {"peel": (1.2, 0.02), "rust": (1.2, 0.05), "failed": (1.05, 0.03), "tone_drop": 0.005, "growth_drop": 0.01,
       # round N: shares near 1 are compared as -ln(1 - share) (what is left halves); tone and growth must rise while
       # they are below their ceilings (round L's builds held both still from 7 years vacant and passed)
       "failed_hz": 1.05, "tone_rise": 0.01, "tone_ceiling": 0.45, "growth_hz": 1.05, "growth_ceiling": 0.80}


def _stats(cfg, planes):
    """The vacancy series' measures on one build: the painted wall's flaked share and tone (mean D), the growth cover
    (T2+), the railing's rusted share (R1, by area) and the uprights' failed length (R12)."""
    import gate_h as gh
    n = fl = 0.0
    tone, grow = [], []
    for p in planes.values():
        if "D" not in p:
            continue
        wall = np.isin(p["cls"], PAINTED) & np.isfinite(p["D"])
        n += float(wall.sum())
        if "peel_a" in p:
            fl += float((np.nan_to_num(p["peel_a"].astype(np.float64)) * wall).sum())
        tone.append(np.nan_to_num(p["D"].astype(np.float64))[wall])
        if "L_bio" in p:
            grow.append(np.nan_to_num(p["L_bio"].astype(np.float64))[wall] >= wm.TIER_EDGES[1])
    st = gh.steel_rust(planes)
    r12 = rule_R12(cfg, planes, None)["value"] or {}
    return {"flaked": fl / max(n, 1.0), "tone": float(np.concatenate(tone).mean()) if tone else 0.0,
            "growth": float(np.concatenate(grow).mean()) if grow else 0.0, "rust": st[0] if st else 0.0,
            "failed": float(r12.get("failed", 0.0) or 0.0), "vacant": float(cfg.get("vacant", 0) or 0)}


Y2C = {"dark_q": 85.0, "drop": 0.05, "share": 0.05, "flake_a": 0.02, "layers": ("L_streaks", "L_stains"),
       "keep": 0.95, "min_mean": 0.002}


def series_fade(runs):
    """Y2: nothing gets cleaner with the vacant years. Between steps, per plane, on wall that is painted and unflaked in
    both: of the darkest 15 % at the earlier step, the share whose darkening D is lower by more than 0.05 at the later
    step is at most 5 %; and the streak and stain layers' mean opacity there does not fall (>= 0.95 x). Paint that
    flakes between the steps is left out: its dirt goes with it."""
    out, bad = [], []
    for i in range(len(runs) - 1):
        (ca, pa_), (cb, pb_) = runs[i], runs[i + 1]
        step = {"from": float(ca.get("vacant", 0) or 0), "to": float(cb.get("vacant", 0) or 0), "planes": {}}
        ok = True
        for n in pa_:
            a, b = pa_[n], pb_.get(n)
            if b is None or "D" not in a or "D" not in b or not a.get("exposed", True):
                continue
            keep = np.isin(a["cls"], PAINTED) & np.isfinite(a["D"]) & np.isfinite(b["D"])
            for p in (a, b):
                if "peel_a" in p:
                    keep &= np.nan_to_num(p["peel_a"].astype(np.float32)) <= Y2C["flake_a"]
            if keep.sum() < 1000:
                continue
            Da, Db = a["D"].astype(np.float32), b["D"].astype(np.float32)
            dark = keep & (Da >= np.percentile(Da[keep], Y2C["dark_q"]))
            fade = float((Db[dark] < Da[dark] - Y2C["drop"]).mean())
            v = {"dark_fading": round(fade, 4), "kept_wall": round(float(keep.mean()), 3)}
            good = fade <= Y2C["share"]
            for k in Y2C["layers"]:
                if k in a and k in b:
                    ma = float(np.nan_to_num(a[k].astype(np.float32))[keep].mean())
                    mb = float(np.nan_to_num(b[k].astype(np.float32))[keep].mean())
                    v[k[2:]] = [round(ma, 4), round(mb, 4)]
                    if ma >= Y2C["min_mean"]:
                        good &= mb >= Y2C["keep"] * ma
            ok &= bool(good)
            step["planes"][n] = v
        out.append(step)
        if not ok:
            bad.append(i)
    return res("Y2", not bad, {"steps": out, "bad_steps": bad})


def series_vacant(runs):
    """Y1: the years-vacant control moves the age layers together: between steps (Derelict + 0 / 5 / 10 / 25 years), the
    flaked share x1.2 or +2 points, the railing's rust x1.2 or +5 points, the uprights' failed length F by
    -ln(1 - F) x1.05 or more, the tone up by 0.01 or more while under 0.45 (never down by more than 0.005 above it), the
    growth cover c by -ln(1 - c) x1.05 or more while under 0.80 (never down by more than 0.01 above it)."""
    st = [_stats(c, p) for c, p in runs]
    bad = []
    for i in range(len(st) - 1):
        a, b = st[i], st[i + 1]
        ok = (b["flaked"] >= a["flaked"] * Y1C["peel"][0] or b["flaked"] >= a["flaked"] + Y1C["peel"][1])
        ok &= (b["rust"] >= a["rust"] * Y1C["rust"][0] or b["rust"] >= a["rust"] + Y1C["rust"][1])
        hz = lambda v: -np.log(max(1.0 - min(float(v), 0.9999), 1e-4))  # noqa: E731
        ok &= hz(b["failed"]) >= hz(a["failed"]) * Y1C["failed_hz"]
        if a["tone"] < Y1C["tone_ceiling"]:
            ok &= b["tone"] >= a["tone"] + Y1C["tone_rise"]
        else:
            ok &= b["tone"] >= a["tone"] - Y1C["tone_drop"]
        if a["growth"] < Y1C["growth_ceiling"]:
            ok &= hz(b["growth"]) >= hz(a["growth"]) * Y1C["growth_hz"]
        else:
            ok &= b["growth"] >= a["growth"] - Y1C["growth_drop"]
        if not ok:
            bad.append(i)
    return res("Y1", not bad, {"steps": [{k: round(v, 4) for k, v in s_.items()} for s_ in st], "bad_steps": bad})
