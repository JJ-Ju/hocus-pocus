"""slice_agetex.py - a tiling noise sheet the aged materials break their masks up with.
R: soft blotches (growth, dirt). G: fine speckle (moss against film, rust grain). B: vertical streaks (rust runs).
python slice_agetex.py -> tex/age_noise.png (512 px, tiles; linear data)"""
import numpy as np
from PIL import Image
N = 512
r = np.random.default_rng(41)
ky, kx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing="ij")
k = np.hypot(kx, ky)


def field(w):
    f = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * w).real
    rank = np.argsort(np.argsort(f.ravel())).reshape(N, N)       # flat histogram: thresholds mean a share of the area
    return rank / (N * N - 1.0)


R = field(1.0 / (1.0 + k) ** 1.8)
G = field(np.exp(-(k / 90.0) ** 2) * (k / 20.0) / (1.0 + (k / 20.0) ** 2))
B = field(np.exp(-(ky / 2.5) ** 2) / (1.0 + np.abs(kx)) ** 0.7)
Image.fromarray((255 * np.stack([R, G, B], -1) + 0.5).astype(np.uint8)).save("D:/HocusPocus-work/slice/tex/age_noise.png")
print("wrote tex/age_noise.png")
