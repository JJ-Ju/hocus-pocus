"""slice_geo.py - the structural description of the slice: one top-floor balcony bay of the danchi.

Engine-neutral source of truth (no Houdini here): the members as solids, their openings, every bar as
a polyline with its diameter and the vacant year its cover cracks and falls, the fracture seeds of each
member (so every variant of the slice is cut into the same pieces), and the anchors.

Local frame, metres: x along the facade from the bay centre, y up from the top floor's floor level,
z out of the building from the south wall's outer face (the balcony front is z = 1.2).

python -I slice_geo.py <plan.npz> <out.json>
"""
import json
import sys

import numpy as np

W = 6.0
X0, X1 = -3.09, 3.09            # the bay and both party walls (0.18 m, centred on the bay lines)
ZB = -2.4                       # the cut through the flat: the building goes on behind it
ZF = 1.2                        # the balcony front
RAIL_X = -0.62                  # open rail from the west party line to here, solid parapet beyond (measured on the elevation)
PAR_TOP = 0.94                  # solid parapet's top; the handrail runs at 1.10-1.16
KERB_TOP = 0.10
ROOF_Y = (2.62, 2.80)
ROOF_PAR_TOP = 3.52

# name: (material, min, max, cover class, fracture cell size m)
MEMBERS = {
    "floor_slab":   ("concrete", (X0, -0.18, ZB), (X1, 0.0, 0.0), "slab", 0.50),
    "bal_slab":     ("concrete", (X0, -0.15, 0.0), (X1, 0.0, ZF), "thin", 0.38),
    "kerb":         ("concrete", (X0, 0.0, 1.08), (RAIL_X, KERB_TOP, ZF), "thin", 0.30),
    "bal_parapet":  ("concrete", (RAIL_X, 0.0, 1.08), (X1, PAR_TOP, ZF), "thin", 0.30),
    "wall_w":       ("concrete", (X0, 0.0, ZB), (-2.91, ROOF_Y[0], 0.0), "wall", 0.50),
    "wall_e":       ("concrete", (2.91, 0.0, ZB), (X1, ROOF_Y[0], 0.0), "wall", 0.50),
    "south_wall":   ("concrete", (-2.91, 0.0, -0.18), (2.91, ROOF_Y[0], 0.0), "wall", 0.42),
    "roof_slab":    ("concrete", (X0, ROOF_Y[0], ZB), (X1, ROOF_Y[1], ZF), "slab", 0.50),
    "roof_parapet": ("concrete", (X0, ROOF_Y[1], 1.05), (X1, ROOF_PAR_TOP, ZF), "thin", 0.30),
}
# openings through the south wall (x0, y0, x1, y1), measured on the elevation
OPENINGS = {"door": (-2.66, 0.0, 0.74, 1.98), "window": (1.20, 0.94, 2.54, 1.98)}
# which facade face a plan position lies on: the balcony front (z = ZF) or the wall behind it (z = 0)
PITCH = 0.20
D_MESH, D_EDGE, D_CANT = 10.0, 13.0, 13.0
COVER = {"slab": 0.030, "thin": 0.030, "wall": 0.045}


def face_of(x, y):
    """(member, face z) for a place on the south elevation."""
    if y >= ROOF_Y[1]:
        return "roof_parapet", ZF
    if y >= ROOF_Y[0]:
        return "roof_slab", ZF
    if y < 0.0:
        return "bal_slab", ZF
    if x >= RAIL_X and y < PAR_TOP:
        return "bal_parapet", ZF
    if x < RAIL_X and y < KERB_TOP:
        return "kerb", ZF
    return "south_wall", 0.0


def plan_bars(P):
    """The plan's bars as polylines: consecutive segments of one bar on one member are joined."""
    p0, p1 = P["seg_p0"], P["seg_p1"]
    order = np.lexsort((np.where(P["seg_hz"], p0[:, 0], -p0[:, 1]), P["seg_bar"]))
    bars = []
    cur = None
    for i in order:
        mx, my = 0.5 * (p0[i] + p1[i])
        if my < -0.15 or my > ROOF_PAR_TOP or abs(mx) > X1:      # the storey below, the sky, the next bays: not this slice
            cur = None
            continue
        mem, zf = face_of(float(mx), float(my))
        depth = (float(P["seg_cover"][i]) + 0.5 * float(P["seg_dia"][i])) / 1000.0
        a = [float(p0[i, 0]), float(p0[i, 1]), zf - depth]
        b = [float(p1[i, 0]), float(p1[i, 1]), zf - depth]
        if not P["seg_hz"][i] and a[1] < b[1]:
            pass
        key = (int(P["seg_bar"][i]), mem)
        tc, ts = float(P["seg_tau_c"][i]), float(P["seg_tau_s"][i])
        if cur is not None and cur["key"] == key and np.hypot(cur["pts"][-1][0] - a[0], cur["pts"][-1][1] - a[1]) < 0.02:
            cur["pts"].append(b)
            cur["tau_c"].append(tc)
            cur["tau_s"].append(ts)
            cur["cover"].append(1000.0 * depth)
        else:
            cur = {"key": key, "member": mem, "dia": float(P["seg_dia"][i]), "src": "plan", "pts": [a, b],
                   "kind": int(P["seg_kind"][i]), "tau_c": [tc], "tau_s": [ts], "cover": [1000.0 * depth]}
            bars.append(cur)
    for b in bars:
        del b["key"]
    return bars


def _clip(a0, a1, holes):
    """The parts of [a0, a1] outside the holes [(h0, h1), ...]."""
    out = [(a0, a1)]
    for h0, h1 in holes:
        nxt = []
        for s, e in out:
            if h1 <= s or h0 >= e:
                nxt.append((s, e))
                continue
            if h0 - s > 0.25:
                nxt.append((s, h0 - 0.03))
            if e - h1 > 0.25:
                nxt.append((h1 + 0.03, e))
        out = nxt
    return out


def _line(mem, dia, a, b, n_seg=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = n_seg or max(1, int(round(np.linalg.norm(b - a) / 0.2)))
    pts = [list(map(float, a + (b - a) * t)) for t in np.linspace(0, 1, n + 1)]
    return {"member": mem, "dia": dia, "src": "rule", "pts": pts, "kind": 5}


def rule_bars(seed=7):
    """The bars the facade plan does not hold: slab mats, the balcony's cantilever bars, the walls' inner mats."""
    r = np.random.default_rng(seed)
    B = []

    def mat_xz(mem, y, x0, x1, z0, z1, dia_x=D_MESH, dia_z=D_MESH, end=0.04):
        ph = r.uniform(0.25, 0.75, 2) * PITCH
        for z in np.arange(z0 + ph[0], z1 - end, PITCH):                   # bars along x
            B.append(_line(mem, dia_x, (x0 + end, y, z), (x1 - end, y, z)))
        for x in np.arange(x0 + ph[1], x1 - end, PITCH):                   # bars along z, one bar under the others
            B.append(_line(mem, dia_z, (x, y - 0.5 * (dia_x + dia_z) / 1000.0, z0 + end), (x, y - 0.5 * (dia_x + dia_z) / 1000.0, z1 - end)))

    c = COVER["slab"]
    for mem, y0, y1, z1 in (("floor_slab", -0.18, 0.0, 0.0), ("roof_slab", ROOF_Y[0], ROOF_Y[1], ZF)):
        mat_xz(mem, y0 + c + 0.015, X0, X1, ZB, z1)                         # bottom mat
        mat_xz(mem, y1 - c - 0.005, X0, X1, ZB, z1)                         # top mat
    # the balcony: cantilever bars in the top, anchored a metre back into the floor slab, hooked down at the nose
    ph = r.uniform(0.25, 0.75) * PITCH
    yt = -c - 0.5 * D_CANT / 1000.0
    for x in np.arange(X0 + ph, X1 - 0.04, PITCH):
        b = _line("bal_slab", D_CANT, (x, yt, -1.0), (x, yt, ZF - 0.045))
        b["pts"].append([float(x), -0.15 + 0.035, ZF - 0.045])              # the hook
        B.append(b)
    for z in np.arange(0.12, ZF - 0.06, PITCH):
        B.append(_line("bal_slab", D_MESH, (X0 + 0.04, yt - 0.012, z), (X1 - 0.04, yt - 0.012, z)))
    # party walls: a mat near each face
    cw = COVER["wall"]
    for mem, xa, xb in (("wall_w", X0, -2.91), ("wall_e", 2.91, X1)):
        for xf in (xa + cw, xb - cw):
            ph = r.uniform(0.25, 0.75, 2) * PITCH
            for z in np.arange(ZB + ph[0], -0.04, PITCH):                   # verticals
                B.append(_line(mem, D_MESH, (xf, 0.03, z), (xf, ROOF_Y[0] - 0.03, z)))
            for y in np.arange(ph[1], ROOF_Y[0] - 0.04, PITCH):              # horizontals
                B.append(_line(mem, D_MESH, (xf + (0.01 if xf < 0 else -0.01), y, ZB + 0.04), (xf + (0.01 if xf < 0 else -0.01), y, -0.04)))
    # the south wall's inner mat (the plan holds the outer one), clipped at the openings, and a bar round each opening
    zi = -0.18 + cw
    ph = r.uniform(0.25, 0.75, 2) * PITCH
    for x in np.arange(-2.91 + ph[0], 2.91 - 0.04, PITCH):
        holes = [(o[1], o[3]) for o in OPENINGS.values() if o[0] - 0.03 < x < o[2] + 0.03]
        for s, e in _clip(0.03, ROOF_Y[0] - 0.03, holes):
            B.append(_line("south_wall", D_MESH, (x, s, zi), (x, e, zi)))
    for y in np.arange(ph[1], ROOF_Y[0] - 0.04, PITCH):
        holes = [(o[0], o[2]) for o in OPENINGS.values() if o[1] - 0.03 < y < o[3] + 0.03]
        for s, e in _clip(-2.91 + 0.03, 2.91 - 0.03, holes):
            B.append(_line("south_wall", D_MESH, (s, y, zi + 0.01), (e, y, zi + 0.01)))
    for b in B:
        n = len(b["pts"]) - 1
        b["tau_c"], b["tau_s"], b["cover"] = [1e9] * n, [1e9] * n, [1000.0 * c] * n
    return B


def seeds(seed=11):
    """Fracture seeds per member: a jittered grid at the member's cell size, and a coarse set (three cells wide)
    whose nearest point is a piece's cluster. Seeds depend on the member's box only, so the intact, the worn and
    the pre-damaged slice are cut into the same pieces."""
    out = {}
    for k, (name, (mat, lo, hi, cls, cell)) in enumerate(MEMBERS.items()):
        r = np.random.default_rng([seed, k])
        lo_, hi_ = np.asarray(lo, float), np.asarray(hi, float)
        size = hi_ - lo_
        n = np.maximum(1, np.round(size / cell)).astype(int)
        g = np.stack(np.meshgrid(*[(np.arange(m) + 0.5) / m for m in n], indexing="ij"), -1).reshape(-1, 3)
        j = r.uniform(-0.42, 0.42, g.shape) / n
        pts = lo_ + (g + j) * size
        nc = np.maximum(1, np.round(size / (3.0 * cell))).astype(int)
        gc = np.stack(np.meshgrid(*[(np.arange(m) + 0.5) / m for m in nc], indexing="ij"), -1).reshape(-1, 3)
        cpts = lo_ + (gc + r.uniform(-0.3, 0.3, gc.shape) / nc) * size
        cl = np.argmin(((pts[:, None, :] - cpts[None, :, :]) ** 2).sum(-1), 1)
        out[name] = {"pts": np.round(pts, 4).tolist(), "cluster": cl.tolist(), "n_clusters": int(len(cpts))}
    return out


def main(plan, out):
    P = np.load(plan)
    bars = plan_bars(P) + rule_bars()
    S = seeds()
    doc = {
        "version": 1, "units": "m",
        "frame": "x along the facade from the bay centre, y up from the top floor's floor level, z out from the south wall's outer face",
        "plan": {"file": plan.replace("\\", "/"), "corrosion": float(P["meta"][0]), "vacant_years": float(P["meta"][1]),
                 "grid_x0": float(P["grid"][0]), "grid_y0": float(P["grid"][1]), "grid_ppm": float(P["grid"][2])},
        "members": {k: {"material": v[0], "min": v[1], "max": v[2], "cover_class": v[3], "cell": v[4]} for k, v in MEMBERS.items()},
        "openings": {"south_wall": OPENINGS},
        "faces": {"front_z": ZF, "wall_z": 0.0, "carved": ["roof_parapet", "bal_parapet", "kerb", "bal_slab", "south_wall"]},
        "anchor": {"plane": "z", "at": ZB, "note": "pieces touching this cut are held: the building goes on behind it"},
        "density": {"concrete": 2350.0, "steel": 7850.0, "glass": 2500.0},
        # what is fixed into the concrete, as rules (sizes in metres; strengths as a share of the concrete's):
        # a sash in every opening (frame, two sliding panels on their own tracks, a glass pane each, cut into shards),
        # and the balcony's partition boards at the bay lines (a steel angle frame, a thin cement board)
        "fittings": {
            "sash": {"frame_w": 0.04, "frame_d": 0.07, "stile_w": 0.035, "stile_d": 0.028, "track": 0.016, "overlap": 0.02,
                     "glass": 0.005, "shard": 0.28, "strength": 0.12, "glass_strength": 0.004, "broken_share": 0.75},
            "partitions": [{"x": sx * W / 2, "y": [KERB_TOP - 0.02, 1.86], "z": [0.03, 1.06], "frame_w": 0.03, "board": 0.006,
                            "shard": 0.30, "strength": 0.10, "board_strength": 0.006, "broken_share": 0.6} for sx in (-1, 1)],
        },
        "seeds": S, "bars": bars,
    }
    json.dump(doc, open(out, "w", encoding="utf-8"))
    L = lambda b: float(sum(np.linalg.norm(np.subtract(b["pts"][i + 1], b["pts"][i])) for i in range(len(b["pts"]) - 1)))
    V = float(P["meta"][1])
    for src in ("plan", "rule"):
        bb = [b for b in bars if b["src"] == src]
        fallen = sum(sum(1 for t in b["tau_s"] if t <= V) for b in bb)
        print("%s bars: %d, %.0f m, %d segments with the cover fallen" % (src, len(bb), sum(L(b) for b in bb), fallen))
    by = {}
    for b in bars:
        by.setdefault(b["member"], [0, 0.0])
        by[b["member"]][0] += 1
        by[b["member"]][1] += L(b)
    for k, (n, m) in sorted(by.items()):
        print("  %-13s %4d bars %7.1f m   %3d pieces in %d clusters" % (k, n, m, len(S[k]["pts"]) if k in S else 0, S[k]["n_clusters"] if k in S else 0))
    print("pieces:", sum(len(v["pts"]) for v in S.values()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
