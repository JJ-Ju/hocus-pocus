"""slice_plan.py - the structural plan of one top-floor balcony bay, for the geometry slice.

Reads a round-O build's saved plan (struct_S_front.pkl.gz), re-runs its clocks at the wanted corrosion
(the plan is a pure function of the saved segments, their wetness and the seeds), and writes for the bay:
  seg_*   the bar segments in slice-local metres (x along the facade from the bay centre, y up from the
          top floor's floor level; the bars lie in the facade plane, `cover` + half a bar behind the face)
  dep     the depth (m) of fallen cover on a fine grid, as wx_struct.draw paints it
  brk, crk_w  coverage of fallen cover, crack width (mm)
python -I slice_plan.py <build> <corrosion> <V years vacant> <out.npz>
"""
import gzip
import json
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.environ.get("HOCUSPOCUS_REPO", "."), "examples/danchi/weathering/generator"))
import wx_struct as ws  # noqa: E402

REAL = "D:/HocusPocus-work/scratchpad/roundF/real/"
BAY = 1                      # the second unit bay from the west end
PPM = 200                    # the fine grid: 5 mm
MARGIN_PX = 6                # plane pixels kept round the bay (bars run on past a bay line)


def replan(S, cq):
    """The plan's clocks at another corrosion (as wx_struct.plan computes them)."""
    G = S["seg"]
    ppm = S["ppm"]
    H, W = S["shape"]
    par = dict(S["par"])
    par["cq"] = float(cq)
    par["T_cr"] = float(np.exp(np.log(ws.T_CRACK[0]) * (1 - cq) + np.log(ws.T_CRACK[1]) * cq))
    par["T_sp"] = tuple(float(np.exp(np.log(ws.T_SPALL[0][j]) * (1 - cq) + np.log(ws.T_SPALL[1][j]) * cq)) for j in (0, 1))
    x, y = G["x"], G["y"]
    iy, ix = np.clip(y.astype(int), 0, H - 1), np.clip(x.astype(int), 0, W - 1)
    wet = np.asarray(S["wet50"], np.float64)[iy, ix]
    xm, ym = x / ppm, y / ppm
    edge = G["kind"] < 5
    along = np.where(G["hz"], xm, ym)
    na = np.where(edge, along, xm)
    nb = np.where(edge, G["bar"] * 3.713, ym)
    C = ws.clocks(par, xm, ym, na, nb, G["thin"], wet, edge)
    G2 = dict(G)
    G2.update({"cover": C["cover"], "wet": C["wet"], "tau_c": C["tau_c"], "tau_s": C["tau_s"], "t_dep": C["t_dep"]})
    S2 = dict(S)
    S2["seg"], S2["par"] = G2, par
    S2["pieces"] = ws._pieces(S2, S2["key"])
    return S2


def main(build, cq, V, out):
    M = json.load(open(REAL + build + "/meta.json", encoding="utf-8"))["planes"]["S_front"]
    S = pickle.load(gzip.open(REAL + build + "/struct_S_front.pkl.gz", "rb"))
    if abs(S["par"]["cq"] - cq) > 1e-6:
        S = replan(S, cq)
    p0 = S["ppm"]
    c0, c1 = M["bay_cols"][BAY], M["bay_cols"][BAY + 1]
    r_floor = M["floor_rows"][2]                  # the top floor's floor level
    win = (318, c0 - MARGIN_PX, r_floor + 12, c1 + MARGIN_PX)     # roof parapet's top to under the balcony slab
    D = ws.draw(S, V, PPM, win, want=("brk", "bar", "crk"))
    G = S["seg"]
    cx = 0.5 * (c0 + c1)
    x, y = G["x"], G["y"]
    keep = (x > win[1]) & (x < win[3]) & (y > win[0]) & (y < win[2])
    hz = G["hz"][keep]
    a, b, fix = G["a"][keep], G["b"][keep], G["fix"][keep]
    # the bar's set-out error and slow bend, as draw() places it
    am0, am1 = a / p0, b / p0
    bo = G["bar"][keep] * 1.37
    off = ws.BAR_OFF[0] * (2.0 * ws._hash(G["bar"][keep].astype(np.float64), np.full(keep.sum(), 7.0), 97) - 1.0)
    bw0 = (off + ws.BAR_OFF[1] * ws.gnoise(am0, bo, ws.BAR_OFF[2], 99))       # metres
    bw1 = (off + ws.BAR_OFF[1] * ws.gnoise(am1, bo, ws.BAR_OFF[2], 99))
    px0 = np.where(hz, a, fix) / p0 + np.where(hz, 0.0, bw0)
    px1 = np.where(hz, b, fix) / p0 + np.where(hz, 0.0, bw1)
    py0 = np.where(hz, fix, a) / p0 + np.where(hz, bw0, 0.0)
    py1 = np.where(hz, fix, b) / p0 + np.where(hz, bw1, 0.0)
    to_x = lambda v: v - cx / p0
    to_y = lambda v: r_floor / p0 - v
    inner = np.where(G["line"][keep], 0.0, ws.DIA["mesh"])
    # how long each fallen place has stood open: the vacant years since the nearest fallen stretch of bar let go
    expo = np.zeros(D["dep"].shape, np.float32)
    fl = G["tau_s"][keep] <= V
    ii, jj = np.nonzero(D["brk"] >= 0.5)
    if fl.any() and ii.size:
        sx = np.concatenate([px0[fl], px1[fl], 0.5 * (px0[fl] + px1[fl])])
        sy = np.concatenate([py0[fl], py1[fl], 0.5 * (py0[fl] + py1[fl])])
        st = np.tile(G["tau_s"][keep][fl], 3)
        gx = win[1] / p0 + (jj + 0.5) / PPM
        gy = win[0] / p0 + (ii + 0.5) / PPM
        for c in range(0, ii.size, 20000):
            d2 = (gx[c:c + 20000, None] - sx[None, :]) ** 2 + (gy[c:c + 20000, None] - sy[None, :]) ** 2
            expo[ii[c:c + 20000], jj[c:c + 20000]] = V - st[np.argmin(d2, 1)]
    np.savez_compressed(
        out,
        seg_p0=np.stack([to_x(px0), to_y(py0)], 1), seg_p1=np.stack([to_x(px1), to_y(py1)], 1),
        seg_bar=G["bar"][keep], seg_kind=G["kind"][keep], seg_hz=hz, seg_dia=G["dia"][keep],
        seg_cover=G["cover"][keep] + inner, seg_tau_c=G["tau_c"][keep], seg_tau_s=G["tau_s"][keep],
        seg_thin=G["thin"][keep], seg_roof=G["roof"][keep], seg_wet=G["wet"][keep],
        dep=D["dep"].astype(np.float32), brk=D["brk"].astype(np.float32), crk_w=D["crk_w"].astype(np.float32),
        lab=D["lab"].astype(np.int32),
        expo=expo,
        # the grid: pixel (i, j) centre at local x = gx0 + (j + 0.5) / PPM, y = gy0 - (i + 0.5) / PPM
        grid=np.array([to_x(win[1] / p0), to_y(win[0] / p0), PPM], np.float64),
        meta=np.array([cq, V, c0, c1, r_floor], np.float64))
    fall = (G["tau_s"][keep] <= V)
    print("bay cols %d-%d, window %s, %d segments (%d fallen, %d cracked), grid %s, fallen cover %.1f %% of the concrete, "
          "deepest %.0f mm" % (c0, c1, win, keep.sum(), fall.sum(), ((G["tau_c"][keep] <= V) & ~fall).sum(), D["dep"].shape,
                               100.0 * (D["brk"] >= 0.5).sum() / max((D["lab"] > 0).sum(), 1), 1000 * D["dep"].max()))
    from PIL import Image
    im = np.clip(D["dep"] / 0.06, 0, 1)
    rgb = np.stack([np.where(D["lab"] > 0, 0.25 + 0.75 * im, 0.0)] * 3, -1)
    Image.fromarray((255 * rgb).astype(np.uint8)).save(out.replace(".npz", "_dep.png"))


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])
