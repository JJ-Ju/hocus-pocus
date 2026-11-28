"""slice_plan_tex.py - a damage plan for the slice read off a built weathering texture's own height map.

For looks whose breaks were drawn before the structural plan existed (the worn building): wherever the texture
shows concrete broken away deeper than MIN_DEP, the geometry is carved to the same depth, so the solid and its
texture agree. Bars come from an existing plan (their set-out is the same in every plan); no clocks: a bar is
bared where the carve reaches it.

python -I slice_plan_tex.py <build dir under roundF> <bars plan.npz> <out.npz> [years the breaks have stood open]
"""
import os
import sys

import numpy as np

RF = "D:/HocusPocus-work/scratchpad/roundF"
sys.path.insert(0, RF + "/wxo")
os.environ.setdefault("WX_CROPS", RF + "/out/crops")
os.environ.setdefault("WX_DETAIL_CACHE", RF + "/wxi/_detail_cache")
os.environ.setdefault("WX_DATA", RF)
import wx_hires as wh  # noqa: E402

BOX = (330, 318, 642, 515)        # the slice_plan window (x0, y0, x1, y1 in plane pixels)
PPM = 200.0
MIN_DEP = 0.006                   # shallower than this is surface relief, not a break
MIN_AREA_PX = 300                 # 75 cm2: smaller pits stay in the normal map


def components(mask):
    """Connected patches (4-neighbour) by repeated spreading of the smallest index; fine for a few patches."""
    lab = np.where(mask, np.arange(1, mask.size + 1).reshape(mask.shape), 0)
    for _ in range(4000):
        m = lab.copy()
        for sl_a, sl_b in (((slice(1, None), slice(None)), (slice(None, -1), slice(None))),
                           ((slice(None, -1), slice(None)), (slice(1, None), slice(None))),
                           ((slice(None), slice(1, None)), (slice(None), slice(None, -1))),
                           ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))):
            a, b = m[sl_a], lab[sl_b]
            m[sl_a] = np.where((a > 0) & (b > 0), np.minimum(a, b), a)
        if (m == lab).all():
            break
        lab = m
    return lab


def main(build, bars_plan, out, years=6.0):
    B = np.load(bars_plan)
    res = wh.compose(RF + "/" + build, "S_front", BOX, PPM)
    h = np.asarray(res["height"], np.float64)
    if h.shape != B["dep"].shape:
        raise SystemExit("texture grid %s is not the plan's %s" % (h.shape, B["dep"].shape))
    concrete = B["lab"] > 0
    dep = np.where(concrete, np.clip(-h, 0.0, None), 0.0)
    lab = components(dep >= MIN_DEP)
    ids, n = np.unique(lab[lab > 0], return_counts=True)
    keep = np.isin(lab, ids[n >= MIN_AREA_PX])
    dep = np.where(keep, dep, 0.0).astype(np.float32)
    brk = keep.astype(np.float32)
    d = {k: B[k] for k in B.files}
    d.update(dep=dep, brk=brk, crk_w=np.zeros_like(dep), expo=np.where(keep, float(years), 0.0).astype(np.float32),
             seg_tau_c=np.full_like(B["seg_tau_c"], 1e9), seg_tau_s=np.full_like(B["seg_tau_s"], 1e9),
             meta=np.array([float(B["meta"][0]), 0.0] + [float(v) for v in B["meta"][2:]], np.float64))
    np.savez_compressed(out, **d)
    print("%s: %d breaks of %d kept, %.2f %% of the concrete, deepest %.0f mm" % (
        build, int((n >= MIN_AREA_PX).sum()), len(ids), 100.0 * keep.sum() / max(concrete.sum(), 1), 1000 * dep.max()))
    from PIL import Image
    Image.fromarray((255 * np.clip(dep / 0.04, 0, 1)).astype(np.uint8)).save(out.replace(".npz", "_dep.png"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 6.0)
