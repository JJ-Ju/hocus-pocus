"""slice_build.py - build one variant of the slice in Houdini (hython, headless) from slice_src.json.

  intact    the solids cut into their pieces, bars inside
  damaged   the same pieces after the plan's fallen cover is carved out (bars exposed) and the pieces the
            rule takes are gone (bars left standing, bent)
Every variant uses the same fracture seeds, so a piece keeps its name across variants.

hython slice_build.py <slice_src.json> <intact|damaged> <out_dir> [--only member,member] [--no-detail]

Output: <out_dir>/<variant>.bgeo.sc (polygons; prim attrs name, member, mat, face, cluster, anchored, Cd;
point attr rust on bars; vertex uv), <variant>.json (counts, volumes, masses), <variant>.hiplc.
"""
import json
import os
import sys
import time

import numpy as np

import hou

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slice_wear as sw  # noqa: E402

T0 = time.time()
PLAIN = "--plain" in sys.argv
BOOL_SUB = 2          # boolean::2.0 booleanop: union, intersect, subtract, shatter, ...
REMOVE_FRAC = 0.55    # a thin member's piece goes when this share of its front has shed its cover ...
ARRIS_M = 0.06        # ... and it reaches a free arris (a parapet's top, the slab's nose) within this
DETAIL_M = 0.05       # broken faces: detail size (at 7 cm the seams showed on the flat faces)
BRICK_M = 0.06        # the solids' faces are cut on this grid before the fracture (the cuts' wander is sampled on it)
WARP = "(vector(noise(@P * 2.6 + {11.3, 3.7, 7.1})) - 0.5) * 0.42 + (vector(noise(@P * 9.0 + {5.2, 17.9, 2.4})) - 0.5) * 0.12"
MIN_VOL = 3.0e-5      # pieces smaller than this (30 cm3) are dropped: slivers left by the carve
AGE_FULL_Y = 12.0     # a face open this many vacant years carries its full growth and dirt
C_FACE = {"outer": (0.62, 0.61, 0.57), "broken": (0.47, 0.455, 0.43), "spall": (0.33, 0.27, 0.22)}
C_BAR = ((0.20, 0.20, 0.21), (0.20, 0.085, 0.045))      # a bar in sound concrete, a bar in the air


def log(*a):
    print("[%6.1fs]" % (time.time() - T0), *a, flush=True)


# ---- nodes as functions ------------------------------------------------------------------------------------------
_WORK = None


def run(ntype, parms, *geos, keep=False):
    """Cook one SOP on frozen geometries (stashed), return its frozen output."""
    global _WORK
    if _WORK is None:
        _WORK = hou.node("/obj").createNode("geo", "work")
    made = []
    n = _WORK.createNode(ntype)
    made.append(n)
    for i, g in enumerate(geos):
        if g is None:
            continue
        s = _WORK.createNode("stash")
        s.parm("stash").set(g)
        n.setInput(i, s)
        made.append(s)
    for k, v in parms.items():
        p = n.parm(k) or n.parmTuple(k)
        if p is None:
            raise SystemExit("%s has no parm %s" % (ntype, k))
        p.set(v)
    out = n.geometry().freeze()
    errs = n.errors()
    if errs:
        raise SystemExit("%s failed: %s" % (ntype, errs))
    if not keep:
        for m in made:
            m.destroy()
    return out


def wrangle(geo, code, cls="primitive", group="", second=None):
    return run("attribwrangle", {"snippet": code, "class": cls, "group": group}, geo, second)


# ---- geometry from arrays ----------------------------------------------------------------------------------------
def box(lo, hi):
    g = hou.Geometry()
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    pts = g.createPoints(P)
    for f in ((1, 2, 3, 0), (7, 6, 5, 4), (4, 5, 1, 0), (6, 7, 3, 2), (5, 6, 2, 1), (3, 7, 4, 0)):   # outward
        pr = g.createPolygon()
        for i in f:
            pr.addVertex(pts[i])
    return g


def cutter(P, lo, hi, zf, step=1, front=0.02, back=0.008):
    """The fallen cover over a member's facade rectangle as a closed solid in front of and into the face: the
    Boolean subtracts it. Grid at `step` plan pixels. None if nothing has fallen there."""
    gx0, gy0, ppm = (float(v) for v in P["grid"])
    dep, brk = P["dep"], P["brk"]
    H, W = dep.shape
    j0, j1 = int(np.floor((lo[0] - 0.03 - gx0) * ppm)), int(np.ceil((hi[0] + 0.03 - gx0) * ppm))
    i0, i1 = int(np.floor((gy0 - hi[1] - 0.03) * ppm)), int(np.ceil((gy0 - lo[1] + 0.03) * ppm))
    j0, j1, i0, i1 = max(j0, 0), min(j1, W), max(i0, 0), min(i1, H)
    if not (brk[i0:i1, j0:j1] >= 0.5).any():
        return None
    k1 = np.array([1.0, 4.0, 6.0, 4.0, 1.0]) / 16.0          # the outline: a smooth contour of the coverage, not pixel steps

    def blur(a):
        a = np.pad(a.astype(np.float64), 2, mode="edge")
        a = sum(k1[i] * a[i:a.shape[0] - 4 + i, :] for i in range(5))
        return sum(k1[i] * a[:, i:a.shape[1] - 4 + i] for i in range(5))

    cov = blur(brk[i0:i1, j0:j1])[::step, ::step]
    dmax = np.maximum(dep[i0:i1, j0:j1].astype(np.float64), 0.0)
    d = np.where(brk[i0:i1, j0:j1] >= 0.5, dmax, 0.0)
    wsum = np.maximum(blur((brk[i0:i1, j0:j1] >= 0.5).astype(np.float64)), 1e-6)
    d = (blur(d) / wsum)[::step, ::step]                       # the floor's depth carried out to the rim
    d = np.where(brk[i0:i1:step, j0:j1:step] >= 0.5, dmax[::step, ::step], d)
    n, m = d.shape
    xs = gx0 + (j0 + (np.arange(m) + 0.5) * step) / ppm
    ys = gy0 - (i0 + (np.arange(n) + 0.5) * step) / ppm
    # the plan stops at the member's last pixel row: carry the break out through the arris it reaches
    xs[0], xs[-1] = min(xs[0], lo[0] - 0.03), max(xs[-1], hi[0] + 0.03)
    ys[0], ys[-1] = max(ys[0], hi[1] + 0.03), min(ys[-1], lo[1] - 0.03)
    sm = np.clip((cov - 0.2) / 0.6, 0.0, 1.0)
    sm = sm * sm * (3.0 - 2.0 * sm)
    z = zf + back - sm * (back + np.maximum(d, 0.006))         # where nothing fell the cutter stays off the face
    X, Y = np.meshgrid(xs, ys)
    g = hou.Geometry()
    g.createPoints(np.stack([X.ravel(), Y.ravel(), z.ravel()], 1).tolist())
    idx = np.arange(n * m).reshape(n, m)
    q = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)   # faces into the wall
    g.createPolygons(tuple(map(tuple, q.tolist())))
    ring = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
    rp = np.stack([X.ravel()[ring], Y.ravel()[ring], np.full(ring.size, zf + front)], 1)
    base = n * m
    g.createPoints(rp.tolist())
    k = ring.size
    rim = [(int(ring[a]), int(ring[(a + 1) % k]), base + (a + 1) % k, base + a) for a in range(k)]
    g.createPolygons(tuple(rim))
    g.createPolygons((tuple(base + a for a in range(k)),))
    return g


def front_frac(P, x0, x1, y0, y1):
    """The share of a facade rectangle whose cover has fallen."""
    gx0, gy0, ppm = (float(v) for v in P["grid"])
    H, W = P["brk"].shape
    j0, j1 = int((x0 - gx0) * ppm), int(np.ceil((x1 - gx0) * ppm))
    i0, i1 = int((gy0 - y1) * ppm), int(np.ceil((gy0 - y0) * ppm))
    a = P["brk"][max(i0, 0):min(i1, H), max(j0, 0):min(j1, W)]
    return float((a >= 0.5).mean()) if a.size else 0.0


PATCH = r"""
if (!inprimgroup(0, "patch", @primnum)) return;
int vs[] = primvertices(0, @primnum);
foreach (int v; vs) {
    int prs[] = pointprims(0, vertexpoint(0, v));
    foreach (int q; prs) {
        if (inprimgroup(0, "patch", q)) continue;
        i@seed = prim(0, "seed", q);
        setprimgroup(0, "inside", @primnum, 1);
        return;
    }
}
"""

VOL = r"""
// signed volume under each polygon (fan about its first point); summed per piece in Python
int v[] = primvertices(0, @primnum);
vector p0 = point(0, "P", vertexpoint(0, v[0]));
float s = 0; vector m = 0;
for (int i = 1; i < len(v) - 1; i++)
{
    vector a = point(0, "P", vertexpoint(0, v[i])), b = point(0, "P", vertexpoint(0, v[i + 1]));
    float t = dot(p0, cross(a, b)) / 6.0;
    s += t;
    m += t * (p0 + a + b) / 4.0;
}
f@vol = -s;                                    // Houdini winds a face clockwise seen from outside
v@volc = -m;
"""
AGE = r"""
// Faces broken long ago are not fresh concrete. Point colour carries three amounts for the engine's material:
// red = growth (algae, moss: where water sits, on ledges and low in a hollow), green = rust stain (round a bared
// bar and run down the face below it), blue = dirt and greying. All three grow with the years the face has
// stood open (point attribute expo, from the plan). Input 1: points along the bared bars.
int old = 0; vector n = 0;
foreach (int pr; pointprims(0, @ptnum)) {
    string f = prim(0, "face", pr);
    if (f == "spall" || f == "scar") { old = 1; n += prim_normal(0, pr, 0.5, 0.5); }
}
if (!old) { v@Cd = 0; return; }
n = normalize(n);
float age = clamp(f@expo / AGE_FULL, 0.0, 1.0);
float up = clamp(n.y, 0.0, 1.0);
float g1 = noise(@P * 7.0 + {3.1, 7.7, 1.3}), g2 = noise(@P * 1.8 + {8.2, 0.4, 5.5});
float growth = age * clamp(0.10 + 1.15 * up + 1.1 * (g2 - 0.5) + 0.5 * (g1 - 0.5), 0.0, 1.0);
float rust = 0;
foreach (int q; pcfind(1, "P", @P, 0.5, 80)) {
    vector b = point(1, "P", q);
    float d = distance(b, @P);
    rust = max(rust, 1.0 - d / 0.04);
    float dy = b.y - @P.y;
    if (dy > 0) rust = max(rust, 0.8 * (1.0 - dy / 0.32) * clamp(1.0 - length(set(b.x - @P.x, 0, b.z - @P.z)) / 0.03, 0.0, 1.0));
}
rust = clamp(rust, 0.0, 1.0) * clamp(0.25 + 1.5 * age, 0.0, 1.0);
float dirt = clamp(age * (0.75 + 0.7 * (noise(@P * 3.3 + {9.0, 2.0, 5.0}) - 0.5)) + 0.25 * age * (1.0 - up), 0.0, 1.0);
v@Cd = set(growth, rust, dirt);
"""
FRONT = r"""
// the faces the south elevation's texture is drawn for: the balcony front (z = 1.2) and the wall seen above and
// beside the solid parapet (z = 0); x0, y top, width, height of the texture's window in metres
if (s@face == "outer") {
    vector n = prim_normal(0, @primnum, 0.5, 0.5);
    vector c = v@P;
    if (n.z > 0.35 && (abs(c.z - 1.2) < 0.03 || (abs(c.z) < 0.03 && (c.y >= 0.94 || c.x < -0.62)))) s@face = "front";
    else if (n.y > 0.7 && (abs(c.y) < 0.03 || abs(c.y - 2.80) < 0.03)) s@face = "floor";     // trowelled slab tops: bare concrete
}
"""
UV = r"""
// the elevation texture's window on the front faces; elsewhere metres on the face's own two axes
vector n = abs(prim_normal(0, @primnum, 0.5, 0.5));
vector p = @P;
string face = prim(0, "face", @primnum);
// uv: metres on the face's own two axes, for the tiling sets; uv2: the facade texture's window on the front faces
v@uv2 = face == "front" ? set((p.x + 3.12) / 6.24, (p.y - (3.70 - 3.94)) / 3.94, 0) : set(0, 0, 0);
if (n.z >= n.x && n.z >= n.y) v@uv = set(p.x, p.y, 0);
else if (n.x >= n.y) v@uv = set(p.z, p.y, 0);
else v@uv = set(p.x, p.z, 0);
"""


def build_member(name, M, SRC, P, variant, detail):
    g = box(M["min"], M["max"])
    for o in SRC["openings"].get(name, {}).values():
        hole = box((o[0], o[1], M["min"][2] - 0.05), (o[2], o[3], M["max"][2] + 0.05))
        g = run("boolean::2.0", {"booleanop": BOOL_SUB}, g, hole)
    carved = 0
    if variant != "intact" and name in SRC["faces"]["carved"]:
        zf = SRC["faces"]["wall_z"] if name == "south_wall" else SRC["faces"]["front_z"]
        c = cutter(P, M["min"], M["max"], zf)
        if c is not None:
            g = run("boolean::2.0", {"booleanop": BOOL_SUB, "outputprimgroups": 1, "usebinsidea": 1, "binsidea": "spall"}, g, c)
            carved = len(g.findPrimGroup("spall").prims()) if g.findPrimGroup("spall") else 0
    return g, carved


def fracture_all(solids, SRC, detail):
    """The bay is one cast body: the members are joined and cut by all their seeds at once, so a piece near a joint
    takes concrete from both members. (Cut member by member, no piece crossed a joint, and in Unreal the links
    between pieces did not cross one either: every member fell on its own.) Returns the pieces with the prim
    attribute gseed, an index into the seeds of all members in order."""
    g = hou.Geometry()
    for sg in solids:
        g.merge(sg)
    g = run("boolean::2.0", {"booleanop": 0}, g)                 # union of the members
    allpts = []
    for name in SRC["members"]:
        allpts += SRC["seeds"][name]["pts"]
    pts = hou.Geometry()
    pts.createPoints(allpts)
    # concrete does not break along planes: the solid is cut on a grid, bent by a noise, split by the cells' planes
    # and bent back, so each cut wanders (the same noise for every variant: a piece keeps its shape)
    if PLAIN:                                                  # a test: straight cuts, convex pieces
        f = run("voronoifracture", {"outputcellptattrib": 1, "cellptattrib": "gseed"}, g, pts)
    else:
        g = run("divide", {"convex": 0, "usemaxsides": 0, "brick": 1, "size": (BRICK_M, BRICK_M, BRICK_M), "offset": (0.013, 0.007, 0.011)}, g)
        g = wrangle(g, "v@rest = @P; @P += " + WARP + ";", cls="point")
        pts = wrangle(pts, "@P += " + WARP + ";", cls="point")
        f = run("voronoifracture", {"outputcellptattrib": 1, "cellptattrib": "gseed"}, g, pts)
        f = wrangle(f, "@P = v@rest;", cls="point")
        f.findPointAttrib("rest").destroy()
    if detail:
        f = run("rbdinteriordetail", {"detailsize": DETAIL_M, "noiseamp": 0.018, "noisefreq1": 7.0, "noisefreq2": 7.0, "noisefreq3": 7.0,
                                      "oct": 5.0, "rough": 0.6, "clampdepthpercentage": 0.6}, f)
    return f


def finish_member(name, f, SRC, P, variant, cl_base):
    """Names, clusters, faces; the pieces the rule takes; volumes. Returns (geometry, table, removed seeds)."""
    M, S = SRC["members"][name], SRC["seeds"][name]
    # the fracture now and then leaves a piece without one of its cut faces (seen at a seed inside the door
    # opening); close it, and give the new face its neighbours' piece
    n0 = len(f.prims())
    f = run("polyfill", {"fillmode": 1, "patchgrouptoggle": 1, "patchgroup": "patch"}, f)
    if len(f.prims()) > n0:
        print("  %s: %d faces added to close open pieces" % (name, len(f.prims()) - n0))
        f = wrangle(f, PATCH)
    f = wrangle(f, VOL)
    seed = np.array(f.primIntAttribValues("seed"))
    vol = np.array(f.primFloatAttribValues("vol"))
    volc = np.array(f.primFloatAttribValues("volc")).reshape(-1, 3)
    Pp = np.array(f.pointFloatAttribValues("P")).reshape(-1, 3)
    # piece boxes
    pv = {}
    for pr in f.prims():
        s = int(seed[pr.number()])
        pv.setdefault(s, []).extend(v.point().number() for v in pr.vertices())
    table, gone, flipped = {}, set(), set()
    thin = M["cover_class"] == "thin" and name in SRC["faces"]["carved"]
    for s, ids in pv.items():
        q = Pp[np.unique(ids)]
        lo, hi = q.min(0), q.max(0)
        v = float(vol[seed == s].sum())
        if v <= -MIN_VOL:                # the fracture now and then returns a piece wound inside out (a seed in an opening)
            flipped.add(s)
            v = -v
        fr = front_frac(P, lo[0], hi[0], lo[1], hi[1]) if thin and hi[2] > SRC["faces"]["front_z"] - 0.06 else 0.0
        arris = thin and (hi[1] > M["max"][1] - ARRIS_M or (name == "bal_slab" and hi[2] > M["max"][2] - 0.25))
        take = variant != "intact" and thin and arris and fr >= REMOVE_FRAC
        # how much of its strength the piece keeps: cover cracked along its bars, cover fallen (the bar's section going)
        faced = variant != "intact" and name in SRC["faces"]["carved"] and hi[2] > zface(SRC, name) - 0.06
        ck = crack_frac(P, lo[0], hi[0], lo[1], hi[1]) if faced else 0.0
        fb = front_frac(P, lo[0], hi[0], lo[1], hi[1]) if faced else 0.0
        strength = float(np.clip(1.0 - 0.45 * min(1.0, 2.0 * ck) - 0.45 * min(1.0, 2.5 * fb), 0.3, 1.0))
        if v < MIN_VOL or take:
            gone.add(s)
            if not take and (hi - lo).max() > 0.08:
                print("  dropped as a sliver but large: %s_%03d vol %.6f box %s %s" % (name, s, v, np.round(lo, 2), np.round(hi, 2)))
            if take:
                table["%s_%03d" % (name, s)] = {"removed": True, "front_fallen": round(fr, 2)}
            continue
        table["%s_%03d" % (name, s)] = {"member": name, "cluster": cl_base + S["cluster"][s], "volume": round(v, 5),
                                        "mass": round(v * SRC["density"]["concrete"], 2), "centre": [round(float(c), 3) for c in 0.5 * (lo + hi)],
                                        "com": [round(float(c), 4) for c in volc[seed == s].sum(0) / (vol[seed == s].sum() or 1.0)],
                                        "strength": round(strength, 3),
                                        "anchored": bool(lo[2] < SRC["anchor"]["at"] + 2e-3), "front_fallen": round(fr, 2)}
    took = sorted(s for s in gone if table.get("%s_%03d" % (name, s), {}).get("removed"))
    bites = wrangle(f, "int t[] = {%s}; if (find(t, i@seed) < 0) removeprim(0, @primnum, 1);" % ",".join(map(str, took))) if took else None
    code = """
int gone[] = {%s};
if (find(gone, i@seed) >= 0) { removeprim(0, @primnum, 1); return; }
int cl[] = {%s};
s@name = sprintf("%s_%%03d", i@seed);
s@member = "%s";
s@mat = "concrete";
i@cluster = %d + cl[i@seed];
s@face = (inprimgroup(0, "spall", @primnum) || i@ischip) ? "spall" : (inprimgroup(0, "inside", @primnum) ? "broken" : "outer");
""" % (",".join(map(str, sorted(gone))) or "-1", ",".join(map(str, S["cluster"])), name, name, cl_base)
    if flipped:
        print("  wound inside out, turned: %s" % ", ".join("%s_%03d" % (name, s) for s in sorted(flipped)))
        f = run("reverse", {"group": " ".join("@seed=%d" % s for s in sorted(flipped))}, f)
    f = wrangle(f, code)
    return f, table, gone, bites


def zface(SRC, name):
    return SRC["faces"]["wall_z"] if name == "south_wall" else SRC["faces"]["front_z"]


def crack_frac(P, x0, x1, y0, y1):
    """The share of a facade rectangle whose cover is cracked along a bar."""
    gx0, gy0, ppm = (float(v) for v in P["grid"])
    H, W = P["crk_w"].shape
    j0, j1 = int((x0 - gx0) * ppm), int(np.ceil((x1 - gx0) * ppm))
    i0, i1 = int((gy0 - y1) * ppm), int(np.ceil((gy0 - y0) * ppm))
    a = P["crk_w"][max(i0, 0):min(i1, H), max(j0, 0):min(j1, W)]
    if not a.size:
        return 0.0
    w = 0.03 * ppm                       # a crack shadows the cover 3 cm each side of it
    return float(min(1.0, (a > 0.05).mean() * w))


def sample(P, key, x, y, fill=None):
    """A plan map at slice positions (nearest pixel); outside the grid: 0."""
    gx0, gy0, ppm = (float(v) for v in P["grid"])
    a = P[key] if fill is None else fill
    H, W = a.shape
    j = np.floor((np.asarray(x) - gx0) * ppm).astype(int)
    i = np.floor((gy0 - np.asarray(y)) * ppm).astype(int)
    ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
    out = np.zeros(np.shape(x), np.float64)
    out[ok] = a[i[ok], j[ok]]
    return out


def expo_filled(P, V):
    """Years open, carried outwards from the breaks so a face beside or behind a break has its neighbour's."""
    e = np.array(P["expo"], np.float32) if "expo" in P.files else np.where(P["brk"] >= 0.5, max(V, 0.0), 0.0).astype(np.float32)
    for _ in range(60):                  # 60 pixels: 0.3 m
        z = e <= 0
        if not z.any():
            break
        m = e.copy()
        m[1:, :] = np.maximum(m[1:, :], e[:-1, :])
        m[:-1, :] = np.maximum(m[:-1, :], e[1:, :])
        m[:, 1:] = np.maximum(m[:, 1:], e[:, :-1])
        m[:, :-1] = np.maximum(m[:, :-1], e[:, 1:])
        e = np.where(z, m, e)
    return e


PLAN = None        # the plan's maps, for the bars
BARED = None       # points along the bared bars (for the rust on old faces)


def bars_geo(SRC, removed, V, owners):
    """Every bar as a polyline with a radius per point; where its concrete is gone (fallen cover, a removed
    piece) it is rusted, swollen with scale, and bent off its line."""
    g = hou.Geometry()
    for a, d in (("pscale", 0.005), ("rust", 0.0)):
        g.addAttrib(hou.attribType.Point, a, d)
    g.addAttrib(hou.attribType.Prim, "name", "")
    g.addAttrib(hou.attribType.Prim, "member", "")
    g.addAttrib(hou.attribType.Prim, "cluster", -1)
    seeds = {k: np.asarray(v["pts"]) for k, v in SRC["seeds"].items()}
    dep_ok = PLAN is not None and V >= 0
    r = np.random.default_rng(5)
    n_air = 0
    for bi, b in enumerate(SRC["bars"]):
        pts = np.asarray(b["pts"], float)
        n = len(pts)
        mem = b["member"]
        fallen = np.array([t <= V for t in b["tau_s"]], bool)
        ex = np.zeros(n, bool)
        ex[:-1] |= fallen
        ex[1:] |= fallen
        if dep_ok and mem in SRC["faces"]["carved"]:              # bared by the carve itself (a plan with no clocks)
            back = zface(SRC, mem) - pts[:, 2]
            near = (back > 0) & (back < 0.09)
            if near.any():
                ex |= near & (sample(PLAN, "dep", pts[:, 0], pts[:, 1]) > back - 0.0005 * b["dia"] - 0.002)
        air = np.zeros(n, bool)
        if removed.get(mem):
            near = np.argmin(((pts[:, None, :] - seeds[mem][None, :, :]) ** 2).sum(-1), 1)
            air = np.isin(near, list(removed[mem]))
        if n > 2:                                              # finer points where it shows, so the bend is a curve
            pass
        # bent where it hangs in the air: each free run bows out and down, pinned at its ends
        if air.any():
            i = 0
            while i < n:
                if not air[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < n and air[j + 1]:
                    j += 1
                a0, a1 = max(i - 1, 0), min(j + 1, n - 1)
                span = max(np.linalg.norm(pts[a1] - pts[a0]), 1e-6)
                amp = min(0.18 * span, 0.07) * r.uniform(0.3, 1.0)
                d = np.array([r.uniform(-0.3, 0.3), -r.uniform(0.2, 1.0), r.uniform(0.2, 1.0)])
                d /= np.linalg.norm(d)
                for k in range(a0, a1 + 1):
                    t = (np.linalg.norm(pts[k] - pts[a0])) / span
                    pts[k] += d * amp * np.sin(np.pi * np.clip(t, 0, 1))
                i = j + 1
            n_air += int(air.sum())
        show = ex | air
        rad = 0.0005 * b["dia"] * np.where(show, 1.0 + 0.25 * r.uniform(0.6, 1.6, n), 1.0)
        # a bar is not a body of its own: each stretch belongs to the piece it is cast in (nearest standing seed)
        # and runs a stub into the next piece, which shows when that piece breaks away
        ow = owners.get(mem)
        if ow is None:
            own = np.zeros(n, int)
        else:
            alive = ow["alive"]
            own = alive[np.argmin(((pts[:, None, :] - seeds[mem][alive][None, :, :]) ** 2).sum(-1), 1)]
        i = 0
        while i < n:
            j = i
            while j + 1 < n and own[j + 1] == own[i]:
                j += 1
            run_p, run_r, run_s = [pts[k] for k in range(i, j + 1)], [rad[k] for k in range(i, j + 1)], [show[k] for k in range(i, j + 1)]
            for end, (a, b_) in ((0, (i, i - 1)), (1, (j, j + 1))):          # stubs past each end that goes on
                if 0 <= b_ < n:
                    seg = pts[b_] - pts[a]
                    L = np.linalg.norm(seg)
                    st = min(0.5 * L + r.uniform(0.02, 0.07), L) if L > 1e-6 else 0.0
                    q = pts[a] + seg * (st / max(L, 1e-6))
                    if end == 0:
                        run_p.insert(0, q); run_r.insert(0, rad[a]); run_s.insert(0, True)
                    else:
                        run_p.append(q); run_r.append(rad[a]); run_s.append(True)
            if len(run_p) >= 2:
                hp = g.createPoints([list(map(float, q)) for q in run_p])
                poly = g.createPolygon(is_closed=False)
                for k, p in enumerate(hp):
                    p.setAttribValue("pscale", float(run_r[k]))
                    p.setAttribValue("rust", 1.0 if run_s[k] else 0.0)
                    poly.addVertex(p)
                poly.setAttribValue("name", "%s_%03d" % (mem, own[i]) if ow is not None else "bars")
                poly.setAttribValue("member", mem)
                poly.setAttribValue("cluster", int(ow["base"] + ow["cluster"][own[i]]) if ow is not None else -1)
            i = j + 1
    log("bars: %d, points in the air %d" % (len(SRC["bars"]), n_air))
    global BARED
    if owners:
        e = run("resample", {"length": 0.012}, g)
        e = wrangle(e, "if (f@rust < 0.5) removepoint(0, @ptnum);", cls="point")
        BARED = run("add", {"keep": 1}, e)
    t = run("sweep::2.0", {"surfaceshape": 1, "radius": 1.0, "cols": 5, "endcaptype": 1}, g)
    t = wrangle(t, 's@mat = "rebar"; s@face = "bar";')
    return wrangle(t, "v@Cd = set(0, f@rust, 0);", cls="point")


def rail_geo():
    """The balcony's steel: two baluster panels over the open section and the handrail on short posts over the solid
    parapet (as drawn on the elevation). Three pieces; each is a set of closed bars."""
    def bars_of(name, boxes):
        g = hou.Geometry()
        for lo, hi in boxes:
            g.merge(box(lo, hi))
        return wrangle(g, 's@name = "%s"; s@member = "rail"; s@mat = "steel"; s@face = "steel"; i@cluster = -1;' % name)

    z0, z1 = 1.145, 1.175
    out = hou.Geometry()
    for k, (xa, xb) in enumerate(((-2.99, -1.81), (-1.79, -0.64))):
        bx = [((xa, 0.13, z0), (xb, 0.16, z1)), ((xa, 1.07, z0 - 0.005), (xb, 1.11, z1 + 0.005)),
              ((xa, 0.10, z0 - 0.005), (xa + 0.04, 1.11, z1 + 0.005)), ((xb - 0.04, 0.10, z0 - 0.005), (xb, 1.11, z1 + 0.005))]
        x = xa + 0.04 + 0.105
        while x < xb - 0.06:
            bx.append(((x - 0.008, 0.16, z0 + 0.007), (x + 0.008, 1.07, z1 - 0.007)))
            x += 0.11
        out.merge(bars_of("rail_%d" % k, bx))
    bx = [((-0.62, 1.10, 1.12), (3.05, 1.14, 1.16))]
    for x in (-0.5, 0.7, 1.9, 2.95):
        bx.append(((x - 0.015, 0.94, 1.125), (x + 0.015, 1.10, 1.155)))
    out.merge(bars_of("rail_2", bx))
    return out


def fittings_geo(SRC, variant, table):
    """What is fixed into the concrete, from the description's rules: a sash frame with two sliding panels and
    glass in every opening, and the balcony's partition boards. Glass and board are cut into shards, each a piece
    with a strength of its own (a share of the concrete's). Where the building has stood empty ten years or more,
    some panes are already broken: the shards round a strike point are gone."""
    F = SRC.get("fittings")
    out = hou.Geometry()
    if not F:
        return out
    r = np.random.default_rng(23)
    derelict = variant != "intact" and SRC["plan"]["vacant_years"] >= 10.0

    def put(g, name, face, mat, strength):
        # a pane's cut faces would show as lines through the unbroken glass: they get a nearly clear material
        edge = face + "edge" if face == "glass" else face
        g = wrangle(g, 's@name = "%s"; s@member = "fitting"; s@mat = "%s"; s@face = inprimgroup(0, "inside", @primnum) ? "%s" : "%s"; i@cluster = -1;'
                    % (name, mat, edge, face))
        q = np.array(g.pointFloatAttribValues("P")).reshape(-1, 3)
        table[name] = {"member": "fitting", "com": [round(float(v), 4) for v in 0.5 * (q.min(0) + q.max(0))],
                       "strength": strength, "anchored": False}
        out.merge(g)

    def ring(lo, hi, w, thin):
        """A rectangular frame of section w between two corners; `thin` is the axis across the frame's plane."""
        a, b = [i for i in range(3) if i != thin]
        g = hou.Geometry()
        for (a0, a1, b0, b1) in ((lo[a], hi[a], lo[b], lo[b] + w), (lo[a], hi[a], hi[b] - w, hi[b]),
                                 (lo[a], lo[a] + w, lo[b] + w, hi[b] - w), (hi[a] - w, hi[a], lo[b] + w, hi[b] - w)):
            l, h = list(lo), list(hi)
            l[a], h[a], l[b], h[b] = a0, a1, b0, b1
            g.merge(box(l, h))
        return g

    def shards(lo, hi, thin, cell, name, face, mat, strength, broken):
        a, b = [i for i in range(3) if i != thin]
        na, nb = max(1, int(round((hi[a] - lo[a]) / cell))), max(1, int(round((hi[b] - lo[b]) / cell)))
        pts = []
        for i in range(na):
            for j in range(nb):
                q = [0.0, 0.0, 0.0]
                q[a] = lo[a] + (i + 0.5 + r.uniform(-0.4, 0.4)) / na * (hi[a] - lo[a])
                q[b] = lo[b] + (j + 0.5 + r.uniform(-0.4, 0.4)) / nb * (hi[b] - lo[b])
                q[thin] = 0.5 * (lo[thin] + hi[thin])
                pts.append(q)
        gone = set()
        if broken:                                              # a strike somewhere in the pane; what is near it has fallen out
            c = [lo[k] + r.uniform(0.25, 0.75) * (hi[k] - lo[k]) for k in range(3)]
            rad = r.uniform(0.45, 0.9) * min(hi[a] - lo[a], hi[b] - lo[b])
            gone = {k for k, q in enumerate(pts) if np.hypot(q[a] - c[a], q[b] - c[b]) < rad}
        pg = hou.Geometry()
        pg.createPoints(pts)
        f = run("voronoifracture", {"outputcellptattrib": 1, "cellptattrib": "gseed"}, box(lo, hi), pg)
        gs = np.array(f.primIntAttribValues("gseed"))
        for k in sorted(set(gs.tolist()) - gone):
            put(wrangle(f, "if (i@gseed != %d) removeprim(0, @primnum, 1);" % k), "%s_%02d" % (name, k), face, mat, strength)
        return len(pts), len(gone)

    S = F["sash"]
    n_glass = n_gone = 0
    for mem, ops in SRC["openings"].items():
        M = SRC["members"][mem]
        zc = 0.5 * (M["min"][2] + M["max"][2])
        for oname, o in ops.items():
            fw, fd = S["frame_w"], S["frame_d"]
            put(ring((o[0], o[1], zc - fd / 2), (o[2], o[3], zc + fd / 2), fw, 2), "sash_%s_frame" % oname, "alu", "aluminium", S["strength"])
            ix0, iy0, ix1, iy1 = o[0] + fw, o[1] + fw, o[2] - fw, o[3] - fw
            half = 0.5 * (ix1 - ix0)
            for k in range(2):
                xa = ix0 + k * half - (S["overlap"] if k else 0.0)
                xb = xa + half + S["overlap"]
                zt = zc + (-1 if k == 0 else 1) * S["track"]
                sw, sd = S["stile_w"], S["stile_d"]
                put(ring((xa, iy0, zt - sd / 2), (xb, iy1, zt + sd / 2), sw, 2), "sash_%s_%d" % (oname, k), "alu", "aluminium", S["strength"])
                a, b = shards((xa + sw - 0.004, iy0 + sw - 0.004, zt - S["glass"] / 2), (xb - sw + 0.004, iy1 - sw + 0.004, zt + S["glass"] / 2), 2,
                              S["shard"], "glass_%s_%d" % (oname, k), "glass", "glass", S["glass_strength"],
                              derelict and r.uniform() < S["broken_share"])
                n_glass += a
                n_gone += b
    for k, pt in enumerate(F.get("partitions", [])):
        x, w, t = pt["x"], pt["frame_w"], pt["board"]
        put(ring((x - 0.012, pt["y"][0], pt["z"][0]), (x + 0.012, pt["y"][1], pt["z"][1]), w, 0), "part_%d_frame" % k, "steel", "steel", pt["strength"])
        a, b = shards((x - t / 2, pt["y"][0] + w - 0.004, pt["z"][0] + w - 0.004), (x + t / 2, pt["y"][1] - w + 0.004, pt["z"][1] - w + 0.004), 0,
                      pt["shard"], "part_%d" % k, "board", "board", pt["board_strength"], derelict and r.uniform() < pt["broken_share"])
        n_glass += a
        n_gone += b
    log("fittings: %d pieces (%d shards, %d of them already gone)" % (sum(1 for v in table.values() if v.get("member") == "fitting"), n_glass, n_gone))
    return out


def main(src, variant, out_dir, only=None, detail=True):
    SRC = json.load(open(src, encoding="utf-8"))
    P = np.load(SRC["plan"]["file"])
    global PLAN
    PLAN = P
    V = SRC["plan"]["vacant_years"] if variant != "intact" else -1.0
    os.makedirs(out_dir, exist_ok=True)
    parts, solids, table, removed, owners = [], [], {}, {}, {}
    stats = {"variant": variant, "members": {}}
    cl_base = 0
    carved_solids, carved_n = {}, {}
    all_bites = hou.Geometry()
    for name, M in SRC["members"].items():
        if only and name not in only:
            continue
        carved_solids[name], carved_n[name] = build_member(name, M, SRC, P, variant, detail)
    log("solids", {k: len(v.prims()) for k, v in carved_solids.items()})
    # the cast body: the members joined, its arrises worn round and chipped (how far by the building's state),
    # then the fallen cover carved out of it
    amount = 0.0 if variant == "intact" else (1.0 if V >= 10.0 else 0.4)
    ref = hou.Geometry()
    for name, M in SRC["members"].items():
        if not only or name in only:
            ref.merge(build_member(name, M, SRC, P, "intact", detail)[0])
    ref = run("boolean::2.0", {"booleanop": 0}, ref)
    body, wst = sw.wear(ref, amount)
    log("arrises", wst)
    stats["wear"] = wst
    if variant != "intact":
        k = 0
        for name, M in SRC["members"].items():
            if name in SRC["faces"]["carved"] and (not only or name in only):
                c = cutter(P, M["min"], M["max"], zface(SRC, name))
                if c is not None:
                    body = run("boolean::2.0", {"booleanop": BOOL_SUB, "outputprimgroups": 1, "usebinsidea": 1, "binsidea": "spall%d" % k}, body, c)
                    k += 1
        if k:
            body = wrangle(body, "int s = 0; for (int i = 0; i < %d; i++) s |= inprimgroup(0, sprintf('spall%%d', i), @primnum); setprimgroup(0, 'spall', @primnum, s);" % k)
    body = wrangle(body, 'i@ischip = inprimgroup(0, "chip", @primnum);')
    fall = fracture_all([body], SRC, detail)
    log("fractured: %d polys" % len(fall.prims()))
    g0 = 0
    for name, M in SRC["members"].items():
        n_seed = len(SRC["seeds"][name]["pts"])
        if only and name not in only:
            cl_base += SRC["seeds"][name]["n_clusters"]
            g0 += n_seed
            continue
        t = time.time()
        f = wrangle(fall, "if (i@gseed < %d || i@gseed >= %d) { removeprim(0, @primnum, 1); return; } i@seed = i@gseed - %d;" % (g0, g0 + n_seed, g0))
        g0 += n_seed
        solid, carved = carved_solids[name], carved_n[name]
        f, tb, gone, bites = finish_member(name, f, SRC, P, variant, cl_base)
        if bites is not None:
            all_bites.merge(bites)                              # the one-piece mesh: the carved solid less the pieces taken
            # the pieces' outer faces lie on the solid's own: push them out a little, so the cut is clean
            bites = wrangle(bites, """
vector n = 0; int k = 0;
foreach (int pr; pointprims(0, @ptnum)) if (!inprimgroup(0, "inside", pr)) { n += prim_normal(0, pr, 0.5, 0.5); k++; }
if (k > 0) @P += normalize(n) * 0.006;
else {      // broken faces: two taken neighbours must overlap, or a skin of concrete is left between them
    foreach (int pr; pointprims(0, @ptnum)) n += prim_normal(0, pr, 0.5, 0.5);
    @P += normalize(n) * 0.022;
}
""", cls="point")
            solid = run("boolean::2.0", {"booleanop": BOOL_SUB, "outputprimgroups": 1, "usebinsidea": 1, "binsidea": "bite"}, solid, bites)
        solid = wrangle(solid, """
s@name = "%s"; s@member = "%s"; s@mat = "concrete"; i@cluster = -1;
s@face = inprimgroup(0, "bite", @primnum) ? "scar" : (inprimgroup(0, "spall", @primnum) ? "spall" : "outer");
""" % (name, name))
        solids.append(solid)
        owners[name] = {"alive": np.array(sorted(int(k.rsplit('_', 1)[1]) for k, v in tb.items() if not v.get('removed'))),
                        "cluster": SRC["seeds"][name]["cluster"], "base": cl_base}
        cl_base += SRC["seeds"][name]["n_clusters"]
        table.update(tb)
        removed[name] = {int(k.rsplit('_', 1)[1]) for k, v in tb.items() if v.get('removed')}   # slivers do not bare a bar
        kept = [k for k, v in tb.items() if not v.get("removed")]
        stats["members"][name] = {"pieces": len(kept), "removed": sorted(k for k, v in tb.items() if v.get("removed")),
                                  "polys": len(f.prims()), "spall_polys": carved,
                                  "volume": round(sum(tb[k]["volume"] for k in kept), 4), "s": round(time.time() - t, 1)}
        log(name, stats["members"][name])
        parts.append(f)
    if only:
        SRC["bars"] = [b for b in SRC["bars"] if b["member"] in only]
    bars = bars_geo(SRC, removed, V, owners)
    fit = fittings_geo(SRC, variant, table) if not only else hou.Geometry()
    RAIL, rst = sw.rail(SRC, amount)
    log("rail", rst)
    bars_free = bars_geo(SRC, removed, V, {})          # whole bars, for the one-piece mesh
    efill = expo_filled(P, V) if variant != "intact" else None
    outs = {}
    for kind, items in (("pieces", parts), ("static", solids)):
        allg = hou.Geometry()
        for f in items:
            allg.merge(f)
        if kind == "pieces" and len(all_bites.prims()):       # a broken face left open by a piece long gone is an old face
            allg = wrangle(allg, 'if (s@face == "broken" && xyzdist(1, @P) < 0.012) s@face = "scar";', second=all_bites)
        allg = wrangle(allg, FRONT)
        if efill is not None:
            xyz = np.array(allg.pointFloatAttribValues("P")).reshape(-1, 3)
            allg.addAttrib(hou.attribType.Point, "expo", 0.0)
            ex = sample(P, None, xyz[:, 0], xyz[:, 1], fill=efill)
            chip_pts = set()
            if allg.findPrimAttrib("ischip"):
                isc = np.array(allg.primIntAttribValues("ischip"))
                for pr in allg.prims():
                    if isc[pr.number()]:
                        chip_pts.update(v.point().number() for v in pr.vertices())
            if chip_pts:
                ci = np.fromiter(chip_pts, int)
                yrs = max(V, 12.0) * (0.25 + 0.75 * np.random.default_rng(9).uniform(size=ci.size))
                ex[ci] = np.maximum(ex[ci], yrs)
            allg.setPointFloatAttribValues("expo", ex.tolist())
            allg = run("attribwrangle", {"snippet": AGE.replace("AGE_FULL", "%f" % AGE_FULL_Y), "class": "point"}, allg, BARED)
            allg.findPointAttrib("expo").destroy()
            cd = np.array(allg.pointFloatAttribValues("Cd")).reshape(-1, 3)
            old = cd.sum(1) > 0
            if old.any():
                log("%s: points on old faces %d, mean growth %.2f rust %.2f dirt %.2f" % ((kind, int(old.sum())) + tuple(cd[old].mean(0))))
        else:
            allg.addAttrib(hou.attribType.Point, "Cd", (0.0, 0.0, 0.0))
        allg.merge(bars if kind == "pieces" else bars_free)
        if not only:
            allg.merge(RAIL)
            allg.merge(fit)
        allg = wrangle(allg, UV, cls="vertex")
        allg = run("normal", {"cuspangle": 40.0}, allg)        # hard arrises: without normals Unreal smooths each piece
        for a in ("vol", "volc", "seed", "gseed", "ischip"):
            at = allg.findPrimAttrib(a)
            if at:
                at.destroy()
        for gname in [x.name() for x in allg.primGroups()]:
            allg.findPrimGroup(gname).destroy()
        outs[kind] = os.path.join(out_dir, "%s_%s.bgeo.sc" % (variant, kind)).replace("\\", "/")
        allg.saveToFile(outs[kind])
        stats[kind + "_polys"] = len(allg.prims())
    out = outs["pieces"]
    vol0 = sum((m["max"][0] - m["min"][0]) * (m["max"][1] - m["min"][1]) * (m["max"][2] - m["min"][2])
               for k, m in SRC["members"].items() if not only or k in only)
    stats.update({"bar_polys": len(bars.prims()),
                  "pieces": sum(m["pieces"] for m in stats["members"].values()),
                  "concrete_m3": round(sum(m["volume"] for m in stats["members"].values()), 3), "boxes_m3": round(vol0, 3),
                  "seconds": round(time.time() - T0, 1)})
    json.dump({"stats": stats, "pieces": table}, open(os.path.join(out_dir, variant + ".json"), "w"), indent=1)
    # a scene to look at: the file, as it is
    for n in hou.node("/obj").children():
        n.destroy()
    geo = hou.node("/obj").createNode("geo", "slice_" + variant)
    fl = geo.createNode("file")
    fl.parm("file").set(out.replace("\\", "/"))
    hou.hipFile.save(os.path.join(out_dir, variant + ".hiplc").replace("\\", "/"))
    log("saved", out, {k: v for k, v in stats.items() if k != "members"})


if __name__ == "__main__":
    a = sys.argv[1:]
    only = None
    if "--only" in a:
        only = a[a.index("--only") + 1].split(",")
    main(a[0], a[1], a[2], only=only, detail="--no-detail" not in a)
