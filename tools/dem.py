"""Bilinear interpolation in Web Mercator. Local models keep metres and the same origin as geo.py."""

import numpy as np
from functools import lru_cache


@lru_cache(maxsize=1)
def elevation_grid():
    return np.load("references/terrain/shenzhen.npz")["z"]


def heights(x, y, key="east"):
    if key == "east":
        a = np.radians(12)
        x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    elif key == "west":
        x, y = x - 1390, y - 390
    else:
        x, y = x - 720, y + 539
    lon = 113.946 + x / 102790
    lat = 22.59 + y / 110749
    u = (((lon + 180) / 360 * 4096) - 3343) * 256 - 0.5
    v = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) * 2048 - 1783) * 256 - 0.5
    g = elevation_grid()
    u, v = np.clip(u, 0, g.shape[1] - 1.001), np.clip(v, 0, g.shape[0] - 1.001)
    i, j = np.int32(u), np.int32(v)
    a, b = u - i, v - j
    return (1 - b) * ((1 - a) * g[j, i] + a * g[j, i + 1]) + b * ((1 - a) * g[j + 1, i] + a * g[j + 1, i + 1])
