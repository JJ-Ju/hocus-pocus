"""slice_wear.py - what makes the slice read as built and used, not as boxes (hython; imported by slice_build.py).

  wear(body, ref, amount)   the cast body's arrises worn round (wider near damage) and chipped in clusters, with
                            the procedural-mesh-damage skill's scripts: cluster_mask.vfl picks hotspots by cause,
                            chip_points_edge.vfl places edge-centred cutters, a Boolean takes them out.
  rail(amount)              the balcony's steel with real sections: tube handrail, flat-bar rails, round-bar
                            balusters with weld collars, posts on base plates; no bar is straight, some are bent.

`amount` is 0 for a new building, about 0.4 for a worn one, 1 for a derelict.
"""
import os

import numpy as np

import hou

SK = os.environ.get("HOCUSPOCUS_REPO", ".") + "/.claude/skills/procedural-mesh-damage/scripts/"
_W = None


def _work():
    global _W
    if _W is None:
        _W = hou.node("/obj").createNode("geo", "wear_work")
    return _W


def sop(ntype, parms, *geos, spare=None):
    """Cook one SOP on frozen geometries; `spare` adds spare parms a VEX snippet reads with ch()."""
    w = _work()
    n = w.createNode(ntype)
    made = [n]
    for i, g in enumerate(geos):
        if g is None:
            continue
        s = w.createNode("stash")
        s.parm("stash").set(g)
        n.setInput(i, s)
        made.append(s)
    if spare:
        ptg = n.parmTemplateGroup()
        for k, v in spare.items():
            if isinstance(v, (tuple, list)):
                ptg.append(hou.FloatParmTemplate(k, k, 3, default_value=tuple(float(x) for x in v)))
            elif isinstance(v, int):
                ptg.append(hou.IntParmTemplate(k, k, 1, default_value=(v,)))
            else:
                ptg.append(hou.FloatParmTemplate(k, k, 1, default_value=(float(v),)))
        n.setParmTemplateGroup(ptg)
    for k, v in parms.items():
        p = n.parm(k) or n.parmTuple(k)
        if p is None:
            raise SystemExit("%s has no parm %s" % (ntype, k))
        p.set(v)
    out = n.geometry().freeze()
    errs = n.errors()
    if errs:
        raise SystemExit("%s failed: %s" % (ntype, errs))
    for m in made:
        m.destroy()
    return out


def vex(code, cls, *geos, spare=None):
    return sop("attribwrangle", {"snippet": code, "class": cls}, *geos, spare=spare)


def box(lo, hi):
    g = hou.Geometry()
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    pts = g.createPoints([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
    for f in ((1, 2, 3, 0), (7, 6, 5, 4), (4, 5, 1, 0), (6, 7, 3, 2), (5, 6, 2, 1), (3, 7, 4, 0)):
        pr = g.createPolygon()
        for i in f:
            pr.addVertex(pts[i])
    return g


CONVEX = r"""
// the convex edges (a half-edge test: an edge-angle group cannot tell convex from concave)
for (int he = 0; he < nvertices(0); he++) {
    if (!hedge_isprimary(0, he)) continue;
    int pa = hedge_prim(0, he), pb = hedge_prim(0, hedge_nextequiv(0, he));
    if (pa == pb || pb < 0) continue;
    vector na = prim_normal(0, pa, {0.5, 0.5, 0}), nb = prim_normal(0, pb, {0.5, 0.5, 0});
    vector ca = prim(0, "P", pa), cb = prim(0, "P", pb);
    if (dot(na, cb - ca) >= 0) continue;
    if (degrees(acos(clamp(dot(na, nb), -1.0, 1.0))) < 30) continue;
    setedgegroup(0, "convex", hedge_srcpoint(0, he), hedge_dstpoint(0, he), 1);
}
"""


def cutters():
    """Eight unit cutters: 0-3 breaks (noisy, feathered or hinged), 4-5 nicks, 6-7 pits."""
    out = hou.Geometry()
    shape = open(SK + "cutter_shape.vfl").read()
    for k in range(8):
        n = 40 if k < 4 else (18 if k < 6 else 14)
        r = np.random.default_rng(100 + k)
        d = r.normal(size=(n, 3))
        d = d / np.linalg.norm(d, axis=1)[:, None] * r.uniform(0.82, 1.0, (n, 1))
        g = hou.Geometry()
        g.createPoints(d.tolist())
        g = sop("shrinkwrap::2.0", {}, g)
        if k < 4:
            g = sop("remesh::2.0", {"targetsize": 0.22}, g)
            g = vex(shape, "point", g, spare={"k": k, "lumps": 0.10, "fine": 0.09, "hinge": 1 if k == 3 else 0})
        out.merge(vex("i@variant = %d;" % k, "primitive", g))
    return out


def wear(ref, amount, seed=3):
    """ref: the clean cast body (closed, low poly). Returns (worn body with prim group `chip`, stats)."""
    R = 0.005 + 0.013 * amount                       # the widest rounding of an arris (m)
    # points along the edges, so the rounding can vary; then the damage field on them
    g = sop("divide", {"convex": 0, "usemaxsides": 0, "brick": 1, "size": (0.12, 0.12, 0.12), "offset": (0.031, 0.017, 0.023)}, ref)
    mask_parms = {"hotspots": 0, "hotspots_per_m": 0.12 + 0.72 * amount, "r_min": 0.15, "r_max": 0.75, "size_bias": 1.5, "s_min": 0.45,
                  "separation": 0.9, "core": 0.25, "warp": 0.35, "breakup": 0.6, "breakup_freq": 7.0, "background": 0.12,
                  "ground_y": 0.0, "ground_boost": 1.0, "contact_lo": 0.3, "contact_hi": 1.2, "contact_boost": 2.0, "high_fade": 0.45,
                  "top_boost": 0.8, "corner_boost": 3.0, "corner_radius": 0.25, "face_weight": 0.05, "min_angle": 30.0,
                  "cand_spacing": 0.05, "seam_axis": (1.0, 0.0, 0.0), "seam_margin": 0.06, "halo": 1.5, "seed": seed}
    g = vex(open(SK + "cluster_mask.vfl").read(), "detail", g, ref, spare=mask_parms)
    n_hot = len(g.attribValue("hs_r")) if g.findGlobalAttrib("hs_r") else 0
    g = vex("f@bevel_scale = lerp(0.3, 1.0, pow(f@damage_halo, 1.2));", "point", g)
    g = vex(CONVEX, "detail", g)
    g = sop("polybevel::3.0", {"group": "convex", "grouptype": "edges", "offset": R, "divisions": 2 if amount < 0.2 else 3,
                               "useoffsetscale": "byattrib", "pointscaleattr": "bevel_scale"}, g)
    g = sop("divide", {"convex": 1, "usemaxsides": 1, "numsides": 4}, g)
    stats = {"hotspots": n_hot, "rounding_mm": round(1000 * R, 1), "cutters": 0}
    if amount <= 0.05:
        return g, stats
    chip_parms = {"spacing": 0.05, "min_angle": 30.0, "keep_gamma": 1.6, "size_min": 0.008, "size_max": 0.03 + 0.05 * amount,
                  "size_bias": 4.0, "size_bias_hot": 1.2, "size_floor": 0.35, "elong": 2.5, "break_thresh": 0.6,
                  "w_top": 1.0, "w_wind": 0.8, "w_vert": 0.5, "w_bottom": 0.3, "w_bottom_contact": 0.9, "w_other": 0.5,
                  "contact_hi": 1.0, "weather": 0.15 + 0.3 * amount, "weather_freq": 2.5, "dl_min": 2.2, "dl_max": 3.5,
                  "shell_min": 2.0, "shell_max": 3.0, "coff_min": 0.2, "coff_max": 0.5, "major_p": 0.8, "impact_dir": (0.3, 0.0, 1.0),
                  "corner_size": 0.7, "corner_keep": 1.5, "corner_radius": 0.25, "big_size": 0.035,
                  "run_s_min": 0.45, "run_min": 0.2, "run_max": 0.6, "bite_min": 0.004, "bite_max": 0.015, "bite_alpha": 1.5,
                  "run_step": 0.7, "run_big_p": 0.5, "runs_per_edge": 2, "p_shell": 0.1 + 0.25 * amount, "p_wedge": 0.25 + 0.35 * amount,
                  "anchor_s_min": 0.75, "anchor_size": 0.35, "anchor_max": 0.06 + 0.09 * amount, "anchor_elong": 1.8,
                  "shell_depth_max": 0.025 + 0.035 * amount, "sat_size": 0.45, "wedge_radius": 0.15, "wedge_min": 0.03, "wedge_max": 0.04 + 0.05 * amount,
                  "pit_spacing": 0.08, "pit_keep": 0.25, "pit_fall": 0.15, "pit_frac": 0.3, "pit_ref": 0.03, "pit_min": 0.004, "pit_flat": 0.35,
                  "ground_y": 0.0, "seam_axis": (1.0, 0.0, 0.0), "seam_margin": 0.06, "seed": seed}
    pts = vex(open(SK + "chip_points_edge.vfl").read(), "detail", ref, g, spare=chip_parms)
    pts = sop("add", {"keep": 1}, pts)                # the points only
    stats["cutters"] = len(pts.points())
    if not len(pts.points()):
        return g, stats
    kinds = np.array(pts.pointIntAttribValues("kind"))
    stats["by_kind"] = {str(k): int((kinds == k).sum()) for k in sorted(set(kinds.tolist()))}
    cut = sop("copytopoints::2.0", {"pack": 0, "useidattrib": 1, "idattrib": "variant"}, cutters(), pts)
    out = sop("boolean::2.0", {"booleanop": 2, "outputprimgroups": 1, "usebinsidea": 1, "binsidea": "chip"}, g, cut)
    stats["chip_polys"] = len(out.findPrimGroup("chip").prims()) if out.findPrimGroup("chip") else 0
    for a in ("damage_mask", "damage_hot", "damage_halo", "bevel_scale"):
        at = out.findPointAttrib(a)
        if at:
            at.destroy()
    return out, stats


# ---- the balcony's steel ------------------------------------------------------------------------------------------
DEFORM = r"""
// no bar is straight: each part bows between its ends (v@bow, a tent with its peak at f@kt when f@kink), the
// handrail has dents, and a knock has pushed part of the panel out
vector a = v@ax_a, b = v@ax_b;
float L2 = max(length2(b - a), 1e-8);
float t = clamp(dot(@P - a, b - a) / L2, 0.0, 1.0);
float prof = f@kink > 0.5 ? max(0.0, 1.0 - abs(t - f@kt) / max(f@kt, 1.0 - f@kt)) : sin(M_PI * t);
if (f@kink > 0.5) prof = pow(prof, 1.6);
@P += v@bow * prof;
"""


def rail(SRC, amount, seed=17):
    r = np.random.default_rng(seed)
    Z = 1.14
    parts = []                                   # (piece, geometry)

    def attrs(g, a, b, bow=(0, 0, 0), kink=0.0, kt=0.5):
        for nm, d in (("ax_a", (0.0, 0.0, 0.0)), ("ax_b", (0.0, 0.0, 0.0)), ("bow", (0.0, 0.0, 0.0)), ("kink", 0.0), ("kt", 0.5)):
            if not g.findPointAttrib(nm):
                g.addAttrib(hou.attribType.Point, nm, d)
        n = len(g.points())
        g.setPointFloatAttribValues("ax_a", list(map(float, a)) * n)
        g.setPointFloatAttribValues("ax_b", list(map(float, b)) * n)
        g.setPointFloatAttribValues("bow", list(map(float, bow)) * n)
        g.setPointFloatAttribValues("kink", [float(kink)] * n)
        g.setPointFloatAttribValues("kt", [float(kt)] * n)
        return g

    def bowvec(length, axis):
        """Fabrication and age: a bar is out of line by a share of its length."""
        amp = length * (0.0008 + 0.0025 * amount) * r.uniform(0.3, 1.0)
        d = r.normal(size=3)
        d[axis] = 0.0
        return d / max(np.linalg.norm(d), 1e-9) * amp

    def tube(a, b, rad, cols, bow=None, kink=0.0, kt=0.5, caps=True):
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = np.linalg.norm(b - a)
        n = max(2, int(np.ceil(L / 0.045)))
        g = hou.Geometry()
        pts = g.createPoints([list(map(float, a + (b - a) * t)) for t in np.linspace(0, 1, n + 1)])
        pl = g.createPolygon(is_closed=False)
        for p in pts:
            pl.addVertex(p)
        g = sop("sweep::2.0", {"surfaceshape": 1, "radius": rad, "cols": cols, "endcaptype": 1 if caps else 0}, g)
        axis = int(np.argmax(np.abs(b - a)))
        return attrs(g, a, b, bowvec(L, axis) if bow is None else bow, kink, kt)

    def bar(lo, hi, axis, bevel=0.0012, bow=None):
        """A flat or square bar as a box cut along its length, its arrises eased."""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float)
        g = box(lo, hi)
        if bevel > 0:
            g = sop("polybevel::3.0", {"offset": bevel, "divisions": 1}, g)
        size = [1.0, 1.0, 1.0]
        size[axis] = 0.05
        g = sop("divide", {"convex": 0, "usemaxsides": 0, "brick": 1, "size": tuple(size), "offset": (0.013, 0.013, 0.013)}, g)
        a, b = 0.5 * (lo + hi), 0.5 * (lo + hi)
        a[axis], b[axis] = lo[axis], hi[axis]
        return attrs(g, a, b, bowvec(hi[axis] - lo[axis], axis) if bow is None else bow)

    def collar(c, rad, h):
        """A weld bead round a bar's end: a low ring."""
        g = sop("torus", {"type": "poly", "orient": "y", "radx": rad, "rady": h, "rows": 10, "cols": 5, "t": tuple(map(float, c))}, )
        return attrs(g, c, c)

    def plate(c, s, t):
        g = bar((c[0] - s / 2, c[1], c[2] - s / 2), (c[0] + s / 2, c[1] + t, c[2] + s / 2), 1, bevel=0.001, bow=(0, 0, 0))
        for dx, dz in ((-0.32, -0.32), (0.32, 0.32), (-0.32, 0.32), (0.32, -0.32))[:2 if s < 0.07 else 4]:
            g.merge(attrs(sop("tube", {"type": "poly", "cap": 1, "rad": (0.006, 0.006), "height": 0.006, "cols": 6,
                                       "t": (c[0] + dx * s, c[1] + t + 0.003, c[2] + dz * s)}), c, c))
        return g

    kerb_top = 0.10
    panels = ((-2.985, -1.80), (-1.80, -0.645))
    post_x = sorted({panels[0][0] + 0.016, panels[0][1], panels[1][1] - 0.016})
    bent = set()
    n_bent = int(round(amount * 3))
    for k, (xa, xb) in enumerate(panels):
        g = hou.Geometry()
        px = [x for x in post_x if xa - 0.02 <= x <= xb + 0.02] if k == 0 else [post_x[-1]]
        for x in px:                                                       # posts: 32 mm square, on a plate
            g.merge(bar((x - 0.016, kerb_top, Z - 0.016), (x + 0.016, 1.086, Z + 0.016), 1, bevel=0.002))
            g.merge(plate((x, kerb_top, Z), 0.075, 0.005))
        g.merge(bar((xa + 0.02, 0.165, Z - 0.016), (xb - 0.02, 0.171, Z + 0.016), 0))        # bottom flat 32 x 6
        g.merge(bar((xa + 0.02, 1.038, Z - 0.016), (xb - 0.02, 1.044, Z + 0.016), 0))        # top flat under the handrail
        n = int(round((xb - xa - 0.064) / 0.11))
        for i in range(1, n):
            x = xa + 0.032 + (xb - xa - 0.064) * i / n + r.uniform(-0.002, 0.002)     # set out by eye, welded
            kink, kt, bow = 0.0, 0.5, None
            if len(bent) < n_bent and r.uniform() < 0.12 * amount + 0.02:
                bent.add((k, i))
                kink, kt = 1.0, r.uniform(0.3, 0.7)
                bow = np.array([r.uniform(-0.3, 0.3), 0.0, r.choice([-1.0, 1.0])]) * r.uniform(0.012, 0.045) * amount
            g.merge(tube((x, 0.171, Z), (x, 1.038, Z), 0.0065, 10, bow=bow, kink=kink, kt=kt, caps=False))
            for y in (0.173, 1.036):
                g.merge(collar((x, y, Z), 0.0075, 0.0025))
        parts.append(("rail_%d" % k, g))
    # the handrail: a 38 mm tube over the panels and on over the solid parapet, on short posts there
    hy = 1.105
    for k, (xa, xb) in enumerate(((panels[0][0] - 0.01, panels[0][1]), (panels[0][1], panels[1][1]), (panels[1][1], 3.06))):
        g = tube((xa, hy, Z), (xb, hy, Z), 0.019, 14, bow=(0.0, -(xb - xa) * (0.0006 + 0.002 * amount) * r.uniform(0.4, 1.0), 0.0), caps=(k != 1))
        if k == 2:
            g2 = hou.Geometry()
            g2.merge(g)
            for x in (-0.5, 0.7, 1.9, 2.95):
                g2.merge(tube((x, 0.94, Z), (x, hy - 0.017, Z), 0.0095, 10, caps=False))
                g2.merge(attrs(sop("tube", {"type": "poly", "cap": 1, "rad": (0.03, 0.03), "height": 0.005, "cols": 16, "t": (x, 0.9425, Z)}), (x, 0.94, Z), (x, 0.94, Z)))
                g2.merge(collar((x, 0.946, Z), 0.011, 0.003))
            parts.append(("rail_2", g2))
        else:
            parts[k] = (parts[k][0], _merged(parts[k][1], g))
    out = hou.Geometry()
    dents = [(r.uniform(-2.8, 2.9), r.uniform(0.02, 0.06), r.uniform(0.004, 0.011) * amount) for _ in range(int(round(1 + 2 * amount)) if amount > 0.05 else 0)]
    push = (r.uniform(-2.6, -1.0), 0.02 + 0.03 * r.uniform()) if amount > 0.7 else None
    for name, g in parts:
        g = vex(DEFORM, "point", g)
        code = ""
        for (dx, dr, dd) in dents:                                          # a dent in the handrail: pushed down and in
            code += "if (@P.y > %f) @P += set(0, -%f, -%f) * exp(-pow((@P.x - (%f)) / %f, 2));\n" % (hy - 0.03, dd, 0.5 * dd, dx, dr)
        if push:                                                            # a knock: the panel leans out, most at the top
            code += "@P.z += %f * exp(-pow((@P.x - (%f)) / 0.45, 2)) * smooth(%f, 1.1, @P.y);\n" % (push[1], push[0], kerb_top)
        if code:
            g = vex(code, "point", g)
        for a in ("ax_a", "ax_b", "bow", "kink", "kt"):
            g.findPointAttrib(a).destroy()
        out.merge(vex('s@name = "%s"; s@member = "rail"; s@mat = "steel"; s@face = "steel"; i@cluster = -1;' % name, "primitive", g))
    return out, {"bent_balusters": len(bent), "dents": len(dents), "pushed": bool(push)}


def _merged(a, b):
    g = hou.Geometry()
    g.merge(a)
    g.merge(b)
    return g
