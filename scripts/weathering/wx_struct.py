"""wx_struct.py - round O: structural damage for the vacant years (numpy only).

The damage a vacant reinforced-concrete block grows is corrosion damage: carbonation reaches a bar, water lets it
rust, the rust cracks the cover along the bar, the cover falls off and the bar shows (research: docs/redesign/research/weathering-damage-gaps.md,
weathering-structural-damage.md). So this module lays the bars out as they were built (a mesh in every wall and
parapet, an edge bar along every arris), gives every 0.1 m of bar a cover depth, a wetness and from them the vacant
year its cover cracks and the year it falls, and draws what follows from that plan at any pixel density:

    plan(plane, F, cfg, key, ...)  -> S   the bars and their clocks (independent of the years vacant)
    draw(S, V, ppm, win)           -> D   cracks along bars, spalled cover with the bars in it, rust bleed, at V years

Every clock is fixed by the plan, so a later year only adds to an earlier one (nested), and the same plan drawn at
50 px/m (the gate's grid) and at 200 px/m (the close-up grid) is one set of features: nothing is upsampled.
Coordinates are the plane's 50 px/m pixel units (x right, y down), floats; a pixel (r, c) covers [r, r + 1) x [c, c + 1).
"""
import numpy as np

import wx_noise as nz

F32 = np.float32

# ---- evidence and craft values ---------------------------------------------------------------------------------
# cover (mm): mean, sd. [B1] a 1975 wall-type block at 46 years: outer walls 51.5 +- 14.5, balcony soffits 28.9 +- 11.9.
COVER = {"wall": (50.0, 14.5), "thin": (30.0, 12.0)}
COVER_EDGE = -4.0            # an edge bar sits nearer one of its two faces [C]
COVER_INNER = 10.0           # the mesh's inner family lies one bar deeper
COVER_MIN = 6.0
# carbonation coefficient (mm / sqrt(year)): painted wall 3, thin fair-faced members 4, soffits 5 [weathering-damage-gaps.md 3]
CARB_K = {"wall": 3.0, "thin": 4.0}
CARB_SIG = 0.25              # its local spread (log)
# years of wetness from depassivation to the first crack along the bar, and on to the cover falling. The research's
# 8 wet years is for concrete that stays wet; an elevation's wet share is the wetness field below. T_CRACK is tuned so
# the lost length of slab noses lands in the Decayed band (10-30 % at 25 years, decayed-preset-evaluation.md 1.4) [C]
# (round O photo bands, docs/redesign/research/weathering-decayed-photo-refs.md B1 and B2). Two ends, by cfg["corrosion"] (0 inland and mild, 1 sea air):
#   mild  : slab noses stained, 0-2 % of their length lost at 25-40 years vacant; roof parapets 5-30 %; walls none
#   harsh : Hashima at 18-36 years: noses 10-35 %, thin gallery parapets 30-70 % with the bar grid showing
T_CRACK = (40.0, 30.0)
T_CRACK_SIG = 0.80           # log spread, smooth along a bar (runs, not dashes)
T_SPALL = ((4.5, 9.0), (3.0, 6.0))   # wet years from crack to spall, mild and harsh
WET_GAMMA_HARSH = 0.3        # in sea air the wetness counts as wetness ** this: thin parapet faces fail like noses (refs B2)
CHLOR_K = 5.5                # sea air: chloride reaches a bar after (cover / this) ** 2 years, carbonated or not [C]
P0_CAP = 0.9                 # progress toward the first crack at the start of vacancy: at most this (no bar is past due)
SEG_M = 0.10                 # a bar's segment
PITCH_M = 0.20               # the mesh's pitch both ways (D10 at 200) [C; rH K17: 0.2-0.3 m grid]
EDGE_INSET_M = 0.045         # an edge bar's axis from the arris
DIA = {"edge": 13.0, "mesh": 10.0}
# wetness (share of the time a place is wet), by cause
WET = {"floor": 0.04, "rain": 0.10, "chan": 0.10, "nose": 0.55, "top": 0.35, "sill": 0.20, "head": 0.25, "crack": 0.25,
       "break": 0.20, "north": 1.2, "roof": 0.50, "roof_band": 0.15}
THIN_UP_M = 1.4              # a slab edge and the parapet on it: at most this high above the nose
ROOF_M = 0.7                 # the roof parapet: this far under the plane's top row (refs C1: roofs hold water and snow)
CLOSE_M = 0.06               # where the cover has fallen either side of a strip this narrow (x 2), the strip goes too
WET_REACH = {"nose": 0.08, "top": 0.12, "sill": 0.10, "head": 0.06}   # e-folding from the arris (m)
WET_SIG = 0.35
# spall pieces [weathering-damage-gaps.md 4: median about 8 cm, p90 about 20 cm, the largest 35-50 cm; depth = cover + half a bar]
PIECE_L = (0.11, 0.50, 0.05, 0.50)    # length along the bar: lognormal median, sigma, lo, hi (m)
PIECE_HW = (0.9, 1.9)                 # half-width, x (cover + bar): the break runs out at 40-60 deg from the bar
PIECE_GROW = 0.012                    # a piece's edge crumbles on: its size x (1 + this x years since it fell)
BRIDGE = 2.0                          # where two neighbour bars have both shed, the strip between follows after this many years
PLATE_WARP = 0.025                    # a patch's edge: the clock read this far off its place (m) ...
PLATE_RAG = (0.17, 0.10, 0.055, 0.016)   # ... and ragged: two noises' weight on the clock (log), their scales (m)
BREAK_TONE = (0.20, 0.09, 0.50, 1.8)  # a break's tone: old floor, its spread, + fresh x exp(-years / the last)
FLOOR_RUST = (0.34, 9.0, 0.07)        # rust soaked into an old floor: at most, the years it takes, its patches (m)
FLOOR_GRAIN = (0.22, 0.012, 0.10, 0.004)   # the broken face's grain: aggregate (weight, m), sand (weight, m)
BAR_SWELL = (1.25, 0.45)              # a rusted bar's scale: its width x (this + this x a noise along it)
BAR_OFF = (0.010, 0.007, 0.6)         # a bar off its line: per bar (m), along it (m, wavelength m)
WICK = (0.014, 0.0022, 0.05, 0.80)    # rust soaked in round a cracked bar: reach m + m per year, at most, x the bleed
V_MAX = 60.0                          # clocks past this are not planned
CRACK_WOB = (0.010, 0.11, 0.0035, 0.018)   # a bar-line crack wanders about the bar: m and wavelength m, twice [C]
CRACK_LIG = (0.42, 0.09)              # ligaments: the share of a young crack's length not yet open, their scale (m)
# rust bleed (refs D4: streaks hanging from a cornice 0.4-1.2 m long, red-brown, tapering; D9: a brown band on a nose)
BLEED_LEN = (0.030, 1.2)              # run length: m per rust-year ** 0.8 x wetness term, at most (m)
BLEED_OP = (0.11, 0.60)               # opacity: per rust-year ** 0.6, at most
BLEED_RAMP = 4.0                      # a run's ends: the bleed comes in over this many years after the crack
C_STAIN = (0.36, 0.165, 0.055)        # a thin rust stain's tint on paint or concrete: orange-brown
C_STAIN_K = (0.86, 0.50, 0.26)        # ... as a filter over what is there (a stain soaks in; it is not a coat)
C_STAIN_D = (0.17, 0.075, 0.035)      # a dense stain: dark red-brown (L* about 32)
C_BAR = (0.060, 0.032, 0.020)         # a bar's scale: dark red-brown (P 33, 35: the bars read dark, the rust is round them)


# ---- metric noise (the same value at any pixel density) ---------------------------------------------------------
def _hash(ix, iy, seed):
    h = (ix.astype(np.int64) & 0xFFFFF).astype(np.uint64) * np.uint64(374761393) \
        + (iy.astype(np.int64) & 0xFFFFF).astype(np.uint64) * np.uint64(668265263) + np.uint64(seed % (1 << 31)) * np.uint64(2654435761)
    h = (h ^ (h >> np.uint64(13))) * np.uint64(1274126177)
    h = h ^ (h >> np.uint64(16))
    return ((h & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF))


def vnoise(x, y, cell, seed):
    """Value noise in [-1, 1] at metric positions (the plane's 50 px/m units / 50), cell in metres."""
    gx, gy = np.asarray(x, np.float64) / cell, np.asarray(y, np.float64) / cell
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(ix, iy, seed), _hash(ix + 1, iy, seed)
    c, d = _hash(ix, iy + 1, seed), _hash(ix + 1, iy + 1, seed)
    return 2.0 * ((a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy) - 1.0


def gnoise(x, y, cell, seed):
    """About N(0, 1): two octaves of value noise, scaled."""
    return (vnoise(x, y, cell, seed) + 0.5 * vnoise(x, y, cell * 0.47, seed + 101)) / 0.62


def _seed(key, *more):
    return int(nz.rng(*key, *more).integers(1 << 30))


# ---- the plan ----------------------------------------------------------------------------------------------------
def _runs(ok):
    """Start and end (exclusive) of each run of True in a 1-D bool array."""
    d = np.diff(np.concatenate([[0], ok.astype(np.int8), [0]]))
    return np.flatnonzero(d == 1), np.flatnonzero(d == -1)


def _prox_up(src, reach_px, n):
    """exp(-d / reach) from each source pixel to the pixels above it in its column (the source row counts as d = 0)."""
    out = np.zeros(src.shape, F32)
    for k in range(n):
        s = np.zeros_like(out)
        s[:src.shape[0] - k] = src[k:]
        out = np.maximum(out, s * np.exp(-k / reach_px))
    return out


def _prox_down(src, reach_px, n):
    out = np.zeros(src.shape, F32)
    for k in range(n):
        s = np.zeros_like(out)
        s[k:] = src[:src.shape[0] - k]
        out = np.maximum(out, s * np.exp(-k / reach_px))
    return out


def elements(plane):
    """The concrete, its surfaces and its arrises by kind: nose (a drip edge with a soffit behind), head (over an
    opening), top (a parapet or slab top under the sky), sill, and vertical arrises (jambs, ends)."""
    import weather_fields as wf
    mask, cls, ppm = np.asarray(plane["mask"], bool), plane["cls"], plane["ppm"]
    H, W = mask.shape
    conc = mask & np.isin(cls, (1, 2, 4, 5))
    wf.surfaces(plane)
    lab = plane["surf_lab"]
    ar = wf.arrises(plane) & conc
    dep = np.nan_to_num(np.asarray(plane["depth"], np.float64), nan=1e3, posinf=1e3, neginf=1e3)
    dep = np.where(dep < 0, 1e3, dep)                     # off the building
    gr = int(plane.get("ground_row") or H - 1)
    rows = np.arange(H)[:, None]
    b1, b2 = np.full((H, W), 1e3), np.full((H, W), 1e3)   # the depth one and two rows below
    b1[:-1], b2[:-2] = dep[1:], dep[2:]
    a1, a2 = np.full((H, W), 1e3), np.full((H, W), 1e3)
    a1[1:], a2[2:] = dep[:-1], dep[:-2]
    cb = np.zeros((H, W), np.uint8)
    cb[:-1] = cls[1:]
    ca = np.zeros((H, W), np.uint8)
    ca[1:] = cls[:-1]
    bot = ar & plane["bottoms"] & (rows < gr - 3)
    nose = bot & ((cb == 3) | (np.maximum(b1, b2) - dep > 0.3))
    head = bot & ~nose & np.isin(cb, (6, 7))
    top = ar & plane["tops"]
    sill = top & np.isin(ca, (6, 7)) & (a1 - dep < 0.3)
    top = top & ~sill
    vert = ar & ~plane["tops"] & ~plane["bottoms"]
    # free-standing members (cover as thin members): the band above a slab nose on its own surface (the slab's edge and
    # the parapet standing on it), and the roof parapet
    thin = np.zeros((H, W), bool)
    alive = nose.copy()
    src = np.where(nose, lab, 0)
    thin |= alive
    for _ in range(int(THIN_UP_M * ppm)):
        al2 = np.zeros((H, W), bool)
        s2 = np.zeros((H, W), lab.dtype)
        al2[:-1] = alive[1:]
        s2[:-1] = src[1:]
        alive = al2 & conc & (lab == s2)
        src = np.where(alive, s2, 0)
        if not alive.any():
            break
        thin |= alive
    tr = plane.get("top_row")
    roof = np.zeros((H, W), bool)
    if tr is not None:
        roof = conc & (rows >= int(tr) - 8) & (rows < int(tr) + ROOF_M * ppm)
    thin |= roof
    return {"conc": conc, "lab": lab, "nose": nose, "head": head, "top": top, "sill": sill, "vert": vert, "thin": thin,
            "dep": dep, "ppm": ppm, "roof": roof}


def wetness(plane, F, E, key, cs=None, dmg=None):
    """The share of the time a place is wet (0-1): driving rain and run-off on the open face, the drip edge of a slab
    nose, the top of a parapet, sills and heads, and where a crack or a break lets water in."""
    ppm = plane["ppm"]
    H, W = E["conc"].shape
    sh = np.asarray(plane.get("shelter", np.zeros((H, W))), F32)
    rain = (1.0 - 0.85 * np.clip(sh, 0, 1)) * float(np.clip(plane.get("face_rain", 1.0), 0.3, 1.5))
    fl = np.asarray(F.F, F32)
    chan = np.asarray(F.chan, F32) * np.clip(fl / max(float(np.percentile(fl[E["conc"]], 90)), 1e-6), 0, 1.5)
    w = WET["floor"] + WET["rain"] * rain + WET["chan"] * rain * chan
    for k, up in (("nose", True), ("head", True), ("top", False), ("sill", False)):
        r = WET_REACH[k] * ppm
        n = int(4 * r) + 1
        w = w + WET[k] * (_prox_up(E[k].astype(F32), r, n) if up else _prox_down(E[k].astype(F32), r, n))
    r = WET_REACH["top"] * ppm
    w = w + WET["roof"] * _prox_down((E["top"] & E["roof"]).astype(F32), r, int(4 * r) + 1) + WET["roof_band"] * E["roof"]
    from weather_measure import gauss
    if cs is not None:
        w = w + WET["crack"] * np.clip(gauss((np.asarray(cs.wmm) >= 0.2).astype(F32), 0.03 * ppm) * 6.0, 0, 1)
    if dmg is not None:
        w = w + WET["break"] * np.clip(gauss((np.asarray(dmg) >= 0.5).astype(F32), 0.04 * ppm) * 3.0, 0, 1)
    if str(plane.get("orient", "")).upper().startswith("N"):
        w = w * WET["north"]                              # a north face dries slowly
    yy, xx = np.mgrid[0:H, 0:W]
    w = w * np.exp(WET_SIG * gnoise(xx / ppm, yy / ppm, 0.6, _seed(key, "wet")))
    return np.clip(w, 0.0, 1.0).astype(F32) * E["conc"]


def _bars(plane, E, key):
    """The bars as (kind, family, horizontal?, fixed coordinate, start, end, label): edge bars along every arris run,
    the mesh at its pitch per storey and bay. Units: plane pixels (floats)."""
    ppm = E["ppm"]
    conc, lab = E["conc"], E["lab"]
    H, W = conc.shape
    inset = EDGE_INSET_M * ppm
    minlen = int(0.3 * ppm)
    out = []
    for kind, up in (("nose", True), ("head", True), ("top", False), ("sill", False)):
        m = E[kind]
        used = np.zeros(H, bool)
        gap = int(0.2 * ppm)
        for r in np.flatnonzero(m.any(axis=1)):
            if used[r]:
                continue
            r2 = r + 1 if r + 1 < H and m[r + 1].any() else r      # an arris at a half pixel alternates between two rows
            used[r2] = True
            rm = r2 if m[r2].sum() > m[r].sum() else r             # the row most of it lies in
            comb = m[r] | m[r2]
            a, b = _runs(comb)
            if a.size == 0:
                continue
            keep_s, keep_e = [a[0]], []
            for k_ in range(1, a.size):                            # close gaps (a post or a baluster in front)
                if a[k_] - b[k_ - 1] > gap:
                    keep_e.append(b[k_ - 1])
                    keep_s.append(a[k_])
            keep_e.append(b[-1])
            for s, e in zip(keep_s, keep_e):
                if e - s < minlen:
                    continue
                y = (rm + 1 - inset) if up else (rm + inset)
                cc = np.flatnonzero(comb[s:e])
                c_ = s + cc[cc.size // 2]
                rr = rm if m[rm, c_] else (r if m[r, c_] else r2)
                out.append((kind, "edge", True, float(y), float(s), float(e), int(lab[rr, c_])))
    v = E["vert"]
    for c in np.flatnonzero(v.any(axis=0)):
        a, b = _runs(v[:, c])
        for s, e in zip(a, b):
            if e - s < minlen:
                continue
            mid = (s + e) // 2
            left = c > 0 and conc[mid, c - 1] and lab[mid, c - 1] == lab[mid, c]      # the concrete lies to the left
            x = (c + 1 - inset) if left else (c + inset)
            out.append(("jamb", "edge", False, float(x), float(s), float(e), int(lab[mid, c])))
    pitch = PITCH_M * ppm
    fr = sorted(int(v_) for v_ in (plane.get("floor_rows") or [0]))
    bands = [0] + fr + [H]
    for bi in range(len(bands) - 1):                      # horizontals: a phase per storey (a pour)
        r0, r1 = bands[bi], bands[bi + 1]
        if r1 - r0 < 2:
            continue
        y = r0 + nz.rng(*key, "ph", bi).uniform(0.25, 0.75) * pitch
        while y < r1:
            r = int(y)
            if r < H:
                ok = conc[r]
                a, b = _runs(ok)
                for s, e in zip(a, b):
                    ll = lab[r, s:e]
                    cut = np.flatnonzero(np.diff(ll) != 0) + 1
                    for s2, e2 in zip(np.concatenate([[0], cut]) + s, np.concatenate([cut, [e - s]]) + s):
                        if e2 - s2 >= minlen:
                            out.append(("mesh", "h", True, float(y), float(s2), float(e2), int(lab[r, s2])))
            y += pitch
    bc = sorted(int(v_) for v_ in (plane.get("bay_cols") or [0]))
    bands = [0] + bc + [W]
    for bi in range(len(bands) - 1):                      # verticals: a phase per bay
        c0, c1 = bands[bi], bands[bi + 1]
        if c1 - c0 < 2:
            continue
        x = c0 + nz.rng(*key, "pv", bi).uniform(0.25, 0.75) * pitch
        while x < c1:
            c = int(x)
            if c < W:
                ok = conc[:, c]
                a, b = _runs(ok)
                for s, e in zip(a, b):
                    ll = lab[s:e, c]
                    cut = np.flatnonzero(np.diff(ll) != 0) + 1
                    for s2, e2 in zip(np.concatenate([[0], cut]) + s, np.concatenate([cut, [e - s]]) + s):
                        if e2 - s2 >= minlen:
                            out.append(("mesh", "v", False, float(x), float(s2), float(e2), int(lab[s2, c])))
            x += pitch
    return out


KIND_ID = {"nose": 0, "head": 1, "top": 2, "sill": 3, "jamb": 4, "mesh": 5}


def plan(plane, F, cfg, key, cs=None, dmg=None, age=60.0, since_repair=14.6, corrosion=0.0):
    """The bars of a plane and each segment's clock. Returns S: the segments as arrays, the spall pieces (polygons with
    the year they fall), and the maps a drawing needs. The clock: carbonation reaches a bar after (cover / k) ** 2
    years; from then (or from the last repair, if later) it rusts while wet; the cover cracks after T_CRACK wet years
    and falls T_SPALL wet years later. At the start of vacancy no bar is past due: one that would be is held just under
    its crack, at a progress drawn evenly up to P0_CAP."""
    E = elements(plane)
    ppm = E["ppm"]
    H, W = E["conc"].shape
    wet = wetness(plane, F, E, key, cs=cs, dmg=dmg)
    bars = _bars(plane, E, key)
    seg = SEG_M * ppm
    sd_c, sd_k, sd_t, sd_u, sd_s = (_seed(key, n) for n in ("cover", "carbk", "tcr", "p0", "tsp"))
    cols = {k: [] for k in ("bar", "kind", "hz", "fix", "a", "b", "lab", "dia", "inner")}
    for bi, (kind, fam, hz, fix, s, e, lb) in enumerate(bars):
        n = max(1, int(round((e - s) / seg)))
        t = s + (e - s) * np.arange(n + 1) / n
        cols["bar"].append(np.full(n, bi, np.int32))
        cols["kind"].append(np.full(n, KIND_ID[kind], np.int8))
        cols["hz"].append(np.full(n, hz, bool))
        cols["fix"].append(np.full(n, fix))
        cols["a"].append(t[:-1])
        cols["b"].append(t[1:])
        cols["lab"].append(np.full(n, lb, np.int32))
        cols["dia"].append(np.full(n, DIA["edge" if fam == "edge" else "mesh"]))
        # which mesh family lies outside: horizontals on parapets and slab edges, verticals on walls [C]
        cols["inner"].append(np.full(n, fam in ("h", "v")))
    G = {k: np.concatenate(v) if v else np.zeros(0) for k, v in cols.items()}
    n = G["bar"].size
    mid = 0.5 * (G["a"] + G["b"])
    x = np.where(G["hz"], mid, G["fix"])
    y = np.where(G["hz"], G["fix"], mid)
    iy, ix = np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)
    lab_m = np.where(E["conc"], E["lab"], 0)              # a segment lies on the surface at its own place: a bar runs
    lb = lab_m[iy, ix]                                    # on past a joint or a bay line, and its label is not its bar's
    for dy_, dx_ in ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2)):
        miss = lb == 0
        if not miss.any():
            break
        lb = np.where(miss, lab_m[np.clip(iy + dy_, 0, H - 1), np.clip(ix + dx_, 0, W - 1)], lb)
    G["lab"] = np.where(lb > 0, lb, G["lab"]).astype(np.int32)
    thin = E["thin"][iy, ix]
    fam_h = G["hz"] & (G["kind"] == 5)
    fam_v = ~G["hz"] & (G["kind"] == 5)
    inner = np.where(thin, fam_v, fam_h)                  # the inner family, by member
    xm, ym = x / ppm, y / ppm
    cq = float(np.clip(corrosion, 0.0, 1.0))
    par = {"age": float(age), "since": float(since_repair), "cq": cq, "seeds": (sd_c, sd_k, sd_t, sd_u, sd_s),
           "T_cr": float(np.exp(np.log(T_CRACK[0]) * (1 - cq) + np.log(T_CRACK[1]) * cq)),
           "T_sp": tuple(float(np.exp(np.log(T_SPALL[0][j]) * (1 - cq) + np.log(T_SPALL[1][j]) * cq)) for j in (0, 1))}
    edge = G["kind"] < 5
    # an edge bar's clock varies along the bar (runs along the arris); a face's clock is a field over the face, and
    # the mesh's segments read it where they lie (so a face's cover falls as patches, with the mesh inside)
    along = np.where(G["hz"], xm, ym)
    na = np.where(edge, along, xm)
    nb = np.where(edge, G["bar"] * 3.713, ym)
    C = clocks(par, xm, ym, na, nb, thin, wet[iy, ix], edge)
    G.update({"x": x, "y": y, "cover": C["cover"], "wet": C["wet"], "tau_c": C["tau_c"], "tau_s": C["tau_s"], "thin": thin,
              "t_dep": C["t_dep"], "roof": E["roof"][iy, ix], "line": edge | ~inner})
    S = {"ppm": ppm, "shape": (H, W), "seg": G, "lab": E["lab"], "conc": E["conc"], "key": key, "n_bars": len(bars),
         "wet50": wet.astype(np.float16), "thin50": E["thin"], "par": par}
    S["pieces"] = _pieces(S, key)
    return S


def clocks(par, xm, ym, na, nb, thin, wet, edge):
    """The clock at metric positions (xm, ym): cover (mm), the vacant year the cover cracks (tau_c) and falls (tau_s).
    (na, nb) are the coordinates its chance terms vary over: the face's (x, y), or (along the bar, the bar) for an
    edge bar."""
    sd_c, sd_k, sd_t, sd_u, sd_s = par["seeds"]
    age, cq = par["age"], par["cq"]
    # cover: a slow field (formwork, spacers), a per-pour offset (storey x bay), a finer one
    pour = gnoise(np.floor(xm / 6.0) * 6.0 + 3.0, np.floor(ym / 2.8) * 2.8 + 1.4, 1.0, sd_c + 7)
    cz = 0.62 * gnoise(xm, ym, 1.1, sd_c) + 0.52 * gnoise(xm, ym, 0.32, sd_c + 3) + 0.58 * pour
    mu = np.where(thin, COVER["thin"][0], COVER["wall"][0]) + np.where(edge, COVER_EDGE, 0.0)
    sg = np.where(thin, COVER["thin"][1], COVER["wall"][1])
    cover = np.maximum(mu + sg * cz, COVER_MIN)
    k = np.where(thin, CARB_K["thin"], CARB_K["wall"]) * np.exp(CARB_SIG * gnoise(xm, ym, 0.7, sd_k))
    t_dep = (cover / k) ** 2
    if cq > 0:                                            # sea air: chloride depassivates whatever the carbonation
        t_dep = np.minimum(t_dep, (cover / (CHLOR_K * cq)) ** 2)
    w = np.maximum(np.asarray(wet, np.float64), 0.02)
    w = w ** (1.0 - (1.0 - WET_GAMMA_HARSH) * cq)         # salt spray wets every face
    t_cr = par["T_cr"] / w * np.exp(T_CRACK_SIG * gnoise(na, nb, 0.45, sd_t))
    t_sp = (par["T_sp"][0] + (par["T_sp"][1] - par["T_sp"][0]) * (0.5 + 0.5 * vnoise(na, nb, 0.6, sd_s))) / w
    u = 0.5 + 0.5 * vnoise(na, nb, 0.35, sd_u)
    start = np.maximum(t_dep, age - par["since"])         # the year its rust clock started, since the last repair
    acc = np.clip((age - start), 0, None) / t_cr          # progress at the start of vacancy
    p0 = np.minimum(u * P0_CAP, acc)
    tau_c = np.where(t_dep <= age, (1.0 - p0) * t_cr, (t_dep - age) + t_cr)
    return {"cover": cover, "wet": w, "tau_c": tau_c, "tau_s": tau_c + t_sp, "t_dep": t_dep}


def _bilin(a, y, x):
    """a (H, W) sampled at pixel-unit positions (pixel centres at +0.5), bilinear."""
    H, W = a.shape
    fy, fx = np.clip(y - 0.5, 0, H - 1.001), np.clip(x - 0.5, 0, W - 1.001)
    iy, ix = fy.astype(int), fx.astype(int)
    ty, tx = (fy - iy)[:, None], (fx - ix)[None, :]
    a00, a01 = a[np.ix_(iy, ix)], a[np.ix_(iy, ix + 1)]
    a10, a11 = a[np.ix_(iy + 1, ix)], a[np.ix_(iy + 1, ix + 1)]
    return (a00 * (1 - tx) + a01 * tx) * (1 - ty) + (a10 * (1 - tx) + a11 * tx) * ty


def _plates(S, V, ppm, win, out, covd, lab):
    """Fallen cover on the faces: where the face's clock has run out, as patches with a ragged, stepped edge; the
    older middle darker than the newer rim."""
    p0 = S["ppm"]
    sc = ppm / p0
    y0, x0, y1, x1 = win
    h, w = lab.shape
    py = y0 + (np.arange(h) + 0.5) / sc                   # plane pixel units
    px = x0 + (np.arange(w) + 0.5) / sc
    H0, W0 = S["shape"]
    wet = _bilin(np.asarray(S["wet50"], F32), py, px)
    thin = S["thin50"][np.ix_(np.clip(py.astype(int), 0, H0 - 1), np.clip(px.astype(int), 0, W0 - 1))]
    xm, ym = np.meshgrid(px / p0, py / p0)
    # the edge is ragged: the field read a little off its place, and held over small blocks (fracture facets)
    wx_ = xm + PLATE_WARP * gnoise(xm, ym, 0.09, 771)
    wy_ = ym + PLATE_WARP * gnoise(xm, ym, 0.09, 773)
    C = clocks(S["par"], wx_, wy_, wx_, wy_, thin, wet, False)
    ts = C["tau_s"] * np.exp(PLATE_RAG[0] * gnoise(xm, ym, PLATE_RAG[2], 775)
                             + PLATE_RAG[1] * gnoise(xm, ym, max(PLATE_RAG[3], 2.0 / ppm), 777))
    on = (lab > 0)
    gy_, gx_ = np.gradient(ts)
    grad = np.maximum(np.hypot(gy_, gx_), 1e-6)
    # the edge is antialiased from the clock's slope, but only where cover has fallen in the pixel or beside it: where
    # the clock jumps (a slab edge against its wall, a wet strip) the slope is huge, and 0.5 + (V - ts) / slope gave
    # a faint break along every such line with nothing fallen near it
    past = _dilate(ts <= V, 1)
    a = np.clip(0.5 + (V - ts) / grad, 0.0, 1.0) * on * past
    if not a.any():
        return covd
    agef = np.clip(V - C["tau_s"], 0, None)               # the patch's own age: its middle fell first
    rough = 1.0 + 0.16 * gnoise(xm, ym, max(0.016, 3.0 / ppm), 911) + 0.08 * vnoise(xm, ym, max(0.006, 2.5 / ppm), 913)
    dep = (C["cover"] + 0.5 * DIA["mesh"]) / 1000.0
    rim = np.clip((V - ts) / (grad * max(0.012 * ppm, 0.6)), 0, 1)       # 0 at the edge, 1 a centimetre in
    d = (dep * a * (0.65 + 0.35 * rim) * np.clip(rough, 0.6, 1.4)).astype(F32)
    t = (BREAK_TONE[0] + BREAK_TONE[1] * (0.5 + 0.5 * vnoise(xm, ym, 0.25, 915)) + BREAK_TONE[2] * np.exp(-agef / BREAK_TONE[3]))
    t = (t * _grain(xm, ym, ppm)).astype(F32)
    # rust soaks into an old floor, in patches (P 33: the old floor is darker and browner than the wall)
    fr = FLOOR_RUST[0] * np.clip(agef / FLOOR_RUST[1], 0, 1) * np.clip(0.55 + 0.9 * gnoise(xm, ym, FLOOR_RUST[2], 917), 0.15, 1.0)
    out["halo"] = np.maximum(out["halo"], (fr * a).astype(F32))
    cur = out["brk"]
    out["tone"] = np.where(a > cur, t, out["tone"]).astype(F32)
    out["brk"] = (cur + a - cur * a).astype(F32)
    out["dep"] = np.maximum(out["dep"], d)
    # the break is as deep as the outer bars at once; it reaches the inner family a few years on (the older middle)
    covd = np.maximum(covd, np.where(a > 0.5, 1000.0 * dep + 12.0 * np.clip(agef / 6.0, 0, 1), 0.0)).astype(F32)
    pores = (0.20 * a * np.clip((rough - 1.12) / 0.10, 0, 1)).astype(F32)
    edge_sh = (0.22 * a * (1.0 - rim)).astype(F32)
    out["cav"] = np.maximum(out["cav"], np.maximum(pores, edge_sh))
    return covd


def _grain(xm, ym, ppm):
    """The broken face's grain as a factor on its tone: aggregate and sand, at metric sizes (no finer than the grid)."""
    return np.clip(1.0 + FLOOR_GRAIN[0] * gnoise(xm, ym, max(FLOOR_GRAIN[1], 1.5 / ppm), 919)
                   + FLOOR_GRAIN[2] * vnoise(xm, ym, max(FLOOR_GRAIN[3], 1.0 / ppm), 921), 0.55, 1.5)


def _poly(r, L, hw_a, hw_b):
    """A break's outline about (0, 0): along the bar +-L/2, across it -hw_a .. +hw_b; 6-9 corners, each side broken
    into three jagged pieces (concrete fractures along planes)."""
    n = int(r.integers(6, 10))
    ang = np.sort(r.uniform(0, 2 * np.pi, n))
    rad = r.uniform(0.72, 1.12, n)
    ux = 0.5 * L * rad * np.cos(ang)
    sv = rad * np.sin(ang)
    uy = np.where(sv < 0, hw_a, hw_b) * sv
    jx, jy = [], []
    for i in range(n):
        x0, y0, x1, y1 = ux[i], uy[i], ux[(i + 1) % n], uy[(i + 1) % n]
        nx_, ny_ = -(y1 - y0), x1 - x0
        for f in (0.0, 1 / 3, 2 / 3):
            j = 0.0 if f == 0.0 else r.normal(0, 0.10)
            jx.append(x0 + f * (x1 - x0) + j * nx_)
            jy.append(y0 + f * (y1 - y0) + j * ny_)
    return np.array(jx), np.array(jy)


def _pieces(S, key):
    """The spall pieces: one per segment whose cover falls within V_MAX, an outline in plane pixels about the bar, the
    year it falls, its depth; and bridges between neighbour bars that have both shed."""
    G, ppm = S["seg"], S["ppm"]
    idx = np.flatnonzero((G["tau_s"] <= V_MAX) & (G["kind"] < 5))     # strips along the edge bars; faces: _plates
    P = []
    inset = EDGE_INSET_M * ppm
    for i in idx:
        r = nz.rng(*key, "piece", int(G["bar"][i]), int(round(G["a"][i])))
        c_m = (G["cover"][i] + G["dia"][i]) / 1000.0
        L = float(np.clip(PIECE_L[0] * np.exp(PIECE_L[1] * r.standard_normal()), PIECE_L[2], PIECE_L[3])) * ppm
        hw = c_m * r.uniform(*PIECE_HW) * ppm
        kd = int(G["kind"][i])
        # an edge bar's break runs out through the arris: nose and head arrises lie below the bar (+y), top and sill
        # above (-y); a jamb's arris on the side its inset came from
        hw_a, hw_b = hw, hw
        if kd in (0, 1):
            hw_b = inset + 0.03 * ppm
        elif kd in (2, 3):
            hw_a = inset + 0.03 * ppm
        elif kd == 4:
            if (G["fix"][i] % 1.0) > 0.5:                 # x = c + 1 - inset: the arris lies to the right (+ across)
                hw_b = inset + 0.03 * ppm
            else:
                hw_a = inset + 0.03 * ppm
        jx, jy = _poly(r, L, hw_a, hw_b)
        cx, cy = float(G["x"][i]), float(G["y"][i])
        if G["hz"][i]:
            cx += r.uniform(-0.25, 0.25) * SEG_M * ppm
            vx, vy = jx, jy
        else:
            cy += r.uniform(-0.25, 0.25) * SEG_M * ppm
            vx, vy = -jy, jx                              # across -> x: (+across) = +x
            vx = -vx
        P.append({"x": cx, "y": cy, "vx": vx, "vy": vy, "tau": float(G["tau_s"][i]),
                  "depth": float((G["cover"][i] + 0.5 * G["dia"][i]) / 1000.0), "lab": int(G["lab"][i]),
                  "tone": float(r.uniform(0.0, 1.0)), "seg": int(i), "rad": float(max(L, hw_a + hw_b))})
    return P


# ---- drawing -----------------------------------------------------------------------------------------------------
def _polygon_sd(px, py, vx, vy):
    d = np.full(px.shape, np.inf)
    inside = np.zeros(px.shape, bool)
    n = len(vx)
    for i in range(n):
        x0, y0, x1, y1 = vx[i], vy[i], vx[(i + 1) % n], vy[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        L2 = ex * ex + ey * ey + 1e-12
        t = np.clip(((px - x0) * ex + (py - y0) * ey) / L2, 0, 1)
        d = np.minimum(d, np.hypot(px - x0 - t * ex, py - y0 - t * ey))
        cross = ((y0 > py) != (y1 > py)) & (px < x0 + (py - y0) * ex / (ey + 1e-12))
        inside ^= cross
    return np.where(inside, d, -d)


def crack_width(age, span):
    """A bar-line crack's width (mm) from the years since it opened, over the years until its cover falls."""
    return 0.10 + 1.7 * np.clip(age / np.maximum(span, 1e-6), 0, 1) ** 1.2


def draw(S, V, ppm, win=None, want=("brk", "bar", "crk", "stain")):
    """Draw the plan at V years vacant on a grid of ppm px/m over win = (y0, x0, y1, x1) in plane pixels (the whole
    plane if None). Returns: brk (coverage of fallen cover), dep (its depth, m), tone (the broken face's tone), cav
    (dark pits and the shadow under a bar), bar (a bar's coverage), halo (rust on the break's floor), crk (crack
    coverage, true width), crk_w (mm), stain (rust bleed's opacity)."""
    p0 = S["ppm"]
    sc = ppm / p0
    H0, W0 = S["shape"]
    y0, x0, y1, x1 = win if win is not None else (0, 0, H0, W0)
    h, w = int(round((y1 - y0) * sc)), int(round((x1 - x0) * sc))
    G, key = S["seg"], S["key"]
    out = {k: np.zeros((h, w), F32) for k in ("brk", "dep", "cav", "bar", "halo", "crk", "crk_w", "stain")}
    out["tone"] = np.ones((h, w), F32)
    # the surface each output pixel lies on (nearest 50 px/m label)
    gy = np.clip((y0 + (np.arange(h) + 0.5) / sc).astype(int), 0, H0 - 1)
    gx = np.clip((x0 + (np.arange(w) + 0.5) / sc).astype(int), 0, W0 - 1)
    lab = np.where(S["conc"][np.ix_(gy, gx)], S["lab"][np.ix_(gy, gx)], 0)
    out["lab"] = lab

    def to_px(x, y):                                      # plane pixels -> output pixel coordinates (centres at +0.5)
        return (np.asarray(x) - x0) * sc, (np.asarray(y) - y0) * sc

    # 1. fallen cover
    covd = np.zeros((h, w), F32)                          # the break's depth (mm) for the bars under it
    for P in S["pieces"]:
        if P["tau"] > V:
            continue
        g = 1.0 + PIECE_GROW * (V - P["tau"])
        R = P["rad"] * g * sc
        cx, cy = to_px(P["x"], P["y"])
        xa, xb = int(max(0, cx - R - 2)), int(min(w, cx + R + 3))
        ya, yb = int(max(0, cy - R - 2)), int(min(h, cy + R + 3))
        if xb <= xa or yb <= ya:
            continue
        yy, xx = np.mgrid[ya:yb, xa:xb]
        sd = _polygon_sd(xx + 0.5, yy + 0.5, cx + P["vx"] * g * sc, cy + P["vy"] * g * sc)
        a = np.clip(sd + 0.5, 0.0, 1.0).astype(F32) * (lab[ya:yb, xa:xb] == P["lab"])
        if not a.any():
            continue
        xm, ym = (x0 + (xx + 0.5) / sc) / p0, (y0 + (yy + 0.5) / sc) / p0
        rough = 1.0 + 0.16 * gnoise(xm, ym, 0.012, 911) + 0.10 * vnoise(xm, ym, 0.004, 913)
        floor = 0.65 + 0.35 * np.clip(sd / max(0.35 * R, 1.0), 0, 1)
        d = (P["depth"] * a * floor * np.clip(rough, 0.6, 1.4)).astype(F32)
        fresh = np.exp(-(V - P["tau"]) / BREAK_TONE[3])   # a fresh break is lighter than the weathered wall; an old one is
        t = (BREAK_TONE[0] + BREAK_TONE[1] * P["tone"]) + BREAK_TONE[2] * fresh   # wet, dirty and darker than it (refs D1, D3)
        t = t * _grain(xm, ym, ppm)
        fr = FLOOR_RUST[0] * min(max(V - P["tau"], 0.0) / FLOOR_RUST[1], 1.0) * np.clip(0.55 + 0.9 * gnoise(xm, ym, FLOOR_RUST[2], 917), 0.15, 1.0)
        out["halo"][ya:yb, xa:xb] = np.maximum(out["halo"][ya:yb, xa:xb], (fr * a).astype(F32))
        cur = out["brk"][ya:yb, xa:xb]
        newer = a > cur
        out["tone"][ya:yb, xa:xb] = np.where(newer, t, out["tone"][ya:yb, xa:xb])
        out["brk"][ya:yb, xa:xb] = cur + a - cur * a
        out["dep"][ya:yb, xa:xb] = np.maximum(out["dep"][ya:yb, xa:xb], d)
        covd[ya:yb, xa:xb] = np.maximum(covd[ya:yb, xa:xb], 1000.0 * P["depth"] * (a > 0.5))
        pores = (0.22 * a * (rough > 1.16)).astype(F32)
        rim = (0.30 * a * np.clip(1.0 - sd / max(0.012 * ppm, 0.6), 0, 1) * (sd > 0)).astype(F32)   # the cliff's shade
        out["cav"][ya:yb, xa:xb] = np.maximum(out["cav"][ya:yb, xa:xb], np.maximum(pores, rim))
    covd = _plates(S, V, ppm, (y0, x0, y1, x1), out, covd, lab)
    rc = int(round(CLOSE_M * ppm))
    if rc >= 1 and out["brk"].any():                      # a narrow strip left between two breaks goes with them
        b = out["brk"] >= 0.5
        cl = _erode(_dilate(b, rc), rc) & (lab > 0)
        add = cl & ~b
        if add.any():
            dd = _dilate_f(out["dep"], rc)
            cc = _dilate_f(covd, rc)
            xm_, ym_ = np.meshgrid((x0 + (np.arange(w) + 0.5) / sc) / p0, (y0 + (np.arange(h) + 0.5) / sc) / p0)
            rg = np.clip(1.0 + 0.16 * gnoise(xm_, ym_, 0.012, 911), 0.6, 1.4)
            out["brk"] = np.where(add, 1.0, out["brk"]).astype(F32)
            out["dep"] = np.where(add, 0.8 * dd * rg, out["dep"]).astype(F32)
            covd = np.where(add, cc, covd).astype(F32)
            out["tone"] = np.where(add, BREAK_TONE[0] + 0.5 * BREAK_TONE[1], out["tone"]).astype(F32)
    # 2. the bars in the breaks, and the cracks along bars whose cover has not fallen
    live = np.flatnonzero(G["tau_c"] <= V)
    if live.size:
        hz = G["hz"][live]
        a_, b_ = G["a"][live], G["b"][live]
        fx = G["fix"][live]
        sx0, sy0 = to_px(np.where(hz, a_, fx), np.where(hz, fx, a_))
        sx1, sy1 = to_px(np.where(hz, b_, fx), np.where(hz, fx, b_))
        inwin = (np.maximum(sx0, sx1) > -4) & (np.minimum(sx0, sx1) < w + 4) & (np.maximum(sy0, sy1) > -4) & (np.minimum(sy0, sy1) < h + 4)
        live = live[inwin]
        hz, sx0, sy0, sx1, sy1 = hz[inwin], sx0[inwin], sy0[inwin], sx1[inwin], sy1[inwin]
    for j, i in enumerate(live):
        age_c = V - G["tau_c"][i]
        span = G["tau_s"][i] - G["tau_c"][i]
        n = max(2, int(np.hypot(sx1[j] - sx0[j], sy1[j] - sy0[j]) * 2) + 1)
        t = (np.arange(n) + 0.5) / n
        px, py = sx0[j] + (sx1[j] - sx0[j]) * t, sy0[j] + (sy1[j] - sy0[j]) * t
        # the crack wanders a few mm about the bar's line
        am = (G["a"][i] + (G["b"][i] - G["a"][i]) * t) / p0
        bo = G["bar"][i] * 1.37
        wob = (CRACK_WOB[0] * gnoise(am, bo, CRACK_WOB[1], 31) + CRACK_WOB[2] * vnoise(am, bo, CRACK_WOB[3], 37)) * ppm
        cxs, cys = (px, py + wob) if hz[j] else (px + wob, py)
        # its width varies along it and it breaks off: ligaments of sound cover between the stretches
        lig = 0.5 + 0.5 * vnoise(am, bo, CRACK_LIG[1], 41)
        wv = crack_width(age_c, span) * np.clip(0.55 + 0.9 * (0.5 + 0.5 * vnoise(am, bo, 0.035, 43)), 0.3, 1.5)
        wv = np.where(lig < CRACK_LIG[0] * (1.0 - np.clip(age_c / max(span, 1e-6), 0, 1)), 0.0, wv)
        # a bar is never quite on its line: a set-out error per bar, a slow bend along it
        bw = (BAR_OFF[0] * (2.0 * _hash(np.array([G["bar"][i]], np.float64), np.array([7.0]), 97)[0] - 1.0) + BAR_OFF[1] * gnoise(am, bo, BAR_OFF[2], 99)) * ppm
        if hz[j]:
            py, cys = py + bw, cys + bw
        else:
            px, cxs = px + bw, cxs + bw
        if G["line"][i]:
            _line(out["crk"], out["crk_w"], cxs, cys, wv, ppm, lab, int(G["lab"][i]))
        # the bar where a break has reached it: swollen with scale, unevenly
        sw = BAR_SWELL[0] + BAR_SWELL[1] * (0.5 + 0.5 * vnoise(am, bo, 0.045, 101))
        dia_px = G["dia"][i] / 1000.0 * ppm * sw
        inner = 0.0 if G["line"][i] else DIA["mesh"]
        _bar(out, px, py, dia_px, covd, float(G["cover"][i]) + inner, bool(hz[j]), ppm,
             0.72 + 0.28 * vnoise(am, bo, 0.02, 103))
    out["crk"] = out["crk"] * (out["brk"] < 0.5)          # a crack whose cover has fallen is gone with it
    # 3. rust bleed below cracked and exposed bars
    if "stain" in want:
        _bleed(S, V, ppm, (y0, x0, y1, x1), out, live[G["line"][live]] if live.size else live)
    return out


def _dilate(b, r):
    """Binary dilation by about r px (an octagon: 3 x 3 crosses and squares in turn)."""
    out = b.copy()
    for i in range(r):
        o = out.copy()
        o[1:] |= out[:-1]
        o[:-1] |= out[1:]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        if i % 2:
            o[1:, 1:] |= out[:-1, :-1]
            o[:-1, :-1] |= out[1:, 1:]
            o[1:, :-1] |= out[:-1, 1:]
            o[:-1, 1:] |= out[1:, :-1]
        out = o
    return out


def _erode(b, r):
    return ~_dilate(~b, r)


def _dilate_f(a, r):
    out = a.copy()
    for _ in range(r):
        o = out.copy()
        o[1:] = np.maximum(o[1:], out[:-1])
        o[:-1] = np.maximum(o[:-1], out[1:])
        o[:, 1:] = np.maximum(o[:, 1:], out[:, :-1])
        o[:, :-1] = np.maximum(o[:, :-1], out[:, 1:])
        out = o
    return out


def _line(acc, wacc, px, py, wmm, ppm, lab, lb):
    """A crack line of true width (mm, per sample): samples every half pixel; a line under a pixel wide covers its
    share of the pixel."""
    h, w = acc.shape
    wmm = np.broadcast_to(np.asarray(wmm, np.float64), px.shape)
    wpx_all = wmm / 1000.0 * ppm
    r = int(np.ceil(0.5 * float(wpx_all.max()) + 1.0))
    iy0, ix0 = np.floor(py).astype(int), np.floor(px).astype(int)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            yy, xx = iy0 + dy, ix0 + dx
            ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
            if not ok.any():
                continue
            yy, xx = yy[ok], xx[ok]
            d = np.hypot(xx + 0.5 - px[ok], yy + 0.5 - py[ok])
            wpx = wpx_all[ok]
            c = np.where(wpx >= 1.0, np.clip(0.5 * wpx + 0.5 - d, 0, 1), wpx * np.clip(1.0 - d, 0, 1))
            c = c * (lab[yy, xx] == lb)
            np.maximum.at(acc, (yy, xx), c.astype(F32))
            np.maximum.at(wacc, (yy, xx), np.where(c > 0, wmm[ok], 0).astype(F32))


def _bar(out, px, py, dia_px, covd, cover_mm, hz, ppm, dens=1.0):
    h, w = covd.shape
    dia_px = np.broadcast_to(np.asarray(dia_px, np.float64), px.shape)
    dens = np.broadcast_to(np.asarray(dens, np.float64), px.shape)
    r = int(np.ceil(0.5 * float(dia_px.max()) + 2.5 + 2.0 * float(dia_px.max())))
    iy0, ix0 = np.floor(py).astype(int), np.floor(px).astype(int)
    rng_ = range(-r, r + 1)
    for d_ in rng_:
        yy, xx = (iy0 + d_, ix0) if hz else (iy0, ix0 + d_)
        ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
        if not ok.any():
            continue
        yy, xx = yy[ok], xx[ok]
        open_ = covd[yy, xx] >= cover_mm - 2.0            # the break is as deep as the bar's cover here
        if not open_.any():
            continue
        yy, xx = yy[open_], xx[open_]
        dp, dn = dia_px[ok][open_], dens[ok][open_]
        dist = np.abs((yy + 0.5 - py[ok][open_]) if hz else (xx + 0.5 - px[ok][open_]))
        c = np.where(dp >= 1.0, np.clip(0.5 * dp + 0.5 - dist, 0, 1), dp * np.clip(1.0 - dist, 0, 1))
        np.maximum.at(out["bar"], (yy, xx), (0.97 * dn * c).astype(F32))
        np.maximum.at(out["halo"], (yy, xx), (0.70 * np.exp(-np.maximum(dist - 0.5 * dp, 0) / (1.6 * dp + 0.5))).astype(F32))
        if hz:                                            # a shadow line under a horizontal bar
            below = (yy + 0.5 - py[ok][open_])
            sh = 0.45 * np.clip(1.0 - np.abs(below - 0.5 * dp - 0.6) / np.maximum(0.5 * dp, 0.8), 0, 1)
            np.maximum.at(out["cav"], (yy, xx), sh.astype(F32))


def _bleed(S, V, ppm, win, out, live):
    """Rust carried down the face from a cracked or exposed bar: fingers of uneven length below a horizontal bar, a
    narrow band along and below a vertical one; it stays on its surface and stops at the first arris below."""
    G, p0 = S["seg"], S["ppm"]
    sc = ppm / p0
    y0, x0, y1, x1 = win
    h, w = out["stain"].shape
    lab = out["lab"]
    st = out["stain"]
    for i in live:
        age = V - G["tau_c"][i]
        if age <= 0.5:
            continue
        wet = float(G["wet"][i])
        fallen = V >= G["tau_s"][i]
        mesh = 0.6 if G["kind"][i] == 5 else 1.0          # the mesh's bars stack down a face: each bleeds less
        L = min(BLEED_LEN[1], BLEED_LEN[0] * age ** 0.8 * (0.5 + 2.0 * wet) * (1.15 if fallen else 1.0) * mesh) * ppm
        op = min(BLEED_OP[1], BLEED_OP[0] * age ** 0.6 * (0.6 + wet) * (1.2 if fallen else 1.0) * mesh)
        if G["hz"][i]:
            xa, xb = (G["a"][i] - x0) * sc, (G["b"][i] - x0) * sc
            ys = (G["fix"][i] - y0) * sc
        else:
            xa = (G["fix"][i] - x0) * sc - max(1.0, 0.012 * ppm)
            xb = (G["fix"][i] - x0) * sc + max(1.0, 0.012 * ppm)
            ys = (G["a"][i] - y0) * sc
            L = L * 0.6 + (G["b"][i] - G["a"][i]) * sc
        lw = min(WICK[0] + WICK[1] * age, WICK[2]) * ppm if (G["hz"][i] and G["kind"][i] < 5) else 0.0   # an edge bar's wick
        ca, cb = int(max(0, np.floor(xa))), int(min(w, np.ceil(xb)))
        ra, rb = int(max(0, np.floor(ys - 3.0 * lw))), int(min(h, np.ceil(ys + max(L * 1.9, 3.0 * lw)) + 1))
        if cb <= ca or rb <= ra:
            continue
        yy, xx = np.mgrid[ra:rb, ca:cb]
        xm = (x0 + (xx + 0.5) / sc) / p0
        ym = (y0 + (yy + 0.5) / sc) / p0
        col = xm[0]
        bo = G["bar"][i] * 0.731
        fing = np.clip(0.5 + 0.55 * vnoise(col, bo, 0.013, 53) + 0.40 * vnoise(col, bo, 0.06, 59), 0.0, 1.4)
        drip = np.clip((vnoise(col, bo, 0.022, 67) - 0.35) / 0.65, 0, 1) ** 1.5      # a few long drips
        # below an exposed bar the rust comes down as a wash as well (P 35: a stain fanning 0.3-1 m below the bars)
        wash = np.clip(-0.15 + 1.1 * vnoise(col, bo, 0.14, 71) + 0.4 * vnoise(col, bo, 0.045, 73), 0, 1) if fallen else 0.0   # in tongues
        ell = np.maximum(L * (0.04 + 0.32 * fing ** 2.5 + 1.5 * drip + 0.9 * wash), 0.6)[None, :]
        dy = (yy + 0.5 - ys)
        if G["hz"][i]:                                    # from the crack's own wandering line, not a ruled one
            bo2 = G["bar"][i] * 1.37
            off = (CRACK_WOB[0] * gnoise(col, bo2, CRACK_WOB[1], 31) + CRACK_WOB[2] * vnoise(col, bo2, CRACK_WOB[3], 37)
                   + BAR_OFF[0] * (2.0 * _hash(np.array([G["bar"][i]], np.float64), np.array([7.0]), 97)[0] - 1.0)
                   + BAR_OFF[1] * gnoise(col, bo2, BAR_OFF[2], 99)) * ppm
            dy = dy - off[None, :]
        op = op * float(np.clip(age / BLEED_RAMP, 0.15, 1.0))
        a = op * np.clip(0.30 + 0.60 * fing + 0.5 * drip + 0.25 * wash, 0, 1.3)[None, :] * np.clip(1.0 - dy / ell, 0, 1) ** 1.6 * (dy >= -0.5)
        a = a * (1.0 + 0.25 * vnoise(xm, ym, 0.006, 61))
        a = a * np.clip(np.minimum(xx + 1.0 - xa, xb - xx), 0, 1)        # the segment's ends, antialiased
        on = lab[ra:rb, ca:cb] == G["lab"][i]
        reach = np.cumprod(on | (dy < 0), axis=0).astype(bool) & on      # not past the first arris below
        a = np.clip(a, 0, 0.8) * reach
        if lw > 0:                                                       # soaked in round the crack, up and down
            blot = np.clip(0.35 + 1.1 * vnoise(col, bo, 0.16, 65) + 0.5 * vnoise(col, bo, 0.05, 69), 0, 1)   # in blotches
            wk = WICK[3] * op * (blot * np.clip(0.30 + 0.75 * fing, 0, 1.2))[None, :] * np.exp(-np.abs(dy) / (lw * (0.5 + blot[None, :])))
            wk = wk * (0.75 + 0.5 * vnoise(xm, ym, 0.012, 63)) * np.clip(np.minimum(xx + 1.0 - xa, xb - xx), 0, 1)
            a = np.maximum(a, np.clip(wk, 0, 0.7) * on)
        st[ra:rb, ca:cb] = np.maximum(st[ra:rb, ca:cb], a.astype(F32))


# ---- compositing -------------------------------------------------------------------------------------------------
C_BREAK = (0.50, 0.475, 0.435)        # the broken concrete's body, x its tone
C_PIT = (0.05, 0.046, 0.040)
C_HALO = (0.185, 0.090, 0.042)       # rust soaked into a break's floor, round its bars: darker and duller than a stain on paint


def layers(D):
    """A drawing as the generator's layer: the arrays the composite and the fine stage use."""
    return {"alpha": D["brk"], "tone": D["tone"], "cavity": D["cav"], "bar": D["bar"], "halo": D["halo"], "crack": D["crk"],
            "stain": D["stain"], "depth": D["dep"].astype(np.float16)}


def paint(A, Ls, body=None):
    """The layer over an albedo (linear RGB, any size): the rust bleed soaks into what is there, then the cracks, the
    broken concrete with its tone, the rust on its floor, the pits and shadows, the bars."""
    A = np.asarray(A, F32)
    st = np.clip(np.asarray(Ls["stain"], F32), 0, 1)[..., None]
    A = A * (1.0 + (np.array(C_STAIN_K, F32) - 1.0) * np.clip(1.8 * st, 0, 1))        # a thin stain tints what is there
    A = A + (np.array(C_STAIN_D, F32) - A) * np.clip((st - 0.30) / 0.55, 0, 1) * 0.8   # a dense one is dark red-brown
    A = A + (np.array(C_PIT, F32) - A) * np.clip(np.asarray(Ls["crack"], F32), 0, 1)[..., None]
    sub = np.array(C_BREAK, F32) * np.asarray(Ls["tone"], F32)[..., None]
    if body is not None:
        sub = sub * body
    brk = np.clip(np.asarray(Ls["alpha"], F32), 0, 1)[..., None]
    A = A + (sub - A) * brk
    A = A + (np.array(C_HALO, F32) - A) * (np.asarray(Ls["halo"], F32)[..., None] * brk) * 0.7
    A = A + (np.array(C_PIT, F32) - A) * np.clip(np.asarray(Ls["cavity"], F32), 0, 1)[..., None]
    A = A + (np.array(C_BAR, F32) - A) * np.clip(np.asarray(Ls["bar"], F32), 0, 1)[..., None]
    return A.astype(F32)


def save(S, path):
    import gzip
    import pickle
    keep = dict(S)
    with gzip.open(path, "wb", compresslevel=3) as f:
        pickle.dump(keep, f, protocol=4)


def load(path):
    import gzip
    import pickle
    with gzip.open(path, "rb") as f:
        return pickle.load(f)


# ---- measures ----------------------------------------------------------------------------------------------------
def stats(S, V):
    """Lengths (m) of bar by kind: all, cracked (cover on), fallen; for calibration and the gate."""
    G, ppm = S["seg"], S["ppm"]
    ln = (G["b"] - G["a"]) / ppm
    o = {}
    for name, kid in KIND_ID.items():
        m = G["kind"] == kid
        for label, mm in (("roof", m & G["roof"]), ("thin", m & G["thin"] & ~G["roof"]), ("wall", m & ~G["thin"] & ~G["roof"])):
            tot = float(ln[mm].sum())
            if tot <= 0:
                continue
            o[name + "/" + label] = {"m": round(tot, 1), "cracked": round(float(ln[mm & (G["tau_c"] <= V) & (G["tau_s"] > V)].sum()) / tot, 4),
                                     "fallen": round(float(ln[mm & (G["tau_s"] <= V)].sum()) / tot, 4),
                                     "depassivated": round(float(ln[mm & (G["t_dep"] <= 60.0 + V)].sum()) / tot, 3)}
    return o
