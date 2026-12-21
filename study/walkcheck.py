"""Check the deck and relief raster, approach routes and traced shorelines."""

import sys

sys.path.insert(0, ".")
from bridges import *
from lakeside import bridge, pavilion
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

# The island path is a narrow dog-leg. Test the interpolated route, including
# the corners and both landings, instead of checking only the end points.

island_route = [bridge.interpolate(d).coords[0] for d in np.arange(0.1, bridge.length, 0.15)]
assert samples("Qin Lake footbridge", island_route)
assert samples("Yifang Pavilion", [(pavilion[0] + t, pavilion[1]) for t in np.arange(-3, 3, 0.1)])
assert isle.contains(Point(bridge.coords[-1]))
assert not water.contains(Point(bridge.coords[0]))
assert water.is_valid and water.intersection(drive).area < 0.001
# A regression against the input sheet only. This does not measure real-world accuracy.
for name, shore in [("Qin west", L(points(42901))), ("Island", isle.exterior), ("Moon", moon.exterior)]:
    pts = sh.line_interpolate_point(shore, np.arange(0, shore.length, 1))
    error = sh.distance(pts, water.boundary)
    print(name, len(pts), "samples, mean / max distance to sheet (m)", error.mean(), error.max())
    assert error.max() < 0.02
assert max(water.boundary.distance(Point(p)) for p in qin_bank) < 0.02


def ground_sample(x, y):
    b, nav, h = field[round(2070 - 2 * y), round(1800 + 2 * x)]
    return int(nav), h * 0.05


for basin in [moon, east_pond, cove]:
    assert ground_sample(*basin.representative_point().coords[0])[0] == 98
for x, y, low, high in [(0, 612, 9, 10), (-118, -44, 5, 6), (-338, -86, 3, 4)]:
    nav, z = ground_sample(x, y)
    assert low <= z <= high and nav != 24
    print("relief", x, y, z)

# The graduate terrace is continuous ground rather than a bridge. Sample
# across both flights at centre and either side, including both approaches.
for x in (332, 334, 336):
    stairs = np.array([ground_sample(x, y) for y in np.arange(812, 849, 0.125)])
    nav, z = stairs.T
    assert not np.isin(nav, [98, 255]).any()
    assert z[0] < 0.3 and z[-1] < 0.3 and 2.85 < max(z) < 3
    assert np.abs(np.diff(z)).max() < 0.35
    print("E2/E3", x, len(z), "samples, largest rise", np.abs(np.diff(z)).max())

from sports import tracks

# Compare sampled boundary lines to their source vertices, in sheet metres.
for x, y, a, half, radius, side, key in tracks:
    for index, offset in ([(44928, 1.22), (45014, 10.98)] if side < 0 else [(49233, 0), (49231, 12.16)]):
        local = [xy(u - x, v - y, -a) for u, v in points(index)]
        residual = max(abs(abs(u) - radius - offset) for u, _ in local)
        print(key, index, "lateral difference", residual)
        assert residual < 0.15
        assert not L(points(index)).intersects(drive)
    inner = L([(x + u, y + v) for u, v in [xy(0, -half, a), xy(0, half, a)]])
    assert inner.distance(drive) > radius
