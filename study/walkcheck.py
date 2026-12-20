"""Check that deck/ matches the raster and both bridge paths can be followed."""

import sys

sys.path.insert(0, ".")
from bridges import *
import cv2

field = cv2.imread("web/ground.png")


def samples(name, pts):
    arr = np.array(pts)
    px = np.rint(arr * [2, -2] + [1800, 2070]).astype(int)
    g = field[px[:, 1], px[:, 0]]
    z = g[:, 2].astype(float) * 0.05
    err = np.where((g[:, 1] != 24) & (np.arange(len(z)) > 3) & (np.arange(len(z)) < len(z) - 4))[0]
    print(
        name,
        len(z),
        "samples",
        z.min(),
        z.max(),
        "largest rise",
        np.abs(np.diff(z)).max(),
        "off deck",
        len(err),
        arr[err[:2]],
    )
    return len(err) == 0 and np.abs(np.diff(z)).max() < 0.55


def nflight(pts):
    return [northXY(*mix(a, b, f)) for a, b in zip(pts, pts[1:]) for f in np.arange(0, 1, 0.02)]


ok = [
    samples("south", [southXY(s, 0) for s in np.arange(0.25, 139.6, 0.2)]),
    samples("north", [northXY(s, 0) for s in np.arange(0.25, 121.5, 0.2)]),
    samples("east", nflight([(28.3, 0), (28.3, -16.52), (25.9, -22.8)])),
    samples("west", nflight([(117.7, 0), (117.7, -14.8), (132.3, -14.8)])),
]
ok.append(samples("E1", [(161.5, y) for y in np.arange(795.88, 806.2, 0.126)]))
ok.append(samples("store", [(-386.45, y) for y in np.arange(530.05, 520.53, -0.12)]))
ok.append(samples("B2", [xy(372, -62.41 + v, A) for v in np.arange(7.12, 2.6, -0.12)]))
assert all(ok)
