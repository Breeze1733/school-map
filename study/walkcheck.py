"""Check the deck and relief raster, approach routes and traced shorelines."""

import sys

sys.path.insert(0, ".")
from bridges import *
from lakeside import bridge, pavilion
import cv2

from navigation import ambient, nav, height

assert np.array_equal(cv2.imread("web/ground.png", cv2.IMREAD_GRAYSCALE), ambient)
field = cv2.merge([ambient, nav, height])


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


ok = [
    samples("south", [southXY(s, 0) for s in np.arange(0.25, 139.6, 0.2)]),
    samples("north", [northXY(s, 0) for s in np.arange(north_start + 0.25, north_end, 0.2)]),
]
# Test both stair lanes, the bicycle channel and both curb approaches.
for t in (-2.1, 0, 2.1):
    ok.append(
        samples("south west", [southXY(s, t) for s in np.arange(south_end - 1, south_foot - 0.2, 0.12)])
    )
    ok.append(
        samples("north west", [northXY(s, t) for s in np.arange(north_end - 1, north_foot - 0.2, 0.12)])
    )
    for xy0, start, end in [(southXY, 0, south_foot), (northXY, north_start, north_foot)]:
        for s, d in [(start, 1), (end, -1)]:
            route = [xy0(s + d * u, t) for u in np.arange(-4.0, 4.1, 0.125)]
            px = np.rint(np.array(route) * [2, -2] + [1800, 2070]).astype(int)
            g = field[px[:, 1], px[:, 0]]
            assert g[0, 1] == 0 and g[-1, 1] == 24, (s, t, g[0], g[-1])
            assert not np.isin(g[:, 1], [98, 255]).any()
            assert np.max(np.abs(np.diff(g[:, 2].astype(float)))) <= 10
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

# Walk from the stage through both stair aisles and up the centre bank of seats.
for deg in (251, 341, 300):
    a = radians(deg)
    samples_b11 = np.array(
        [ground_sample(153.44 + r * cos(a), 401.26 + r * sin(a)) for r in np.arange(0, 14.36, 0.08)]
    )
    nav, z = samples_b11.T
    assert not np.isin(nav, [98, 255]).any()
    assert z[0] <= 0.31 and 1.8 <= max(z) <= 2.0
    assert np.abs(np.diff(z)).max() < 0.35
    print("B11", deg, len(z), "samples, largest rise", np.abs(np.diff(z)).max())

for x, y, minimum in [(-282, 77, 1), (-231, 302, 0.8), (-228, 329, 1.2), (-122, 240, 0.75)]:
    nav, z = ground_sample(x, y)
    assert nav == 0 and minimum <= z < 1.8
    print("bank", x, y, z)

# Follow the landing from below and check the adjacent sloping walkway.
for x in (141, 142.5, 144, None):
    ys = np.arange(403.8 if x is None else 410, 426, 0.1)
    ramp = x is None
    route = [(151.68 + (y - 404.19) * 0.344 if ramp else x, y) for y in ys]
    nav, z = np.array([ground_sample(*p) for p in route]).T
    assert (nav == 0).all() and z[0] <= 0.31 and 1.85 <= z[-1] <= 1.95
    assert np.abs(np.diff(z)).max() < (0.06 if ramp else 0.36)
    print("B11 approach", "slope" if ramp else x, len(z), "samples")

# Verify the source arcs independently of the treads' estimated heights.
for index in range(39839, 39845):
    radius = 14.51 if index < 39842 else 10.03
    error = max(abs(hypot(x - 153.44, y - 401.26) - radius) for x, y in points(index))
    assert error < 0.01
    print("B11", index, "radial difference to sheet", round(error, 4))

from roadside import crossing_sites

# Test landing on the stripe centre line from one kerb to the other.
for idx, x, y, a, w, d in crossing_sites():
    offsets = [xy(0, t, a) for t in np.linspace(-w / 2, w / 2, 37)]
    section = [ground_sample(x + u, y + v) for u, v in offsets]
    assert all(nav == 0 and z < 0.3 for nav, z in section), (idx, x, y, section)
    print("crossing", idx, round(x, 1), round(y, 1), len(section), "samples")

from bridgeheads import entrances

for x, y, a, w in entrances():
    for lane in (-1.5, 0, 1.5):
        offsets = [xy(lane, t, a) for t in np.arange(-w / 2 - 3, w / 2 + 3, 0.125)]
        nav, z = np.array([ground_sample(x + u, y + v) for u, v in offsets]).T
        print("Bridge crossing", round(x), lane, len(z), z.min(), z.max(), np.abs(np.diff(z)).max())
        assert (nav == 0).all() and min(z[0], z[-1]) >= 0.15 and z[len(z) // 2] < 0.05
        assert np.abs(np.diff(z)).max() < 0.12

# The three side steps belong only to the road-facing edge. The
# continuation towards the dormitories descends gradually on all lanes.
for lane in (-2, 0, 2):
    route = [south_exit_xy(u, lane) for u in np.arange(0.5, 11, 0.1)]
    nav, z = np.array([ground_sample(*p) for p in route]).T
    assert (nav == 0).all() and abs(z[0] - south_base) < 0.03 and z[-1] <= 0.26
    assert np.max(np.abs(np.diff(z))) < 0.11
    route = [southXY(south_foot + 2 + lane * 0.55, v) for v in np.arange(3, 7, 0.1)]
    nav, z = np.array([ground_sample(*p) for p in route]).T
    assert (nav == 0).all() and abs(z[0] - south_base) < 0.03 and z[-1] <= 0.26
    assert np.max(np.abs(np.diff(z))) <= 0.31 and np.all(np.diff(z) <= 0.01)
print("D4 entrance: sloping pavement and roadside steps")

# The west stair runs straight out onto the square on the same axis.
# Check both the raster and actual bridge solids, including the former spur.
from bridgeheads import plaza_exit, paving
from field_details import second_xy

aprons = paving()
west_routes = []
for s in court_row:
    assert ground_sample(*northXY(s, 3.25))[0] == 255
for s in np.arange(north_foot + 0.5, 180, 0.1):
    for lane in (-2.1, 0, 2.1):
        assert ground_sample(*northXY(s, lane))[0] == 0, (s, lane)

for lane in (-1.5, 0, 1.5):
    # Start the ground check half a metre beyond the last riser so
    # the nearest raster cell is clear of the stair in all three lanes.
    foot = northXY(north_foot + 0.5, lane)
    forward = northXY(north_foot + 25, lane)
    assert aprons.covers(L([foot, forward]))
    # Hold the heading from the bridge all the way across the apron.
    line_out = L([northXY(north_end - 1, lane), forward])
    start_ground = round(line_out.project(Point(foot)) / 0.1)
    route = [line_out.interpolate(d).coords[0] for d in np.arange(0, line_out.length, 0.1)]
    west_routes.append(route)
    levels = [ground_sample(x, y) for x, y in route]
    assert all(k in (24, 0) for k, _ in levels)
    assert abs(levels[0][1] - north_top) < 0.04
    assert all(k == 0 and 0.14 < h < 0.31 for k, h in levels[start_ground:])
    assert all(-0.46 <= z - h <= 0.11 for (_, h), (_, z) in zip(levels, levels[1:]))
    print("North stairs straight onto the square", lane, len(route), "samples")

    # Independently verify access to the facade from within the square.
    square = L([northXY(136, lane), northXY(136, 6), northXY(133 + lane, 12), northXY(132 + lane, 17)])
    assert aprons.covers(square)
    entrance = L([*square.coords, second_xy(5.4 + lane, -3.95)])
    approach = [entrance.interpolate(d).coords[0] for d in np.arange(0, entrance.length, 0.1)]
    approach.append(entrance.coords[-1])
    west_routes.append(approach)
    entry_levels = [ground_sample(*p) for p in approach]
    assert all(k == 0 and 0.14 < h < 0.31 for k, h in entry_levels)
    assert ground_sample(*second_xy(5.4, -1))[0] == 255

    # Test all the way out to each road. Check paving coverage as well as
    # height, since bare grass can have the same raster value as a footway.
    for name, points0, exit0 in [
        (
            "tennis",
            [northXY(north_start, lane), (-129, 486 + lane), (-109, 478 + lane), (-94, 474 + lane)],
            list(entrances())[-1],
        ),
        ("plaza", [northXY(north_foot, lane), (-321, 549 + lane), (-339, 555 + lane)], plaza_exit()),
    ]:
        x, y, a, w = exit0
        points0.extend([tuple(np.add((x, y), xy(lane, d, a))) for d in (w / 2 + 3.4, w / 2, 0)])
        path0 = L(points0)
        assert aprons.covers(path0), (name, path0.difference(aprons))
        row = [ground_sample(*path0.interpolate(d).coords[0]) for d in np.arange(0, path0.length, 0.125)]
        assert all(k in (0, 24) for k, _ in row)
        assert row[-1] == (0, 0)
        assert max(abs(h - z) for (_, h), (_, z) in zip(row, row[1:])) <= 0.16
        print("North approach", name, lane, len(row), "samples")

# Follow the new bridge through both turns and across the west landing.
from yunlake import centre, span, pits
from library import HEIGHT, FRONT, REAR_ROOF, SKYLIGHT, PORTICO, APRON, THRESHOLD, stair_slabs, paving
import gzip
import json

for index in (40519, 40520, 40521, 40522, 40523, 38746):
    assert L(points(index)).difference(span.boundary.buffer(0.015)).is_empty, index
for offset in (-1.3, 0, 1.3):
    path = centre.offset_curve(offset) if offset else centre
    route = [path.interpolate(t).coords[0] for t in np.arange(0, path.length, 0.125)]
    nav, z = np.array([ground_sample(*p) for p in route]).T
    assert (nav == 24).all() and np.abs(np.diff(z)).max() < 0.15
    print("Yun Lake bridge", offset, len(route), "samples")


def check_stairs(label, route, minimum, maximum):
    nav, z = np.array([ground_sample(*p) for p in route]).T
    assert (nav == 0).all() and min(z) <= minimum and max(z) >= maximum, label
    assert np.abs(np.diff(z)).max() < 0.5, label
    print(label, len(route), "samples", round(min(z), 2), round(max(z), 2))


for y in (165, 230, 345):
    check_stairs(f"Yun Lake bank {y}", [(x, y) for x in np.arange(13.25, 17, 0.125)], 0.26, 0.59)
for v in (-5.8, 0, 5.8):
    check_stairs(f"Library {v}", [xy(-u, v, A) for u in np.arange(52, 69, 0.125)], 2, 6)
a, b = points(36773)
direction = atan2(a[1] - b[1], a[0] - b[0])
offsets = [xy(t, -2.29, direction) for t in np.arange(0.4, 9.1, 0.125)]
check_stairs("Music hall", [(b[0] + u, b[1] + v) for u, v in offsets], 0.5, 3)
assert all(ground_sample(*column)[0] == 255 for column in PORTICO)
for index, radius in [(36602, FRONT), (36798, REAR_ROOF), (36857, SKYLIGHT[0]), (36860, SKYLIGHT[1])]:
    delta = max(abs(hypot(x, y) - radius) for x, y in points(index))
    print("Library", index, "radial difference to sheet", round(delta, 4))
    assert delta < 0.03


def body_clearance(triangle, point, floor):
    # Clip to walking height before projecting. A slanted roof support can
    # pass over a shoulder even though its base is far outside the lane.
    lo, hi = floor + 0.38, floor + 2.05
    corners = [a[:2] for a in triangle if lo <= a[2] <= hi]
    for a, b in zip(triangle, np.roll(triangle, 1, axis=0)):
        for h in (lo, hi):
            if min(a[2], b[2]) < h < max(a[2], b[2]):
                corners.append(mix(a[:2], b[:2], (h - a[2]) / (b[2] - a[2])))
    return sh.convex_hull(sh.multipoints(corners)).distance(Point(point))


with gzip.open("web/campus.gz") as f:
    meta = json.loads(f.read(int.from_bytes(f.read(4), "little")))
    # Check the final exported solids, including caps, braces and piers. No
    # low projection may reach the carriageway in either direction.
    # In each exported deck the wheel ramp is a single sloping quad
    # per flight. Its vertical span exceeds any one bay on the long approach.
    ramps = {
        "deck/南天桥": (south_steps, south_channel, 6.1, south_base, 4),
        "deck/北天桥": (north_steps, north_channel, north_top, 0.2, north_width),
    }
    library_checked = False
    verified = set()
    for name, n, nf in meta["mesh"]:
        if name == "block/图书馆":
            # A raster alone cannot detect a buried first tread or a void
            # between the two runs. Inspect the exported stone top faces.
            xyz = np.frombuffer(f.read(12 * n), "<f4").reshape(-1, 3)
            faces = np.frombuffer(f.read(16 * nf), "<u4").reshape(-1, 4)
            slabs = xyz[faces[faces[:, 3] == meta["colors"].index(paving), :3]]
            tops = slabs[(np.ptp(slabs[:, :, 2], axis=1) < 0.001) & (slabs[:, 0, 2] > APRON)]
            along = tops[:, :, :2] @ np.array(xy(-1, 0, A))
            prev = APRON
            for a, b, z in sorted(stair_slabs()):
                assert 0 <= z - prev < 0.17 and (z > prev or b - a > 1)
                match = np.isclose(along.min(axis=1), a) & np.isclose(along.max(axis=1), b)
                assert np.count_nonzero(match & np.isclose(tops[:, 0, 2], z)) == 2
                prev = z
            assert np.isclose(prev, THRESHOLD)
            library_checked = True
            continue
        if name not in ramps and not name.startswith("viaduct/"):
            f.seek(12 * n + 16 * nf, 1)
            continue
        xyz = np.frombuffer(f.read(12 * n), "<f4").reshape(-1, 3)
        ids = np.frombuffer(f.read(16 * nf), "<u4").reshape(-1, 4)[:, :3]
        tris = xyz[ids]
        if name in ramps:
            counts, width, top, bottom, half_span = ramps.pop(name)
            count = len(counts)
            slopes = tris[np.ptp(tris[:, :, 2], axis=1) > 1]
            assert len(slopes) == count * 2, name
            assert np.isclose(slopes[:, :, 2].max(), top) and np.isclose(slopes[:, :, 2].min(), bottom)
            # Each triangle has a horizontal edge across the central strip.
            edges = slopes - np.roll(slopes, 1, axis=1)
            cross = edges[abs(edges[:, :, 2]) < 1e-5]
            assert len(cross) == len(slopes)
            assert np.allclose(np.linalg.norm(cross, axis=1), width, atol=0.002)
            levels = np.unique(slopes[:, :, 2])
            assert len(levels) == count + 1
            # Each tread is two horizontal triangles per side. Separate
            # them from full-width landings by the two short triangle legs.
            flat = tris[np.ptp(tris[:, :, 2], axis=1) < 1e-5]
            legs = np.sort(np.linalg.norm(flat - np.roll(flat, 1, axis=1), axis=2), axis=1)
            steps = flat[(legs[:, 0] < 0.5) & np.isclose(legs[:, 1], half_span - width / 2, atol=0.002)]
            assert len(steps) == 4 * sum(counts), name
            for nsteps, hi, lo in zip(counts, levels[:0:-1], levels[-2::-1]):
                treads = steps[(steps[:, 0, 2] <= hi) & (steps[:, 0, 2] > lo)]
                heights, multiplicity = np.unique(treads[:, 0, 2], return_counts=True)
                assert len(heights) == nsteps and (multiplicity == 4).all(), (name, heights)
                assert np.allclose(heights[::-1], np.linspace(hi, lo, nsteps, endpoint=False), atol=1e-5)
            print(name, counts, "model steps, centre strip", width, "m")
            continue
        low = tris[tris[:, :, 2].min(axis=1) < 4.9, :, :2]
        footprint = sh.convex_hull(sh.multipoints(low))
        assert not sh.intersects(drive, footprint).any(), name
        if name == "viaduct/北天桥":
            # Walking heights alone miss posts and railings. Check the
            # actual solids above each route, including the wheel ramp.
            low_z = tris[:, :, 2].min(axis=1)
            high_z = tris[:, :, 2].max(axis=1)
            envelopes = sh.convex_hull(sh.multipoints(tris[:, :, :2]))
            tree = sh.STRtree(envelopes)
            for route in west_routes:
                levels = np.array([ground_sample(x, y)[1] for x, y in route])
                steps, faces = tree.query(sh.points(route), predicate="dwithin", distance=0.24)
                hits = (high_z[faces] > levels[steps] + 0.38) & (low_z[faces] < levels[steps] + 2.05)
                for i, face in zip(steps[hits], faces[hits]):
                    clearance = body_clearance(tris[face], route[i], levels[i])
                    assert clearance > 0.24, (route[i], levels[i], tris[face], clearance)
            print("North stairs and ground route to the square are clear")
            gap = P([northXY(s, t) for s, t in [(104, 5), (123, 5), (123, 20), (104, 20)]])
            assert not sh.intersects(gap, envelopes).any(), "Bridge branches over the canteen forecourt"
            for s in range(106, 123):
                for t in range(6, 19):
                    assert ground_sample(*northXY(s, t))[0] != 24
            print("No elevated spur between the north bridge and canteen")
        verified.add(name)
    assert not ramps
    assert verified == {"viaduct/南天桥", "viaduct/北天桥"}
    print("Both road crossings clear below 4.90 m in model")
assert "二饭门前广场" in meta["tags"] and "北天桥二饭连廊" not in meta["tags"]
assert library_checked
assert meta["tags"]["图书馆"][2] == HEIGHT == 40.1
trees3d = np.array(
    [
        (x, y, z)
        for name, group in meta["instances"].items()
        if name.startswith("trees/")
        for x, y, z, *_ in group
    ]
)
assert len(pits) == 26
for index in pits:
    heart = shape(index).centroid.coords[0]
    assert np.linalg.norm(trees3d[:, :2] - heart, axis=1).min() < 0.05, index
print("Yun Lake tree pits", len(pits))

# A4 has two flights north of the entrance, split into three aisles.
# The southern approach splits around an open lightwell. Each side stair
# descends in the opposite direction to the path across the upper deck.
from teaching import LANDING, NORTH_X, WELL, TOP, grade, ENTRY
from terrain import north_shore

for left, right in zip(NORTH_X, NORTH_X[1:]):
    x = (left + right) / 2
    route = [(x, y) for y in np.arange(466, 451, -0.125)]
    check_stairs(f"A4 north {x:.2f}", route, 0.26, ENTRY - 0.05)
    levels = [ground_sample(x, y)[1] for y in np.arange(LANDING[0] + 0.28, LANDING[1] - 0.28, 0.1)]
    assert max(levels) - min(levels) < 0.01 and 2.4 < min(levels) < 2.7

for x in (-6, 7.8):
    route = [(x, y) for y in np.arange(361, 414.75, 0.125)]
    check_stairs(f"A4 south {x}", route, 0.26, ENTRY - 0.05)
    assert not L(route).intersects(WELL)
assert ground_sample(*WELL.centroid.coords[0])[0] == 255
for x in (-22.1, 24):
    route = [(x, y) for y in np.arange(385.5, 397, 0.125)]
    check_stairs(f"A4 side {x}", route, 0.26, 3.76)
    assert ground_sample(*route[0])[1] > ground_sample(*route[-1])[1]
assert meta["tags"]["A5"][2] == TOP == 53.75
assert meta["tags"]["A4 西翼"][2] < 10
shore_samples = sh.line_interpolate_point(north_shore, np.arange(0, north_shore.length, 0.25))
assert sh.distance(water.boundary, shore_samples).max() < 0.012
for index in range(39427, 39436):
    pit = shape(index)
    assert pit.disjoint(water)
    assert ground_sample(*pit.centroid.coords[0])[0] == 255
    x, y = pit.centroid.coords[0]
    assert np.linalg.norm(trees3d - (x, y, grade(x, y) + 0.268), axis=1).min() < 0.02
print("Yun Lake north bank", len(shore_samples), "samples, 9 tree pits")
