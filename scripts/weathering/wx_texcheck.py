"""wx_texcheck.py - the texture stage's rules on a build's fine composites: T0 (round J) the player's screen
gets at most 2 screen pixels per texel of each detail carrier at its nearest approach, T1 detail at game
texel density, T2 no tile period shows, T3 the fine composite keeps the coarse amounts; and the close-up
parts of P3 (flakes) and R7 (rims round rust). Called by weather_gate.py texture <build> (or directly).

python -I wx_texcheck.py <build_dir> [--json out.json]
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wx_hires as wh  # noqa: E402

# fixed check windows per plane (50 px/m boxes): open wall away from openings, and a close-up spot
WINDOWS = {"S_front": {"open": (1260, 400, 1460, 600), "close": (1323, 380, 1423, 440)},
           "N_front": {"open": (2580, 730, 2780, 930)},     # round I: plain wall (was 1260-1460: 21 % windows,
                                                             # a pipe and meter boxes repeating every storey)
           "W_gable": {"open": (200, 900, 500, 1200)}}
T1C = {"detail_ppm": 1000.0, "coat_ppm": 1000.0}
# round J (research art-review-and-qa.md 6.1-6.2): screen px per metre at a player's camera,
# p = W / (2 tan(HFOV / 2) d), UE's 90 deg horizontal FOV on a 3,840 px (4K) screen; the danchi's
# metrics sheet: nearest approach per surface class (walls and railings 1.0 m: a player at the wall,
# the far end of the research's walkway range; entrances and stair cores at 0.5 m are not in these
# planes). Detail carriers fail above 2 screen px per texel; the 50 px/m masks may exceed it because the
# detail reveals their edges (the edge rule).
T0C = {"screen_px": 3840, "hfov_deg": 90.0, "d_min": {"wall": 1.0, "rail": 1.0}, "max_m": 2.0,
       "report_d": (0.5, 1.0, 2.0, 5.0, 20.0)}
P3C = {"window": ("S_front", (1700, 1696, 1800, 1786), 1000.0), "ramp_px": 1.5, "b_L": (55.0, 68.0), "b_C": 4.0,
       "a_dL": (2.0, 10.0), "a_dab": 2.0, "size_mm": {"worn": (3.0, 30.0), "derelict": (10.0, 1e9), "decayed": (10.0, 1e9)},
       # round N: concrete open for decades darkens to 0.75-0.80 of its lightness in clean air (decayed-facade-evidence.md
       # 1.2, [S 5 via 4]: stone, long term, EC < 1 ug/m3): Decayed's floor 55 x 0.75; a years-vacant entry between
       "b_L_vac": {"derelict": (55.0, 68.0), "decayed": (41.0, 68.0)},
       "b_C_ring": 1.0}     # and it carries the paint's own deposits: no more colourful than the paint round it + 1
R7CC = {"window": ("S_front", (1800, 1275, 1940, 1355), 1000.0), "patch_mm": 20.0, "rim_px": 2, "rim_share": 0.30,
        "edge_mm": 10.0,                                      # J28: patches with under 1 cm of edge on painted steel are left out
        "patches_share": 0.50}
T2C = {"ppm": 200.0, "max_excess": 0.15}
# round K: the player's 1:1 view (the rails at arm's length, 1,920 px/m): a run reads when a stripe 2 mm or more wide
# differs from the clean paint by dE 15 or more (research member-rust-and-geometry-aware-wear.md); its head by 30; its hue
# 50-80 deg (orange-brown to ochre, not pink)
R8CC = {"window": ("S_front", (1840, 1284, 1890, 1340), 1920.0), "alpha": 0.3, "w_mm": 2.0, "dE": 15.0, "head_dE": 30.0,
        "head_mm": 30.0, "hue": (50.0, 80.0), "gap_mm": 10.0, "min_mm": 30.0,
        "a": (0.25, 0.5, 0.6, 0.75, 1.0), "bars": (0.30, 0.60, 0.80, 0.85, 0.85), "frac": (0.02, 0.25, 0.55, 0.70, 0.80),
        "from": 0.2}
R7MC = {"L": (38.0, 48.0), "a": (0.0, 4.0), "b": (2.0, 8.0), "min_px": 50}   # K: exposed steel, tarnished (research member-rust)
# round K: grooves (the north walkway, 1:1): lips chip 3x the open face or more, the floor flakes 0.6x at most, a crack
# along 30 % (Worn) / 60 % (Derelict) of the joint (research member-rust-and-geometry-aware-wear.md)
N6C = {"window": ("N_front", (2600, 760, 2700, 816), 1920.0), "lip_x": 3.0, "lip_min": 0.04, "floor_x": 0.6, "floor_add": 0.02,
       "crack": {"worn": 0.30, "derelict": 0.60, "decayed": 0.80}, "crack_max_early": 0.10, "early": ("new", "kept"), "open_m": 0.03,
       "adj_m": (0.015, 0.06)}   # round N: the floor is compared with the raised face beside it (1.5-6 cm from the groove)
T3C = {"mean": 0.03, "p05": 0.85, "p95": 1.15, "erode_px": 1, "flake_a": 0.02, "block": 3, "block_p": (0.90, 1.10),
       "min_px": 50}
# round N: the percentiles are taken over the cells with their paint on (no flake in the cell or its eight neighbours);
# the cells at flakes keep their mean (1 +- 0.03), and every whole-wall 6 cm block (3 x 3 cells) stays within 0.90-1.10.
# Evidence (roundN/art, sp_*.log): a flake's edge is drawn 'there or gone' at the fine grid (J19), so a 2 cm cell on it
# reads 0.85-1.28 of the 50 px/m map at Derelict (N, 7.8 % of the cells) exactly as at Derelict + 25 years (0.85-1.24,
# 40 % of the cells): the spread is the edge's, the same at every age, and the wall-wide percentiles fell into it once
# the edge cells passed 10 %. The painted cells there read 0.926-1.107, the 6 cm blocks 0.945-1.081.
# round L: the bars' arrises at 1:1 (the user, round K: rust "on the edges of each bar facing the outside", the metal
# exposed before the rust builds) and the groove crack's path ("locally more jagged", straight overall)
R12CC = {"window": ("S_front", (1840, 1284, 1890, 1340), 1920.0), "arris_q": 0.25, "arris_share": 0.70, "rows_er_max": 0.6,
         "a": (0.5, 0.61, 0.75, 1.0, 1.25), "bars": (0.25, 0.45, 0.60, 0.80, 0.90), "fail_mm": 30.0, "from": 0.5,
         "min_px": 200}
N6J = {"dev_mm": (0.5, 2.5), "turns_10cm": (8.0, 45.0), "tort": (1.02, 1.10), "max_mm": 5.5, "min_cols_mm": 50.0}
# ^ L3 (research roundL B1.1-B1.7): within 3 mm of the floor's middle along most of it, 5 mm at most (+ half its width);
#   visible tortuosity 1.03-1.07 at 0.5-1 mm/px (1.2 reads as a scribble), a little above for the user's zigzag


def res(rid, ok, value, detail=""):
    return {"id": rid, "pass": (None if ok is None else bool(ok)), "value": value, "detail": detail}


def rule_T1():
    """Every detail tile and the coat's detail at 1,000 px/m or more."""
    vals = {}
    for name in sorted({v[1] for v in wh.REFINE.values() if v[1]}):
        t = wh.tile(name)
        vals[name] = round(t.u.shape[1] / t.w_m, 1)
    C = wh.coat()
    vals["coat_detail"] = round(C["detail"].shape[1] / C["det_m"], 1)
    vals["coat_macro"] = round(C["macro"].shape[1] / C["tile_m"], 1)
    low = [k for k, v in vals.items() if k != "coat_macro" and v < T1C["detail_ppm"]]
    return res("T1", not low, vals, ("below %d px/m: %s" % (T1C["detail_ppm"], low)) if low else "")


def coef_excess(Y, lag_px):
    """Correlation coefficient of a (high-passed) image at lag (0, L) and (L, 0), less the median over
    the ring at that radius: a tile repeating at L scores near its share of the variance (plain
    wrapped tiles 0.98), hex-tiled or untiled detail near 0 (research tiling-and-distribution-algorithms)."""
    f = Y - Y.mean()
    H, W = f.shape
    F = np.fft.rfft2(f, s=(2 * H, 2 * W))
    ac = np.fft.fftshift(np.fft.irfft2(np.abs(F) ** 2, s=(2 * H, 2 * W)))
    cy, cx = ac.shape[0] // 2, ac.shape[1] // 2
    yy, xx = np.mgrid[0:ac.shape[0], 0:ac.shape[1]]
    rho = ac / np.maximum((H - np.abs(yy - cy)) * (W - np.abs(xx - cx)), 1) / max(float(f.var()), 1e-12)
    ring = np.abs(np.hypot(yy - cy, xx - cx) - lag_px) < 1.5
    return max(float(rho[cy, cx + lag_px]), float(rho[cy + lag_px, cx])) - float(np.median(rho[ring]))


def rule_T2(d, planes):
    """At each tile period the luminance correlation of open wall at 200 px/m exceeds its ring's median
    by 0.15 or less."""
    out, bad = {}, []
    periods = {"coat": wh.coat()["tile_m"], "coat_detail": wh.coat()["det_m"]}
    for name in sorted({v[1] for v in wh.REFINE.values() if v[1]}):
        t = wh.tile(name)
        periods[name] = t.w_m
        if t.h_m != t.w_m:
            periods[name + "_h"] = t.h_m
    for plane, wins in WINDOWS.items():
        if plane not in planes or "open" not in wins:
            continue
        res_ = wh.compose(d, plane, wins["open"], T2C["ppm"])
        Y = res_["albedo"] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        Y = Y - wh._box_blur(Y, int(0.05 * T2C["ppm"]))          # high-pass: the detail's own structure
        st = {}
        for k, P in periods.items():
            lag = int(round(P * T2C["ppm"]))
            if lag >= min(Y.shape) - 2:
                continue
            st[k] = round(coef_excess(Y, lag), 3)
            if st[k] > T2C["max_excess"]:
                bad.append("%s %s %.2f" % (plane, k, st[k]))
        out[plane] = st
    return res("T2", not bad, out, "; ".join(bad))


def rule_T3(d, planes):
    """The fine composite box-filtered to 50 px/m against the build: luminance ratio over walls."""
    out, bad = {}, []
    for plane, wins in WINDOWS.items():
        if plane not in planes:
            continue
        for k, box in wins.items():
            ppm = 1000.0 if k == "close" else 200.0
            r = wh.compose(d, plane, box, ppm)
            c = check_mean_eroded(r, d, plane)
            out["%s/%s" % (plane, k)] = c
            pt, fl, bk = c["painted"], c["flaked"], c["block"]
            if (abs(c["mean_ratio"] - 1) > T3C["mean"]
                    or (pt is not None and (pt["p05"] < T3C["p05"] or pt["p95"] > T3C["p95"]))
                    or (fl is not None and abs(fl["sum_ratio"] - 1) > T3C["mean"])
                    or (bk is not None and (bk["p05"] < T3C["block_p"][0] or bk["p95"] > T3C["block_p"][1]))):
                bad.append("%s/%s" % (plane, k))
    return res("T3", not bad, out, ", ".join(bad))


def check_mean_eroded(res_, d, plane):
    R = res_["region"]
    z = np.load(os.path.join(d, plane + ".npz"))
    f = int(round(R.ppm / wh.P50))
    A = res_["albedo"]
    H, W = (A.shape[0] // f) * f, (A.shape[1] // f) * f
    lum = np.array([0.2126, 0.7152, 0.0722], np.float32)
    Yf = (A[:H, :W] @ lum).reshape(H // f, f, W // f, f).mean(axis=(1, 3))
    x0, y0 = int(round(R.X[0] * wh.P50 - 0.5)), int(round(R.Y[0] * wh.P50 - 0.5))
    Yc = z["rgb"][y0:y0 + H // f, x0:x0 + W // f].astype(np.float32) @ lum
    wall = np.isin(z["cls"][y0:y0 + H // f, x0:x0 + W // f], (1, 2))
    e = T3C["erode_px"]
    core = wall.copy()
    for dy in range(-e, e + 1):
        for dx in range(-e, e + 1):
            core &= np.roll(np.roll(wall, dy, 0), dx, 1)
    ratio = Yf / np.maximum(Yc, 1e-4)
    r = ratio[core]
    out = {"mean_ratio": round(float(r.mean()), 4), "p05": round(float(np.percentile(r, 5)), 4),
           "p95": round(float(np.percentile(r, 95)), 4), "px": int(core.sum())}
    pa = (np.nan_to_num(z["peel_a"][y0:y0 + H // f, x0:x0 + W // f].astype(np.float32)) if "peel_a" in z.files
          else np.zeros_like(Yc))
    painted = pa <= T3C["flake_a"]                       # round N: no flake in the cell or its eight neighbours
    p0 = painted.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            painted &= np.roll(np.roll(p0, dy, 0), dx, 1)
    st = lambda v: None if v.size < T3C["min_px"] else {  # noqa: E731
        "share": round(v.size / max(float(core.sum()), 1.0), 3), "mean": round(float(v.mean()), 4),
        "p05": round(float(np.percentile(v, 5)), 4), "p95": round(float(np.percentile(v, 95)), 4)}
    out["painted"], out["flaked"] = st(ratio[core & painted]), st(ratio[core & ~painted])
    if out["flaked"] is not None:                        # round N: the flake cells' amount is their summed luminance
        fm_ = core & ~painted                            # (fine over coarse). The mean of the cells' ratios rises when a
        out["flaked"]["sum_ratio"] = round(float(Yf[fm_].sum() / max(float(Yc[fm_].sum()), 1e-6)), 4)   # dark flake and
        # the light paint beside it trade luminance across the fine edge (d / Y_dark - d / Y_light > 0), with no amount moved
    n = T3C["block"]
    Hb, Wb = ratio.shape[0] // n, ratio.shape[1] // n
    blk = lambda a: a[:Hb * n, :Wb * n].reshape(Hb, n, Wb, n)  # noqa: E731
    okb = blk(core).all(axis=(1, 3))
    rb = (blk(Yf).mean(axis=(1, 3)) / np.maximum(blk(Yc).mean(axis=(1, 3)), 1e-4))[okb]
    out["block"] = None if rb.size < T3C["min_px"] else {
        "n": int(rb.size), "p05": round(float(np.percentile(rb, 5)), 4), "p95": round(float(np.percentile(rb, 95)), 4)}
    return out


def screen_ppm(d_m):
    return T0C["screen_px"] / (2.0 * np.tan(np.radians(T0C["hfov_deg"]) / 2.0) * d_m)


def rule_T0():
    """T0 (round J): magnification m = screen px per metre at the nearest approach / the carrier's px per
    metre, for every detail carrier; fail above 2. The masks are reported, not judged (edge rule)."""
    car = {}
    for name in sorted({v[1] for v in wh.REFINE.values() if v[1]}):
        t = wh.tile(name)
        car[name] = t.u.shape[1] / t.w_m
    C = wh.coat()
    car["coat_detail"] = C["detail"].shape[1] / C["det_m"]
    import wx_concrete as wc
    car["concrete"] = wc.N / wc.TILE_M
    d0 = T0C["d_min"]["wall"]
    m = {k: round(screen_ppm(d0) / v, 2) for k, v in car.items()}
    rep = {}
    for d_ in T0C["report_d"]:
        rep["%g m" % d_] = {"screen_px_m": round(screen_ppm(d_), 1), "detail_1000": round(screen_ppm(d_) / 1000.0, 2),
                            "mask_50": round(screen_ppm(d_) / 50.0, 1)}
    bad = [k for k, v in m.items() if v > T0C["max_m"]]
    return res("T0", not bad, {"d_min_m": d0, "magnification": m, "by_distance": rep},
               ("over %g at %g m: %s" % (T0C["max_m"], d0, bad)) if bad else "")


def _lab(A):
    import weather_measure as wm
    return wm.linear_to_lab(np.clip(A, 0, 1).astype(np.float64))


def rule_P3c(d, planes, preset, vacant=0.0):
    """P3 at 1 mm/px: flake outlines crisp (the 0.9-0.1 ramp <= 1.5 px), typical flake size by preset (ISO
    4628-5 size classes: Worn 3-30 mm, Derelict 10 mm and up), type-b flakes show concrete (L* 55-68,
    C* <= 4), type-a flakes an older coat 2-10 L* lighter than the paint round them."""
    plane, box, ppm = P3C["window"]
    early = preset in ("new", "kept", "typical")
    if plane not in planes:
        return res("P3", None, None, "no window plane")
    r = wh.compose(d, plane, box, ppm)
    ex = r.get("extra") or {}
    if "peel_a" not in ex:
        return res("P3", True if early else None, None, "no flakes in the window")
    a, pk, b = ex["peel_a"], ex["peel_pk"], ex["peel_b"]
    mrel = np.clip(a / np.maximum(pk, 1e-6), 0, 1)
    core = mrel > 0.9
    if core.sum() < 30:
        return res("P3", True if early else None, {"flake_px": int(core.sum())}, "too few flake pixels")
    bm = mrel > 0.5                                      # J21: the mean 0.9-0.1 width, partial px per outline px
    per = bm & ~(np.roll(bm, 1, 0) & np.roll(bm, -1, 0) & np.roll(bm, 1, 1) & np.roll(bm, -1, 1))
    tr = (mrel > 0.1) & (mrel < 0.9)
    ramp = float(tr.sum()) / max(float(per.sum()), 1.0)
    import weather_measure as wm
    lab_, n = wm.label(mrel > 0.5)
    sizes = np.bincount(lab_.ravel())[1:]
    dmm = 2 * np.sqrt(sizes / np.pi) * 1000.0 / ppm
    typ = float(np.sum(dmm * sizes) / max(np.sum(sizes), 1))          # area-weighted mean size (mm)
    L = _lab(r["albedo"])
    C = np.hypot(L[..., 1], L[..., 2])
    tb = core & (b > 0.5)
    ta = core & (b < 0.5)
    def _grow(m_, rr_):
        o_ = m_.copy()
        for dy in range(-rr_, rr_ + 1):
            for dx in range(-rr_, rr_ + 1):
                if dy * dy + dx * dx <= rr_ * rr_:
                    o_ |= np.roll(np.roll(m_, dy, 0), dx, 1)
        return o_
    fl_ = mrel > 0.5                                   # J16: the paint 3-8 mm out, past the 1.5 mm lip
    ring = _grow(fl_, max(3, int(0.008 * ppm))) & ~_grow(fl_, max(2, int(0.003 * ppm)))
    ring &= ~(mrel > 0.1) & np.isin(r["cls"], (1, 2))
    v = {"ramp_px": round(ramp, 2), "flakes": int(n), "typical_mm": round(typ, 1),
         "largest_mm": round(float(dmm.max()) if dmm.size else 0.0, 1)}
    oks = [ramp <= P3C["ramp_px"]]
    if tb.sum() >= 30:
        v["type_b_L"] = round(float(np.median(L[..., 0][tb])), 1)
        v["type_b_C"] = round(float(np.median(C[tb])), 2)
        bL, bC = P3C["b_L"], P3C["b_C"]
        if preset == "decayed" or (preset == "derelict" and vacant > 0):     # round N: concrete open for years
            import gate_j as gj
            bL = gj.vac_row(P3C["b_L_vac"], {"preset": preset, "vacant": vacant})
            if ring.sum() >= 30:
                v["ring_C"] = round(float(np.median(C[ring])), 2)
                bC = max(bC, v["ring_C"] + P3C["b_C_ring"])
            v["type_b_band"] = [list(bL), round(bC, 2)]
        oks += [bL[0] <= v["type_b_L"] <= bL[1], v["type_b_C"] <= bC]
    if ta.sum() >= 30 and ring.sum() >= 30:              # J21: 2-10 L* lighter, or a hue step away
        dL = float(np.median(L[..., 0][ta]) - np.median(L[..., 0][ring]))
        dab = float(np.hypot(np.median(L[..., 1][ta]) - np.median(L[..., 1][ring]),
                             np.median(L[..., 2][ta]) - np.median(L[..., 2][ring])))
        v["type_a_dL"], v["type_a_dab"] = round(dL, 1), round(dab, 1)
        oks.append(P3C["a_dL"][0] <= dL <= P3C["a_dL"][1] or (abs(dL) <= P3C["a_dL"][1] and dab >= P3C["a_dab"]))
    sb = P3C["size_mm"].get(preset)
    if sb is not None:
        oks.append(sb[0] <= typ <= sb[1])
    return res("P3", all(oks), v)


def rule_R7c(d, planes, rust_amount):
    """R7 at 1 mm/px: from rust 0.5, >= 50 % of rust patches of 2 cm or more have exposed metal or lifted
    paint on >= 30 % of their perimeter."""
    if rust_amount < 0.5 - 1e-6:
        return res("R7c", True, {"rust": rust_amount}, "applies from rust 0.5")
    plane, box, ppm = R7CC["window"]
    if plane not in planes:
        return res("R7c", None, None, "no window plane")
    r = wh.compose(d, plane, box, ppm)
    ex = r.get("extra") or {}
    if "rust_a" not in ex:
        return res("R7c", None, None, "no rust anatomy in the window")
    import weather_measure as wm
    core = ex["rust_a"] > 0.12
    rim = ex["rim"]
    lab_, n = wm.label(core)
    if n == 0:
        return res("R7c", None, None, "no rust")
    sizes = np.bincount(lab_.ravel())
    min_px = np.pi * (0.5 * R7CC["patch_mm"] * ppm / 1000.0) ** 2
    er = core & np.roll(core, 1, 0) & np.roll(core, -1, 0) & np.roll(core, 1, 1) & np.roll(core, -1, 1)
    edge = core & ~er
    near = rim.copy()
    for _ in range(R7CC["rim_px"]):
        near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    st_ = ex.get("steel")                                  # J28: the perimeter where it borders painted steel
    paint = (st_ & ~core) if st_ is not None else ~core
    pn = paint | np.roll(paint, 1, 0) | np.roll(paint, -1, 0) | np.roll(paint, 1, 1) | np.roll(paint, -1, 1)
    edge = edge & pn
    tot = np.bincount(lab_[edge], minlength=n + 1)
    hit = np.bincount(lab_[edge & near], minlength=n + 1)
    min_edge = R7CC["edge_mm"] * ppm / 1000.0
    big = [i for i in range(1, n + 1) if sizes[i] >= min_px and tot[i] >= min_edge]
    if not big:
        return res("R7c", None, {"patches": 0}, "no rust patch of 2 cm or more in the window")
    shares = [hit[i] / tot[i] for i in big]
    ok_share = float(np.mean([s_ >= R7CC["rim_share"] for s_ in shares]))
    v = {"patches": len(big), "with_rim": round(ok_share, 3), "median_rim_share": round(float(np.median(shares)), 3)}
    ok = ok_share >= R7CC["patches_share"]
    mt = ex.get("metal")                                   # K: the exposed metal tarnished (L* 38-48, a* 0-4, b* 2-8)
    if mt is not None and mt.sum() >= R7MC["min_px"]:
        Lm = _lab(r["albedo"])[mt]
        md = [float(np.median(Lm[:, i])) for i in range(3)]
        v["metal_Lab"] = [round(x_, 1) for x_ in md]
        ok = ok and R7MC["L"][0] <= md[0] <= R7MC["L"][1] and R7MC["a"][0] <= md[1] <= R7MC["a"][1] and R7MC["b"][0] <= md[2] <= R7MC["b"][1]
    return res("R7c", ok, v)


def rule_R8c(d, planes, rust_amount):
    """R8 at the player's 1:1 view (the rails at arm's length): bars whose run reads (a stripe >= 2 mm wide at dE >= 15
    against the clean paint, from the T down, gaps under 1 cm crossed) for 3 cm or more: >= 30 / 60 / 80 / 85 / 85 % of
    the bars at rust 0.25 / 0.5 / 0.6 / 0.75 / 1.0 (from rust 0.2), the median reading run (over the bars with one)
    >= 2 / 25 / 55 / 70 / 80 % of its bar;
    heads (the top 3 cm) dE >= 30; the runs' hue 50-80 deg."""
    a = rust_amount
    if a < R8CC["from"] - 1e-6:
        return res("R8c", True, {"rust": a}, "applies from rust 0.2")
    plane, box, ppm = R8CC["window"]
    if plane not in planes:
        return res("R8c", None, None, "no window plane")
    r = wh.compose(d, plane, box, ppm)
    ex = r.get("extra") or {}
    if "run_af" not in ex:
        return res("R8c", None, None, "no member runs in the window")
    import weather_measure as wm
    L1, L0 = _lab(r["albedo"]), _lab(r["clean"])
    dE = np.sqrt(((L1 - L0) ** 2).sum(-1))
    stripe = ex["bar"] & (ex["run_af"] >= R8CC["alpha"]) & (dE >= R8CC["dE"])
    lab_, n = wm.label(ex["bar"])
    wpx = R8CC["w_mm"] * ppm / 1000.0
    gap = int(R8CC["gap_mm"] * ppm / 1000.0)
    hpx = int(R8CC["head_mm"] * ppm / 1000.0)
    fr, heads, hue_px, nb = [], [], [], 0
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab_ == i)
        y0, y1 = int(ys.min()), int(ys.max())
        if (y1 - y0) < 0.3 * ppm:
            continue                                        # not a bar (a stub)
        nb += 1
        rows = np.zeros(y1 - y0 + 1, bool)
        cnt = np.bincount(ys[stripe[ys, xs]] - y0, minlength=y1 - y0 + 1)
        rows = cnt >= wpx
        L = 0                                               # from the T down: the readable run, gaps under 1 cm crossed
        y = 0
        miss = 0
        while y < rows.size:
            if rows[y]:
                L = y + 1
                miss = 0
            else:
                miss += 1
                if miss > gap:
                    break
            y += 1
        f = L / max(rows.size, 1)
        if L * 1000.0 / ppm >= R8CC["min_mm"]:
            fr.append(f)
            hm = stripe[y0:y0 + hpx][:, int(xs.min()):int(xs.max()) + 1]
            if hm.sum() > 10:
                heads.append(float(np.median(dE[y0:y0 + hpx][:, int(xs.min()):int(xs.max()) + 1][hm])))
            hue_px.append(np.degrees(np.arctan2(L1[..., 2], L1[..., 1]))[y0:y0 + L][:, int(xs.min()):int(xs.max()) + 1][stripe[y0:y0 + L][:, int(xs.min()):int(xs.max()) + 1]])
        else:
            fr.append(0.0)
    if nb == 0:
        return res("R8c", None, None, "no bars in the window")
    fr = np.array(fr)
    reading = float((fr > 0).mean())
    med = float(np.median(fr[fr > 0])) if (fr > 0).any() else 0.0     # over the bars whose run reads
    hue = float(np.median(np.concatenate(hue_px))) if hue_px and sum(h.size for h in hue_px) else None
    hd = float(np.median(heads)) if heads else None
    keys = R8CC["a"]
    need_bars = float(np.interp(a, keys, R8CC["bars"]))
    need_fr = float(np.interp(a, keys, R8CC["frac"]))
    ok = (reading >= need_bars and med >= need_fr and (hd is None or hd >= R8CC["head_dE"])
          and (hue is None or R8CC["hue"][0] <= hue <= R8CC["hue"][1]))
    return res("R8c", ok, {"rust": round(a, 3), "bars": nb, "reading": round(reading, 3), "need": round(need_bars, 2),
                           "median_frac": round(med, 3), "need_frac": round(need_fr, 2),
                           "head_dE": None if hd is None else round(hd, 1), "hue": None if hue is None else round(hue, 1)})


def rule_R12c(d, planes, rust_amount):
    """R12 at the player's 1:1 view (the rails at arm's length, 1,920 px/m): where the coat failed along a bar's edges
    (rows whose rusted width share is under 0.6), >= 70 % of the edge rust lies in the outer quarter of the bar's width
    on either side (uniform would be 50 %); the bars with 3 cm or more of failed edge >= 25 / 45 / 60 / 80 / 90 % at rust
    0.5 / 0.61 / 0.75 / 1.0 / 1.25; the exposed steel tarnished (R7's colour band, 50 px or more)."""
    a = rust_amount
    if a < R12CC["from"] - 1e-6:
        return res("R12c", True, {"rust": a}, "applies from rust 0.5")
    plane, box, ppm = R12CC["window"]
    if plane not in planes:
        return res("R12c", None, None, "no window plane")
    r = wh.compose(d, plane, box, ppm)
    ex = r.get("extra") or {}
    if "edge_mem" not in ex:
        return res("R12c", None, None, "no edge failure in the window")
    import weather_measure as wm
    mem, t, rust_, metal_ = ex["edge_mem"], ex["edge_t"], ex["edge_rust"], ex["edge_metal"]
    er = ex["edge_rf"]
    rows_ok = mem & (er < R12CC["rows_er_max"])
    rr = rust_ & rows_ok
    q = R12CC["arris_q"]
    arris = (t < q) | (t > 1.0 - q)
    arr_sh = float((rr & arris).sum() / max(rr.sum(), 1)) if rr.sum() >= R12CC["min_px"] else None
    lab_, n = wm.label(mem)
    nb = nfail = 0
    fpx = R12CC["fail_mm"] * ppm / 1000.0
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab_ == i)
        if ys.max() - ys.min() < 0.3 * ppm:
            continue
        nb += 1
        rows = np.unique(ys[(rust_ | metal_)[ys, xs]])
        if rows.size >= fpx:
            nfail += 1
    bars_sh = nfail / nb if nb else None
    need = float(np.interp(a, R12CC["a"], R12CC["bars"]))
    v = {"rust": round(a, 3), "edge_rust_at_arrises": None if arr_sh is None else round(arr_sh, 3), "bars": nb,
         "bars_failed": None if bars_sh is None else round(bars_sh, 3), "need_bars": round(need, 2)}
    ok = (arr_sh is None or arr_sh >= R12CC["arris_share"]) and (bars_sh is None or bars_sh >= need)
    if metal_.sum() >= R7MC["min_px"]:
        Lm = _lab(r["albedo"])[metal_]
        md = [float(np.median(Lm[:, i])) for i in range(3)]
        v["metal_Lab"] = [round(x_, 1) for x_ in md]
        ok = ok and R7MC["L"][0] <= md[0] <= R7MC["L"][1] and R7MC["a"][0] <= md[1] <= R7MC["a"][1] and R7MC["b"][0] <= md[2] <= R7MC["b"][1]
    return res("R12c", ok, v)


def crack_path_stats(line, floor, horiz, ppm):
    """Round L: the floor crack's path across a horizontal groove's columns: the centroid row per column (columns with a
    crack pixel), its lateral deviation (std, mm), direction changes per 10 cm (of the centroid, over 1 mm steps),
    tortuosity (path length over straight length, per run of 5 cm or more), the largest offset from the floor's middle."""
    cols = np.flatnonzero((line & horiz).any(axis=0))
    if cols.size < N6J["min_cols_mm"] * ppm / 1000.0:
        return None
    ys = np.arange(line.shape[0])[:, None]
    m = line & horiz
    cy = (ys * m).sum(axis=0)[cols] / np.maximum(m.sum(axis=0)[cols], 1)
    fm = floor & horiz
    fy = (ys * fm).sum(axis=0)[cols] / np.maximum(fm.sum(axis=0)[cols], 1)
    off = (cy - fy) * 1000.0 / ppm                                   # mm from the floor's middle
    step = max(1, int(round(ppm / 1000.0)))                          # 1 mm
    runs = np.split(np.arange(cols.size), np.flatnonzero(np.diff(cols) > step + 1) + 1)
    turns, length, straight, dev = 0, 0.0, 0.0, []
    for r_ in runs:
        if r_.size * 1000.0 / ppm < 50.0:
            continue
        c_, o_ = cols[r_], off[r_]
        k = np.arange(0, c_.size, step)
        oo = o_[k]
        dx = np.diff(c_[k]) * 1000.0 / ppm
        dy = np.diff(oo)
        length += float(np.sqrt(dx * dx + dy * dy).sum())
        straight += float(dx.sum())
        sg = np.sign(dy[np.abs(dy) > 0.05])
        turns += int((np.diff(sg) != 0).sum())
        dev.append(o_ - o_.mean())
    if straight <= 0:
        return None
    return {"dev_mm": round(float(np.concatenate(dev).std()), 2), "turns_10cm": round(turns / straight * 100.0, 1),
            "tortuosity": round(length / straight, 3), "max_mm": round(float(np.abs(off).max()), 2)}


def rule_N6(d, planes, preset, vacant=0.0):
    """N6 at the 1:1 view of the north walkway's panel joint (a 20 mm groove): from Typical, the lips (4 mm outside the
    groove's edge) chipped or flaked >= 3x the open face (3 cm or more from a groove; 4 % at least), the floor flaked
    <= 0.6x the open face + 2 points; a crack along >= 30 % (Worn) / 60 % (Derelict) of the joint; New and Kept: the
    crack on <= 10 %. Round L: the crack's path locally jagged, straight overall (N6J: deviation 0.5-2.5 mm, 8-45
    direction changes per 10 cm, tortuosity 1.02-1.10, at most 5.5 mm from the groove's middle)."""
    plane, box, ppm = N6C["window"]
    if plane not in planes:
        return res("N6", None, None, "no window plane")
    r = wh.compose(d, plane, box, ppm)
    ex = r.get("extra") or {}
    jz = ex.get("jz")
    if jz is None:
        return res("N6", None, None, "no grooves in the window")
    wall = jz["wall"] > 0
    lip, floor = jz["lip"], jz["floor"]
    opn = wall & (jz["dj"] > N6C["open_m"])
    fl = np.zeros(wall.shape, bool)
    if "peel_a" in ex:
        fl = np.clip(ex["peel_a"] / np.maximum(ex["peel_pk"], 1e-6), 0, 1) > 0.5
    ch = ex.get("lip_chip", np.zeros(wall.shape, bool))
    lip_sh = float((fl | ch)[lip].mean()) if lip.any() else 0.0
    open_sh = float(fl[opn].mean()) if opn.any() else 0.0
    floor_sh = float(fl[floor].mean()) if floor.any() else 0.0
    adj = wall & ~lip & ~floor & (jz["dj"] > N6C["adj_m"][0]) & (jz["dj"] <= N6C["adj_m"][1])
    adj_sh = float(fl[adj].mean()) if adj.any() else open_sh
    ck = ex.get("groove_crack")
    cols = floor.any(axis=0)
    crack = float((np.asarray(ck).any(axis=0) & cols).sum() / max(cols.sum(), 1)) if ck is not None else 0.0
    v = {"preset": preset, "lip": round(lip_sh, 4), "open": round(open_sh, 4), "beside": round(adj_sh, 4),
         "floor": round(floor_sh, 4), "crack": round(crack, 3)}
    cps = None
    if ck is not None and "horiz" in jz:                  # round L: the crack's path, locally jagged, straight overall
        cps = crack_path_stats(np.asarray(ck), floor, np.asarray(jz["horiz"]), ppm)
        v["crack_path"] = cps
    if preset in N6C["early"]:                            # New and Kept: no crack yet (lips and floor not bound)
        return res("N6", crack <= N6C["crack_max_early"], v)
    if ck is not None and crack > 0 and "horiz" not in jz:   # L4: the path clause must be able to run where a crack is drawn
        return res("N6", False, v, "no groove direction: the crack's path cannot be measured")
    ok = lip_sh >= max(N6C["lip_x"] * open_sh, N6C["lip_min"]) and floor_sh <= N6C["floor_x"] * adj_sh + N6C["floor_add"]
    if preset in N6C["crack"]:
        ok = ok and crack >= N6C["crack"][preset]
    if cps is not None:
        ok = (ok and N6J["dev_mm"][0] <= cps["dev_mm"] <= N6J["dev_mm"][1] and N6J["turns_10cm"][0] <= cps["turns_10cm"] <= N6J["turns_10cm"][1]
              and N6J["tort"][0] <= cps["tortuosity"] <= N6J["tort"][1] and cps["max_mm"] <= N6J["max_mm"])
    return res("N6", ok, v)


def check(d):
    meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    planes = set(meta["planes"])
    cfg = meta.get("config", {})
    ov = cfg.get("override") or {}
    rust = float(ov.get("rust", (meta.get("amounts") or {}).get("rust", 0)) or 0)
    return [rule_T0(), rule_T1(), rule_T2(d, planes), rule_T3(d, planes),
            rule_P3c(d, planes, str(cfg.get("preset") or ""), float(cfg.get("vacant", 0) or 0)), rule_R7c(d, planes, rust),
            rule_R8c(d, planes, rust), rule_N6(d, planes, str(cfg.get("preset") or ""), float(cfg.get("vacant", 0) or 0)),
            rule_R12c(d, planes, rust)]


if __name__ == "__main__":
    d = sys.argv[1]
    out = check(d)
    for r in out:
        print("%-4s %s  %s %s" % (r["id"], {True: "pass", False: "FAIL", None: "na  "}[r["pass"]], json.dumps(r["value"])[:400], r["detail"]))
    if "--json" in sys.argv:
        json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
