"""slice_tile.py - the broken-concrete tile (wx_concrete 'broken': a fracture through the concrete, aggregate cut
through) as engine textures: albedo (sRGB) for a fresh break and for an old, rust-soaked spall floor, and a normal map.
1.024 m per tile. python -I slice_tile.py <out dir>"""
import os
import sys

import numpy as np
from PIL import Image

RF = "D:/HocusPocus-work/scratchpad/roundF"
sys.path.insert(0, RF + "/wxo")
import wx_concrete as wc  # noqa: E402
import wx_struct as ws  # noqa: E402

out = sys.argv[1]
st = wc.stack("broken", RF + "/wxi/_detail_cache")          # albedo multiplier RGB, height m, cavity
mult, h, cav = st[..., :3], st[..., 3], st[..., 4]


def srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * a ** (1 / 2.4) - 0.055)


body = np.array(ws.C_BREAK, np.float32)
fresh = body * 0.78 * mult * (1.0 - 0.35 * cav)[..., None]                    # a new break: light, a little warm
old = body * 0.36 * mult * (1.0 - 0.45 * cav)[..., None]                      # an old spall floor: wet, dirty ...
old = old + (np.array(ws.C_HALO, np.float32) - old) * 0.30                    # ... and soaked with rust round its bars
Image.fromarray((255 * srgb(fresh) + 0.5).astype(np.uint8)).save(os.path.join(out, "broken_albedo.png"))
Image.fromarray((255 * srgb(old) + 0.5).astype(np.uint8)).save(os.path.join(out, "spall_albedo.png"))
gy, gx = np.gradient(np.pad(h, 1, mode="wrap"), 0.001)                         # 1 mm per pixel; the tile wraps
gx, gy = gx[1:-1, 1:-1], gy[1:-1, 1:-1]
n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
N = np.stack([0.5 + 0.5 * n[..., 0], 0.5 - 0.5 * n[..., 1], 0.5 + 0.5 * n[..., 2]], -1)
Image.fromarray((255 * np.clip(N, 0, 1) + 0.5).astype(np.uint8)).save(os.path.join(out, "broken_normal.png"))
print("tiles", fresh.shape, "fresh mean", fresh.reshape(-1, 3).mean(0).round(3), "old mean", old.reshape(-1, 3).mean(0).round(3))
