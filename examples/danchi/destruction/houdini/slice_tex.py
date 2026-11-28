"""slice_tex.py - the bay's facade texture from a built weathering config, at the fine grid (wx_hires.compose).
Writes <out>_albedo.png (sRGB), <out>_normal.png (tangent space, green down), <out>.json (window, paint colour).
python -I slice_tex.py <build dir under roundF> <out prefix> [ppm]"""
import json
import os
import sys

import numpy as np
from PIL import Image

RF = "D:/HocusPocus-work/scratchpad/roundF"
sys.path.insert(0, RF + "/wxo")
os.environ.setdefault("WX_CROPS", RF + "/out/crops")
os.environ.setdefault("WX_DETAIL_CACHE", RF + "/wxi/_detail_cache")
os.environ.setdefault("WX_DATA", RF)
import wx_hires as wh  # noqa: E402

BOX = (330, 318, 642, 515)        # x0, y0, x1, y1 in plane pixels (50 px/m): the slice_plan window


def srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * a ** (1 / 2.4) - 0.055)


def main(build, out, ppm=400.0):
    d = RF + "/" + build
    res = wh.compose(d, "S_front", BOX, float(ppm))
    A = res["albedo"]
    Image.fromarray((255 * srgb(A) + 0.5).astype(np.uint8)).save(out + "_albedo.png")
    gx, gy = res["gx"], res["gy"]                      # the surface's slope (height per metre), x right and y down
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    N = np.stack([0.5 + 0.5 * n[..., 0], 0.5 - 0.5 * n[..., 1], 0.5 + 0.5 * n[..., 2]], -1)   # green down (DirectX)
    Image.fromarray((255 * np.clip(N, 0, 1) + 0.5).astype(np.uint8)).save(out + "_normal.png")
    # where the engine's material changes: R paint gone (bare concrete shows), G rust on the surface
    ex = res.get("extra") or {}
    z = np.zeros(A.shape[:2], np.float32)
    M = np.stack([np.clip(np.asarray(ex.get("peel_a", z), np.float32), 0, 1), np.clip(np.asarray(ex.get("rust_a", z), np.float32), 0, 1), z], -1)
    Image.fromarray((255 * M + 0.5).astype(np.uint8)).save(out + "_mask.png")
    wall = np.isin(res["cls"], (1, 2))
    paint = np.median(A[wall], 0) if wall.any() else np.array([0.6, 0.6, 0.57])
    json.dump({"build": build, "box_px": BOX, "ppm": ppm, "size_px": [int(A.shape[1]), int(A.shape[0])],
               "x0_m": (BOX[0] - 486) / 50.0, "y_top_m": (503 - BOX[1]) / 50.0, "w_m": (BOX[2] - BOX[0]) / 50.0, "h_m": (BOX[3] - BOX[1]) / 50.0,
               "paint_linear": [float(v) for v in paint]}, open(out + ".json", "w"), indent=1)
    print("wrote", out, A.shape, "paint", np.round(paint, 3))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 400.0)
