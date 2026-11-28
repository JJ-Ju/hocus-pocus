"""gate_o.py - round O: the structural damage's rules (S1-S6), measured from a build's plan (struct_<plane>.pkl.gz) and
its drawing at 50 px/m (st_* arrays in <plane>.npz).

Bands by cfg["corrosion"]: 0 the inland block (docs/redesign/research/weathering-decayed-photo-refs.md B1: mild sites 15-55 years vacant), 1 sea air (B2: Hashima
at 18-36 years). Between them no photo fixes a band: a build there must lie within the envelope of the two ends' bands,
and S7 holds it between the two ends' builds. Every band is at the years vacant the build has; S1 compares the steps of
a series.
"""
import os

import numpy as np

# fallen bar length by member at 25 years vacant: (lo, hi) at corrosion 0 and at 1. [P] = docs/redesign/research/weathering-decayed-photo-refs.md
S2_BANDS = {
    "nose": ((0.0, 0.05), (0.10, 0.45)),        # slab noses: 0 of ~45 broken on mild sites [P 22-29]; Hashima 10-35 % [P 30, 34]
    "roof_top": ((0.03, 0.30), (0.20, 0.80)),   # roof parapet tops: 10-30 % at Matsuo, a snow site [P 7-9]; harsh: no photo, >= mild
    "thin_top": ((0.0, 0.05), (0.10, 0.70)),    # balcony and gallery parapet tops
    "thin_mesh": ((0.0, 0.01), (0.05, 0.70)),   # parapet faces: Hashima No. 31's gallery 30-70 % [P 33], other blocks less
    "wall_mesh": ((0.0, 0.002), (0.002, 0.04)),  # open walls: none on mild sites; Hashima 0.5-4 % per face [P 30, 31]
}
S4_LARGEST = ((0.0, 0.6), (0.3, 7.0))           # the largest break's equivalent diameter (m) off the roof parapet
S4_ROOF = ((0.0, 1.5), (0.3, 7.0))              # ... on the roof parapet
S5_WALL = ((0.0, 0.01), (0.0, 0.04))            # share of the open wall's area fallen (struct only)
S3_BAR_OUT = 0.02                               # at most this share of the drawn bar lies outside fallen cover
S3_SHOWN = 0.70                                 # of the segments whose cover has fallen, this share show their bar
S3_MIN = 10                                     # ... where at least this many have fallen (a metre of bar): a share of three is noise
S6_STAIN = 1.5                                  # mild: the stained length of slab noses over the fallen length, at least
S1_KEEP = 0.98                                  # a step keeps this share of the earlier step's fallen pixels
KIND = {"nose": 0, "head": 1, "top": 2, "sill": 3, "jamb": 4, "mesh": 5}


def _band(b, q):
    if q <= 0.0:
        return tuple(float(v) for v in b[0])
    if q >= 1.0:
        return tuple(float(v) for v in b[1])
    return (float(min(b[0][0], b[1][0])), float(max(b[0][1], b[1][1])))


def _scale(band, V):
    """A 25-year band at V years: the upper end grows with the years (nothing is required before 25)."""
    lo, hi = band
    return (lo if V >= 25 else 0.0, hi * max(V, 1.0) / 25.0 if V < 25 else hi * (1.0 + 0.04 * (V - 25)))


def members(G):
    thin, roof, kd = G["thin"], G["roof"], G["kind"]
    return {"nose": kd == 0, "roof_top": (kd == 2) & roof, "thin_top": (kd == 2) & thin & ~roof,
            "thin_mesh": (kd == 5) & thin & ~roof, "wall_mesh": (kd == 5) & ~thin}


def measure(d, plane, V):
    import wx_struct as ws
    S = ws.load(os.path.join(d, "struct_%s.pkl.gz" % plane))
    z = np.load(os.path.join(d, plane + ".npz"))
    G, ppm = S["seg"], S["ppm"]
    ln = (G["b"] - G["a"]) / ppm
    out = {"fallen": {}, "cracked": {}, "length_m": {}}
    for name, m in members(G).items():
        tot = float(ln[m].sum())
        out["length_m"][name] = round(tot, 1)
        out["fallen"][name] = float(ln[m & (G["tau_s"] <= V)].sum()) / tot if tot > 0 else None
        out["cracked"][name] = float(ln[m & (G["tau_c"] <= V) & (G["tau_s"] > V)].sum()) / tot if tot > 0 else None
    brk = z["st_brk"].astype(np.float32) >= 0.5
    bar = z["st_bar"].astype(np.float32)
    conc = S["conc"]
    H, W = conc.shape
    iy = np.clip(G["y"].astype(int), 0, H - 1)
    ix = np.clip(G["x"].astype(int), 0, W - 1)
    out["bar_outside"] = float(bar[~brk].sum() / max(float(bar.sum()), 1e-9))
    fl = G["tau_s"] <= V
    shown = np.zeros(fl.sum(), bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            shown |= bar[np.clip(iy[fl] + dy, 0, H - 1), np.clip(ix[fl] + dx, 0, W - 1)] > 0.05
    out["bar_shown"] = float(shown.mean()) if shown.size else None
    out["fallen_segs"] = int(shown.size)
    # the largest break, on and off the roof parapet; the wall's fallen share
    from weather_measure import label
    lab, n = label(brk)
    rows = np.arange(H)[:, None] * np.ones((1, W), int)
    tr = z["etop"].shape[0] and None
    big, big_roof = 0.0, 0.0
    if n:
        cnt = np.bincount(lab.ravel(), minlength=n + 1)[1:]
        ymin = np.full(n + 1, H)
        np.minimum.at(ymin, lab.ravel(), rows.ravel())
        roof_rows = int(G["y"][G["roof"]].max()) + 2 if G["roof"].any() else -1
        eq = 2.0 * np.sqrt(cnt / np.pi) / ppm
        on_roof = ymin[1:] <= roof_rows
        big = float(eq[~on_roof].max()) if (~on_roof).any() else 0.0
        big_roof = float(eq[on_roof].max()) if on_roof.any() else 0.0
    out["largest_m"], out["largest_roof_m"] = big, big_roof
    thin_px = np.zeros((H, W), bool)
    thin_px[iy[G["thin"]], ix[G["thin"]]] = True
    from weather_measure import gauss
    thin_a = gauss(thin_px.astype(np.float32), 0.15 * ppm) > 0.02
    wall = conc & ~thin_a
    out["wall_fallen"] = float(brk[wall].mean()) if wall.any() else 0.0
    out["conc_fallen"] = float(brk[conc].mean())
    out["bar_m_per_m2"] = float(bar[conc].sum() / ppm / max(float(conc.sum()) / ppm ** 2, 1e-9))
    st = z["st_stain"].astype(np.float32)
    nose = G["kind"] == 0
    stained = np.zeros(nose.sum(), bool)
    for dy in (-3, -2, -1, 0, 1, 2, 3):                    # on the slab edge itself, 6 cm either side of the bar
        stained |= st[np.clip(iy[nose] + dy, 0, H - 1), ix[nose]] >= 0.08
    out["nose_stained"] = float(stained.mean()) if stained.size else None
    out["V"] = float(V)
    return out


def rules(m, q, V):
    """The rule results of one plane's measures at corrosion q, V years vacant."""
    res = []
    for name, band in S2_BANDS.items():
        v = m["fallen"].get(name)
        if v is None or m["length_m"].get(name, 0) < 20.0:
            continue
        lo, hi = _scale(_band(band, q), V)
        res.append({"rule": "S2", "what": "fallen length, " + name, "value": v, "band": [lo, hi], "ok": bool(lo <= v <= hi)})
    res.append({"rule": "S3", "what": "bar drawn outside fallen cover", "value": m["bar_outside"], "band": [0, S3_BAR_OUT],
                "ok": bool(m["bar_outside"] <= S3_BAR_OUT)})
    if m["bar_shown"] is not None and V >= 10 and m.get("fallen_segs", 0) >= S3_MIN:
        res.append({"rule": "S3", "what": "fallen segments showing their bar", "value": m["bar_shown"], "band": [S3_SHOWN, 1],
                    "ok": bool(m["bar_shown"] >= S3_SHOWN)})
    for key, band in (("largest_m", S4_LARGEST), ("largest_roof_m", S4_ROOF)):
        lo, hi = _band(band, q)
        lo = lo if V >= 25 else 0.0
        res.append({"rule": "S4", "what": key, "value": m[key], "band": [lo, hi], "ok": bool(lo <= m[key] <= hi)})
    lo, hi = _band(S5_WALL, q)
    res.append({"rule": "S5", "what": "open wall fallen", "value": m["wall_fallen"], "band": [lo, hi],
                "ok": bool(lo <= m["wall_fallen"] <= hi)})
    if q <= 0.0 and V >= 25 and m["nose_stained"] is not None:
        need = S6_STAIN * (m["fallen"].get("nose") or 0.0)
        res.append({"rule": "S6", "what": "slab noses stained (against fallen x %.1f)" % S6_STAIN, "value": m["nose_stained"],
                    "band": [need, 1], "ok": bool(m["nose_stained"] >= need and m["nose_stained"] >= 0.03)})
    return res


def series(dirs, plane):
    """S1: each step keeps the earlier step's fallen cover (a later year only adds)."""
    out = []
    prev = None
    for d in dirs:
        b = np.load(os.path.join(d, plane + ".npz"))["st_brk"].astype(np.float32) >= 0.5 if os.path.exists(
            os.path.join(d, "struct_%s.pkl.gz" % plane)) else None
        if prev is not None and b is not None and prev.any():
            keep = float((prev & b).sum() / prev.sum())
            out.append({"rule": "S1", "what": "fallen cover kept from the step before", "value": keep, "band": [S1_KEEP, 1],
                        "ok": bool(keep >= S1_KEEP)})
        if b is not None:
            prev = b
    return out


S7_TOL = 0.003                                  # S7: a member's fallen share may dip this much against less corrosion


def air(dirs):
    """S7: builds of one block that differ in corrosion only, in rising order: each member's fallen share, and the
    open wall's, does not fall as the air gets harder."""
    import json
    out = []
    meta = json.load(open(os.path.join(dirs[0], "meta.json"), encoding="utf-8"))
    for plane in meta["planes"]:
        ms = []
        for d in dirs:
            mt = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
            V = float(mt["config"].get("vacant", 0.0) or 0.0)
            ms.append(measure(d, plane, V))
        keys = [("fallen", k) for k in S2_BANDS if (ms[0]["length_m"].get(k, 0) or 0) >= 20.0] + [("wall_fallen", None)]
        for grp, k in keys:
            v = [m[grp][k] if k else m[grp] for m in ms]
            drop = max([v[i] - v[i + 1] for i in range(len(v) - 1)] + [0.0])
            out.append({"rule": "S7", "what": "rises with the air, " + (k or "open wall"), "value": float(drop),
                        "band": [0, S7_TOL], "ok": bool(drop <= S7_TOL), "plane": plane, "steps": [round(float(x), 4) for x in v]})
    return out


def check(d):
    """All planes of a build: measures, rule results, pass or fail. Writes <d>/gate_o.json."""
    import json
    meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    V = float(meta["config"].get("vacant", 0.0) or 0.0)
    q = float(meta["config"].get("corrosion", 0.0) or 0.0)
    out = {"V": V, "corrosion": q, "planes": {}, "rules": []}
    for plane in meta["planes"]:
        if not os.path.exists(os.path.join(d, "struct_%s.pkl.gz" % plane)):
            continue
        m = measure(d, plane, V)
        out["planes"][plane] = m
        for r in rules(m, q, V):
            out["rules"].append(dict(r, plane=plane))
    out["pass"] = bool(all(r["ok"] for r in out["rules"]))
    json.dump(out, open(os.path.join(d, "gate_o.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    import json
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1] == "air":
        res = air(sys.argv[2:])
        print(json.dumps({"rules": res, "pass": bool(all(r["ok"] for r in res))}, indent=1))
    elif sys.argv[1] == "series":
        res = []
        meta = json.load(open(os.path.join(sys.argv[2], "meta.json"), encoding="utf-8"))
        for plane in meta["planes"]:
            res += [dict(r, plane=plane) for r in series(sys.argv[2:], plane)]
        print(json.dumps({"rules": res, "pass": bool(all(r["ok"] for r in res))}, indent=1))
    else:
        o = check(sys.argv[1])
        for r in o["rules"]:
            print("%s %-4s %-9s %-44s %.4f  band %s" % ("ok  " if r["ok"] else "FAIL", r["rule"], r["plane"], r["what"], r["value"],
                                                        [round(float(b), 4) for b in r["band"]]))
        print("gate_o: %s (%d rules, %d failed)" % ("ACCEPTED" if o["pass"] else "REJECTED", len(o["rules"]),
                                                    sum(not r["ok"] for r in o["rules"])))
