"""Cache public Mapzen Terrarium elevation tiles and reconstruct the Shenzhen skyline."""

from pathlib import Path
from io import BytesIO
from PIL import Image
import numpy as np
import requests
from concurrent.futures import ThreadPoolExecutor

sources = [
    "https://s3.amazonaws.com/elevation-tiles-prod/terrarium",
    "https://elevation-tiles-prod.s3.amazonaws.com/terrarium",
]
cache = Path("references/terrain")
cache.mkdir(exist_ok=True, parents=True)


def tile(xy):
    x, y = xy
    p = cache / f"terrain-12-{x}-{y}.png"
    if p.exists():
        return
    for root in sources:
        try:
            r = requests.get(f"{root}/12/{x}/{y}.png", timeout=22)
            r.raise_for_status()
            im = Image.open(BytesIO(r.content))
            assert im.size == (256, 256)
            p.write_bytes(r.content)
            print(p.name, flush=True)
            return
        except Exception as e:
            print(e)
    raise RuntimeError(f"Tile {x}/{y} unavailable")


def create():
    # Three columns, three rows cover 9km around all three campuses.
    xx = range(3343, 3346)
    yy = range(1783, 1786)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(tile, [(x, y) for x in xx for y in yy]))
    a = np.vstack(
        [
            np.hstack(
                [np.asarray(Image.open(cache / f"terrain-12-{x}-{y}.png"), dtype=np.float32) for x in xx]
            )
            for y in yy
        ]
    )
    z = a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256 - 32768
    np.savez_compressed(cache / "shenzhen.npz", z=np.clip(z, 0, 950))
    print("Original elevation range", z.min(), z.max())


if __name__ == "__main__":
    create()
