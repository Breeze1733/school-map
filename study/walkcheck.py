"""Check the deck and relief raster, approach routes and traced shorelines."""

import sys

sys.path.insert(0, ".")
from bridges import *
import basketball
from lakeside import bridge, pavilion
import cv2

from navigation import ambient, nav, height, entry_grid, meta as campus
from grades import level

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
import sports_garden as garden
import sports_terrace as terrace
import stadium
import south_courts as south
import swimming
import tennis
import volleyball as volley
import west_courts as west
import dorm_courts as dorm
import hotel_sports as hotel
import table_tennis as tables
import c7_plaza as plaza
import badminton
import lecture_hall as lecture

# Check the actual half-metre raster after the upper floor and tree buffers.
# Each sample may span two risers. Compare absolute levels at cell centres.

entry_base = campus["grade"]["lectureEntry"]["base"]
for x in (46, 49, 52):
    ys = np.arange(98.5, 78, -0.5)
    route = np.column_stack((np.full_like(ys, x), ys))
    states, offsets = np.array([ground_sample(*point) for point in route]).T
    assert not states.any(), (x, ys[states != 0])
    z = offsets + level(entry_grid, route) - entry_base
    steps = np.ceil((lecture.FOOT - ys) / lecture.RUN).clip(0, lecture.COUNT)
    rigid = ys <= lecture.FRONT
    assert np.max(np.abs(z[rigid] - steps[rigid] * lecture.RISE)) <= 0.026
    assert np.max(np.abs(np.diff(z[~rigid]))) < 0.09
    assert np.max(np.abs(np.diff(z))) <= 0.351
for p in [(43, 84), (55, 84), (49, 77.5), (55, 90)]:
    assert ground_sample(*p)[0] == 255
print("Lecture entrance: three lanes from shore to doors, both rails and side wall blocked")


# The upper storey projects beyond the low wall. No fictitious step
# between the terrain and the open strip under the cantilever.
for x in (60, 80, 90, 108):
    assert ground_sample(x, 88)[0] == 255
    for y in np.arange(89, 94, 0.5):
        assert ground_sample(x, y)[0] == 0, (x, y)
    assert ground_sample(x, 90)[1] == 0
print("Lecture north setback open to grade at four sections")


# All the wells and all three pieces of each setting block walking.
for obstacle in [*plaza.WELLS, *(item for group in plaza.SETTINGS for item in group)]:
    assert ground_sample(*obstacle.centroid.coords[0])[0] == 255

# Cross each of the three unoccupied bays between the paired trees.
# Include the through routes and both connections to adjoining paving.
routes = [
    [(-580, 341), (-576, 341), (-576, 348), (-550, 348)],
    [(-574, 329.5), (-536, 329.5), (-536, 294)],
    [(-574, 338), (-539, 338)],
    *[[(x, 322), (x, 345)] for x in (-566, -556.5, -547)],
    *[[(x, 338), (x, 345)] for x in (-571, -542.5)],
    [(-552, 329.5), (-552, 338)],
]
for route in routes:
    for start, end in zip(route, route[1:]):
        for x, y in np.linspace(start, end, 1 + int(np.linalg.norm(np.subtract(start, end)) * 2)):
            code, h = ground_sample(x, y)
            expected = badminton.FLOOR + dorm.C7.offset(x) if x < dorm.C7.right else plaza.FLOOR
            assert code == 0 and abs(h - expected) < 0.026, (x, y, code, h, expected)
print("C7 plaza: 24 wells, 9 seating groups, 3 open bays and both approaches")

# Cross both ends of every C10 bay, walk between each pair of tables,
# then continue east between the two existing roadside wells.
for x in tables.XS:
    for dx in (-0.55, 0, 0.55):
        for dy in (-1, 0, 1):
            assert ground_sample(x + dx, tables.Y + dy)[0] == 255
        for dy in (-2.5, 2.5):
            code, h = ground_sample(x + dx, tables.Y + dy)
            expected = tables.FLOOR + tables.offset(round(2 * (x + dx)) / 2)
            assert code == 0 and abs(h - expected) < 0.026, (x, dx, dy, code, h)
for a, b in zip(tables.XS, tables.XS[1:]):
    for x in np.linspace((a + b) / 2 - 0.4, (a + b) / 2 + 0.4, 3):
        for y in np.arange(462, 473, 0.25):
            assert ground_sample(x, y)[0] == 0, (x, y)
# The neighbouring badminton net ends beside the south walk.
assert ground_sample(-455, 462.5)[0] == 255
for y in (462.5, 469.5, 471.5):
    for x in np.arange(-454 if y == 462.5 else -455, -421, 0.25):
        assert ground_sample(x, y)[0] == 0, (x, y)
for y in (464.5, 465.0, 465.5, 466.0):
    for x in np.arange(-423, -411.75, 0.25):
        assert ground_sample(x, y)[0] == 0, (x, y)
for x, y in [(-413.48, 461.2), (-410.8, 469.1)]:
    assert ground_sample(x, y)[0] == 255, (x, y)
print("C10 tables: 6 obstacles, 5 aisles, both end walks and eastern link")

# Keep every south connector and both full north walks open between
# the court rows and the dormitories. Inspect the actual raster heights.
for row in dorm.ROWS:
    for gate, _ in row.gates:
        for offset in (-0.28, 0, 0.28):
            x = gate.centroid.x + offset
            for y in np.arange(gate.bounds[1] + 0.25, row.north - 0.2, 0.25):
                assert ground_sample(x, y)[0] == 0, (x, y)
    for y in (row.south + 0.7, row.north - 0.75):
        route = np.array([ground_sample(x, y) for x in np.arange(row.left + 0.5, row.right - 0.4, 0.25)])
        assert not route[:, 0].any()
        assert np.abs(np.diff(route[:, 1])).max() <= 0.051
    for x in row.xs:
        for d in (-2.5, 0, 2.5):
            assert ground_sample(x + d, row.y)[0] == 255
            for side in (-1, 1):
                nav_code, height_z = ground_sample(x + d, row.y + side * 3)
                assert nav_code == 0
                assert abs(height_z - 0.20 - row.offset(round((x + d) * 2) / 2)) < 0.026
print("C9/C11: 8 links, both north walks, 20 half-courts and 10 blocked nets")

for x, row, end in [(-475.59, dorm.C9, 477.04), (-577.38, dorm.C11, 475.72)]:
    for dx in (-1.5, 0, 1.5):
        for y in np.arange(row.north - 0.5, end - 0.25, 0.25):
            assert ground_sample(x + dx, y)[0] == 0, (x + dx, y)
print("C10/C11: both entrance aprons clear")

# Walk both approaches through each gap in the two hedge rows. The
# road-facing ends are just inside the kerbs, beyond the tree wells.
for row in dorm.COURTYARDS:
    for a, b in zip(row.xs, row.xs[1:]):
        lo, hi = (392.65, 411.25) if row is dorm.LANE else (row.south - 1.3, row.end + 1.3)
        for dx in (-0.3, 0, 0.3):
            x = (a + b) / 2 + dx
            for y in np.arange(lo, hi, 0.25):
                assert ground_sample(x, y)[0] == 0, (x, y)
    for x in row.xs:
        for dx in (-2.5, 0, 2.5):
            assert ground_sample(x + dx, row.y)[0] == 255
            for side in (-1, 1):
                code, h = ground_sample(x + dx, row.y + side * 3)
                assert code == 0
                assert abs(h - 0.20 - row.offset(round((x + dx) * 2) / 2)) < 0.026
for bed in dorm.beds():
    assert ground_sample(*bed.centroid.coords[0])[0] == 255
for x in (-477, -476, -475.5):
    for y in np.arange(354, 357.2, 0.25):
        assert ground_sample(x, y)[0] == 0, (x, y)
for x in np.arange(-581, -576, 0.25):
    assert ground_sample(x, 341)[0] == 0
print("C7–C9: 38 half-courts, 19 blocked nets, 16 hedges, 14 openings and both courtyard links")

# Turn between the roadside tree pits and follow the widened ends.
for x, path_x in [(-576.5, -579), (-535, -533)]:
    for curb, turn in [(385.5, 388.5), (418.5, 415.5)]:
        for y in np.linspace(curb, turn, 13):
            assert ground_sample(x, y)[0] == 0, (x, y)
        for u in np.linspace(x, path_x, 11):
            assert ground_sample(u, turn)[0] == 0, (u, turn)

# Traverse the two side paths, four entries and both inter-row links.
for x in (-579, -533):
    for y in np.arange(387.5, 416.6, 0.25):
        assert np.allclose(ground_sample(x, y), (0, 0.15)), (x, y)
for y in west.AISLES:
    for offset in (-0.4, 0, 0.4):
        row = np.array([ground_sample(x, y + offset) for x in np.arange(-579, -532.9, 0.25)])
        assert not row[:, 0].any(), (y, offset)
        assert np.abs(np.diff(row[:, 1])).max() <= 0.051
        assert np.allclose(row[[0, len(row) // 2, -1], 1], [0.15, 0.20, 0.15])
for x in west.COLUMNS:
    for side in (-1, 1):
        for y in np.arange(391, 413.1, 0.25):
            assert ground_sample(x + side * 4, y) == (0, 0.2), (x, y)
for obstacle in west.obstacles():
    assert ground_sample(*obstacle.centroid.coords[0])[0] == 255, obstacle
print("West Gate 3: four sidewalk connections, both paths, four entries, two links, 12 half-courts and obstacles")

# Follow both sidewalk returns, the full C6 path and the five approaches
# inside the fence. Check each half-court without crossing a net.
for y in np.arange(247, 264.1, 0.25):
    for x in (-519.5, np.interp(y, [247.5, 252], [-439.75, -438.75])):
        assert np.allclose(ground_sample(x, y), (0, 0.15)), (x, y)
for x in np.arange(-519.5, -438.9, 0.25):
    assert np.allclose(ground_sample(x, 264), (0, 0.15)), x
for a, b in volley.GATES:
    for offset in (-0.32, 0, 0.32):
        x = (a + b) / 2 + offset
        route = np.array([ground_sample(x, y) for y in np.arange(254, 264.1, 0.25)])
        assert not route[:, 0].any(), x
        assert np.allclose(route[[0, -1], 1], [0.2, 0.15])
        assert np.abs(np.diff(route[:, 1])).max() <= 0.051
for x, y in volley.CENTRES:
    for side in (-1, 1):
        for d in np.arange(0.75, 10, 0.25):
            assert ground_sample(x + side * d, y) == (0, 0.2), (x, d)
for obstacle in volley.obstacles():
    assert ground_sample(*obstacle.centroid.coords[0])[0] == 255, obstacle
print("C6 volleyball: 2 sidewalk returns, 5 entrances, 6 half-courts and obstacles")

# From the R12 footway to the gates and all the way around the pool.
approach = [ground_sample(x, 780) for x in np.arange(-34, -68, -0.25)]
assert all(n == 0 for n, _ in approach), approach
assert np.abs(np.diff([z for _, z in approach])).max() <= 0.051
for left, right in hotel.GATES:
    for x in np.arange(left + 0.5, right, 0.5):
        for y in np.arange(780, 798, 0.25):
            assert ground_sample(x, y) == (0, 0.2), (x, y)
for x in (-68, -38):
    for y in np.arange(748, 776, 0.25):
        assert ground_sample(x, y) == (0, 0.2), (x, y)
for y in (748, 774):
    for x in np.arange(-68, -37.9, 0.25):
        assert ground_sample(x, y) == (0, 0.2), (x, y)
for obstacle in hotel.obstacles():
    assert ground_sample(*obstacle.centroid.coords[0])[0] == 255, obstacle
assert ground_sample(-54, 761) == (98, 0.1)
print("Hotel: roadside approach, 2 tennis gates, pool circuit, obstacles and basin")

# Cross both openings, follow the eastern sideline and walk through
# every court row. Keep the narrow post bases between baselines blocked.
for lo, hi in south.GATES:
    for lane in (-0.45, 0, 0.45):
        route = np.arange(35, 45.6, 0.15)
        gate_samples = np.array([ground_sample(*south.point(u, (lo + hi) / 2 + lane)) for u in route])
        assert not gate_samples[:, 0].any(), (lo, lane)
        assert np.all(gate_samples[route < 40, 1] == 0.2) and gate_samples[-1, 1] == 0
        assert np.abs(np.diff(gate_samples[:, 1])).max() < 0.051
for v in np.arange(96, 184.75, 0.2):
    assert ground_sample(*south.point(36, v)) == (0, 0.2), v
for row in south.ROWS:
    start, mid = south.local(row[0]).mean(axis=0)
    for u in np.arange(start - 7, 37, 0.2):
        assert ground_sample(*south.point(u, mid)) == (0, 0.2), (u, mid)
    assert ground_sample(*south.point(39.95, mid))[0] == 255
for u, v in south.CENTRES:
    for side in (-1, 1):
        assert ground_sample(*south.point(u, v + side * south.POST))[0] == 255
for u, v, _ in south.MASTS:
    assert ground_sample(*south.point(u, v))[0] == 255
print("South courts: both east gates, sideline and three cross-court routes clear, 24 posts and 30 masts blocked")

# The stand roof must shade the colonnade without closing the passage.
for d in (57.25, 58, 58.6):
    for s in np.arange(-65, 65.1, 0.2):
        state, z = ground_sample(*stadium.point(d, s))
        assert state == 0 and abs(z - stadium.APRON) < 0.001, (d, s, state, z)
for solid in [stadium.CORE, *stadium.PIERS]:
    assert ground_sample(*solid.representative_point().coords[0])[0] == 255
print("South stand: three clear 130 m routes, rear wall and piers blocked")

# Follow the two ramp centre lines and their common landing at cell centres.
# A single flat mask or an opening across the middle rail must fail.
for x, a, b, start in [(-118.5, 269.32, 283.31, 0.16), (-121.5, 283.31, 266.8, 1.0)]:
    for y in np.arange(np.ceil(2 * min(a, b)) / 2, max(a, b), 0.5):
        state, z = ground_sample(x, y)
        assert state == 0 and abs(z - start - 0.84 * (y - a) / (b - a)) < 0.026, (x, y, state, z)
        if y >= 269.5:
            assert ground_sample(-120, y)[0] == 255
# Cross the ramp toe and approach it from the sidewalk and stair apron.
approach = [(x, 265) for x in np.arange(-118.5, -112, 0.5)]
approach.extend((-118.5, y) for y in np.arange(263, 269.6, 0.5))
for x, y in approach:
    state, z = ground_sample(x, y)
    assert state == 0 and abs(z - 0.16) < 0.051, (x, y, state, z)
for x in np.arange(-121.5, -118.4, 0.5):
    assert ground_sample(x, 284.5) == (0, 1.0), (x, ground_sample(x, 284.5))
# Stair samples follow the raster's 0.5 m spacing, not individual risers.
stair = [ground_sample(x, 255) for x in np.arange(-117, -123.51, -0.5)]
assert all(state == 0 for state, z in stair)
levels = np.array([z for state, z in stair])
assert np.all(np.diff(levels) >= 0) and abs(levels[-1] - levels[0] - 1.68) < 0.05, levels
for x in np.arange(-155, -127, 0.5):
    state, z = ground_sample(x, 256)
    assert state == 0 and abs(z - 0.16) < 0.026, (x, state, z)
for x in np.arange(-126.5, -121, 0.5):
    state, z = ground_sample(x, 265)
    expected = 0.16 + 1.68 * np.clip((x + 126) / 2, 0, 1)
    assert state == 0 and abs(z - expected) < 0.026, (x, state, z)
for y in [209, 222, 240, 243.5]:
    assert ground_sample(-149, y)[0] == 255
print("Gym: both ramp runs, turn, landing and forecourt open, divider and beds blocked")

# Follow the narrow link and turn west along the pool fence. Stay on
# cell centres at the gate so rounding cannot skip a step or a barrier.
for offset in (-0.5, 0, 0.5):
    path = [(-158.5 + offset, y) for y in np.arange(282, 297, 0.5)]
    path.extend((x, 296.5 + offset) for x in np.arange(-158.5, -164.1, -0.5))
    for y in np.arange(296.5, 320, 0.5):
        path.append((np.interp(y, [298.34, 317.83], [-164.04, -160.78]) + offset, y))
    path.extend((x, 320 + offset) for x in np.arange(-161, -215, -0.5))
    path.extend((-215 + offset, y) for y in np.arange(320, 325.5, 0.5))
    for x, y in path:
        state, z = ground_sample(x, y)
        expected = garden.FLOOR - 0.10 * max(0, y - 322.3) / 3.2
        assert state == 0 and abs(z - expected) < 0.026, (x, y, state, z)
for solid in [garden.BASE, garden.HOUSE, garden.STAIR, garden.LAWN, *(outer for _, outer in garden.WELLS)]:
    assert ground_sample(*solid.centroid.coords[0])[0] == 255
print("Garden: three clear gym-to-gate routes, plinth, building, lawn and five light wells blocked")

# Annex switchback. At the bottom turn both lanes must have the same
# level. At the top the short westward link must clear the stair cheek.
def pool_entry(x, y):
    state, offset = ground_sample(x, y)
    datum = campus["grade"]["thresholds"]["entry/游泳场配楼"]
    return state, offset + level(entry_grid, np.array([[x, y]]))[0] - datum


for x, start, end, z0 in [(-118.5, 374.25, 359.92, 0.16), (-120, 359.92, 374.25, 1.0)]:
    for y in np.arange(360, 374.1, 0.5):
        state, z = pool_entry(x, y)
        expected = z0 + 0.84 * (y - start) / (end - start)
        assert state == 0 and abs(z - expected) < 0.026, (x, y, state, z)
        assert ground_sample(-119, y)[0] == 255
for y, a, b, expected in [(375, -118.5, -112, 0.16), (359, -120, -118, 1), (375, -122, -120, 1.84)]:
    for x in np.arange(a, b + 0.1, 0.5):
        state, z = pool_entry(x, y)
        assert state == 0 and abs(z - expected) < 0.026, (x, y, state, z)
for y in np.arange(375, 380.1, 0.5):
    state, z = pool_entry(-122, y)
    assert state == 0 and abs(z - 1.84) < 0.026, (y, state, z)
steps = [pool_entry(x, 380) for x in np.arange(-117, -126.1, -0.5)]
assert all(state == 0 for state, z in steps)
levels = np.array([z for state, z in steps])
# At x=-121 the top landing crosses changing terrain. Rounding each
# offset to 5 cm can introduce a small apparent dip on this flat stretch.
assert np.all(np.diff(levels[:9]) > 0) and abs(levels[0] - 0.16) < 0.026, levels
assert np.allclose(levels[8:], 1.84, atol=0.026), levels
for x, y in [(-122, 370), (-123, 386), (-118, 386)]:
    assert ground_sample(x, y)[0] == 255
print("Pool annex: both runs, south turn, sidewalk, stair and upper landing open, divider and bank blocked")

# Use the delivered raster, including the steps in the southwest opening.
for x in (-212.7, -181.65, -149.24):
    for y in np.arange(329, 386, 0.2):
        state, z = ground_sample(x, y)
        assert state == 0 and abs(z - swimming.FLOOR) < 0.001, (x, y, state, z)
for x in swimming.CENTRES:
    for y in (333, 357, 381):
        assert ground_sample(x, y)[0] == 98
    assert ground_sample(x, 327)[0] == 255
    assert ground_sample(x, 388)[0] == 0
    assert ground_sample(x, terrace.EDGE)[0] == 255
for x, y in swimming.BENCHES:
    assert ground_sample(x, y)[0] == 255
for x in swimming.POSTS:
    assert ground_sample(x, swimming.BAYS[4])[0] == 255
for y, expected in [(325.5, 0.05), (326, 0.2), (326.5, 0.3), (327, 0.3)]:
    state, z = ground_sample(-215, y)
    assert state == 0 and abs(z - expected) < 0.001, (y, state, z)
assert ground_sample(-217, 351)[0] == 255
print("Swimming: 3 open walks and south gate, water, seating, posts and fences separated")

# Follow the delivered raster across the former north fence and back
# down to the court. Absolute elevations include the cut under the deck.
def terrace_route(points, height):
    for x, y in points:
        state, offset = ground_sample(x, y)
        z = offset + level(entry_grid, np.array([[x, y]]))[0]
        assert state == 0 and abs(z - height) < 0.026, (x, y, state, z, height)


upper = campus["grade"]["floors"][swimming.ANNEX] + swimming.FLOOR
lower = campus["grade"]["thresholds"][terrace.LAYER] + terrace.FLOOR
for y in (389.5, 390, 390.5):
    terrace_route([(x, y) for x in np.arange(-214, -127, 0.5)], upper)
for y in (396.0, 396.5, 397.0):
    terrace_route([(x, y) for x in np.arange(-204, -121.5, 0.5)], lower)
terrace_route([(-120, y) for y in np.arange(396.5, 436.5, 0.5)], lower)
for x in np.arange(-120, -112, 0.5):
    assert ground_sample(x, 389.5)[0] == 0
    assert ground_sample(x, 434.5)[0] == 0
assert ground_sample(-119, 432)[0] == 255
for x, y in terrace.COLUMNS:
    assert ground_sample(x, y)[0] == 255
for a, b in terrace.GAPS:
    assert ground_sample((a + b) / 2, terrace.EDGE)[0] == 255
for x in (-120.5, -120):
    ys = np.arange(393, 396.6, 0.5)
    states, offsets = np.array([ground_sample(x, y) for y in ys]).T
    z = offsets + level(entry_grid, np.column_stack((np.full_like(ys, x), ys)))
    assert not states.any() and np.all(np.diff(z) <= 0.026) and abs(z[-1] - lower) < 0.026, (x, states, z)
print("Terrace: 3 upper and 3 lower tracks, east stair, covered passage and tennis approach clear")

# A continuous path across the compound, ten open gates and a closed bay
# between each pair. A missing fence must not make the access check pass.
for x in np.arange(-204, -120, 0.2):
    for y in (435.6, 436.3, 437):
        assert ground_sample(x, y) == (0, 0.2), (x, y)
for lo, hi in tennis.ROWS:
    edge = hi if hi < 436 else lo
    for a, b in tennis.GATES:
        for y in np.arange(edge - 0.9, edge + 0.91, 0.1):
            assert ground_sample((a + b) / 2, y)[0] == 0, (a, y)
    for x in tennis.CENTRES:
        assert ground_sample(x, edge)[0] == 255
        assert ground_sample(x, (lo + hi) / 2)[0] == 255
for seat, roof in tennis.SHELTERS:
    x, y = seat.centroid.coords[0]
    assert ground_sample(x, y)[0] == 255
    for v in (roof.bounds[1] - 0.72, roof.bounds[3] + 0.72):
        for u in np.arange(x - 2, x + 2.01, 0.1):
            assert ground_sample(u, v) == (0, 0.2), (u, v)
for x, y, _ in tennis.mast_sites():
    assert ground_sample(x, y)[0] == 255
print("Tennis: central walk, 10 gates and 8 side passages open, seats, masts, fences and nets blocked")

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
    # A nominal carriageway width cannot detect a zebra ending in a
    # turning lane. Both landing footprints must be on actual pavement.
    for side in (-1, 1):
        dx, dy = xy(0, side * (w / 2 + 1.02), a)
        pad = rect(x + dx, y + dy, d - 0.41, 1.64, a)
        assert pad.disjoint(drive) and border.covers(pad), (idx, x, y, side)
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
from bridgeheads import plaza_exit, paving, WELLS, WALL_RUNS, D4_WELL
from field_details import second_xy

aprons = paving()
for edge in [D4_WELL, *WELLS, *WALL_RUNS]:
    assert ground_sample(*edge.centroid.coords[0])[0] == 255


def bridge_levels(route, deck):
    # Compare the sampled walking heights with the bridge solids in their
    # common local frame. Ground offsets alone vary over the carriageways.
    pixels = np.rint(np.array(route) * 2) * 0.5
    offsets = [ground_sample(*p)[1] for p in pixels]
    return offsets + level(entry_grid, pixels) - campus["grade"]["thresholds"][deck]


for lane in (-2.1, 0, 2.1):
    span = [northXY(s, lane) for s in np.arange(38.5, north_end - 0.5, 0.125)]
    assert np.max(abs(bridge_levels(span, NORTH_DECK) - north_top)) < 0.026
    south_span = [southXY(s, lane) for s in np.arange(47, south_end - 0.5, 0.125)]
    assert abs(bridge_levels(south_span, SOUTH_DECK) - SOUTH_TOP).max() < 0.026
    ramp = [southXY(s, lane) for s in np.arange(0.5, 47, 0.25)]
    heights = bridge_levels(ramp, SOUTH_DECK)
    assert np.diff(heights).min() >= -0.051 and np.diff(heights).max() < 0.105
    toe = level(entry_grid, np.array([southXY(0, lane)]))[0] + 0.2
    assert abs(heights[0] + campus["grade"]["thresholds"][SOUTH_DECK] - toe) < 0.04
print("South bridge: level span and continuous gym ramp on three lanes")
print("North bridge: level span across three lanes, six tree wells and low wall blocked")
# Walk from the canteen path through both breaks in the planted edge.
assert ground_sample(*basketball.HEDGE.centroid.coords[0])[0] == 255
for s in basketball.GATES:
    for lane in (-0.5, 0, 0.5):
        for t in np.arange(-3.7, -14, -0.125):
            assert ground_sample(*northXY(s + lane, t)) == (0, 0.2), (s, lane, t)
for s in basketball.CENTRES:
    assert ground_sample(*northXY(s, court_fence))[0] == 255
    for side in (-1, 1):
        assert ground_sample(*northXY(s, basketball.MID + side * 15.83))[0] == 255
    for t in np.arange(-14.3, -42.2, -0.25):
        assert ground_sample(*northXY(s, t)) == (0, 0.2), (s, t)
for s, t in basketball.MASTS:
    assert ground_sample(*northXY(s, t))[0] == 255
for s in np.arange(107, 183, 0.25):
    assert ground_sample(*northXY(s, basketball.MID)) == (0, 0.2), s
print("Basketball: two entrances, all four courts and cross-court walk clear, eight bases and ten poles blocked")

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
    z = bridge_levels(route, NORTH_DECK)
    assert abs(z[0] - north_top) < 0.04
    assert all(k == 0 and 0.14 < h < 0.31 for k, h in levels[start_ground:])
    assert np.all((-0.46 <= np.diff(z)) & (np.diff(z) <= 0.11))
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
        clearance = xyz[:, 2] + meta["grade"]["thresholds"][name] - level(entry_grid, xyz[:, :2])
        low = tris[clearance[ids].min(axis=1) < 4.9, :, :2]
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
                levels = bridge_levels(route, NORTH_DECK)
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
