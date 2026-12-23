"""Pool retaining terrace, tennis walk and perimeter. Plan XY, model heights."""

from itertools import pairwise
from math import ceil, dist, sin

import numpy as np
import shapely as sh

import swimming
import tennis
from entrances import CURB, handrail
from grades import level
from terrain import Mesh, box, faces6, instances, layers3, mix, points

LAYER = "terrace/泳池北侧"
WIRE = "net/泳池北侧"
EDGE = 393.062
EAST = -118.865
SOUTH = tennis.ROWS[0][0]
WALK = box(-205.447, 395.7, EAST, SOUTH)
HIGH = box(-216, 388, -146.39, 393.29).union(box(-146.39, 388.246, -126.43, 393.29))
APRON = box(-126.43, 388.24, EAST, 393.29)
LEFT, RIGHT = (p[0] for p in points(46435))
END = points(46437)[2][1]
STEPS = 12
FLOOR = tennis.FLOOR - 0.012
PAVE = "cec5b6"
PIER = "9d9383"
STONE = "b3b2af"
STEEL = "405755"
CAP = "d6d4c8"
ROOF = "ebe6d8"
# Framed leaves at the five breaks in the WALL lines. The map does
# not assume the old gate swings indicate present through access.
GAPS = [
    (-206.135, -204.989),
    (-196.617, -194.553),
    (-186.181, -184.92),
    (-165.424, -163.475),
    (-139.392, -137.328),
]
BAYS = np.linspace(-145.62, -122.96, 7)
COLUMNS = [(x, y) for x in BAYS for y in (393.92, 397.79)]
DRAINS = [box(points(i)[1][0], 397.65, points(i)[0][0], 398.20) for i in range(46513, 46516)]
MOUTH = 390.24
STREET_RUNS = [(MOUTH, 434.232), (435.264, 474.6)]
TREAD = "bcb5a8"


def datums(meta):
    base = meta["thresholds"][LAYER]
    return (
        meta["floors"][swimming.ANNEX] + swimming.FLOOR - base,
        meta["thresholds"]["entry/游泳场配楼"] + CURB - base,
    )


def screen(m, net, a, b, top, leaf=False, continuation=False):
    # Posts and diagonal braces are solid. Keep the wire on a single
    # transparent plane even where the footing changes height.
    count = ceil(dist(a, b) / 3.15)
    for j in range(1 if continuation else 0, count + 1):
        x, y, z = mix(a, b, j / count)
        m.cuboid(x, y, z, 0.075, 0.075, top + 0.06, STEEL)
    for z in (0.09, top):
        m.beam((*a[:2], a[2] + z), (*b[:2], b[2] + z), 0.033, 0.033, STEEL, 6)
    net.quad(a, b, (*b[:2], b[2] + top), (*a[:2], a[2] + top), "304844")
    if leaf:
        m.beam((*a[:2], a[2] + 0.1), (*b[:2], b[2] + top), 0.024, 0.024, STEEL, 5)


def boundary(m, net, high, landing):
    # Pool slab, rear annex walk and lower approach behind the steps.
    m.skin(HIGH, high, "dbd3c2", -0.3, PIER)
    m.skin(APRON, landing, "ad9580", -0.28, PIER)
    screen(m, net, (*swimming.WEST_JOIN, high), (-215.88, EDGE, high), 2.83, continuation=True)
    screen(m, net, (-126.55, 388.24, high), (-126.55, EDGE, high), 1.38)
    # 48360..66 mark a side gate behind the annex.
    for a, b in ((388, 388.819), (390.998, EDGE)):
        screen(m, net, (-146.39, a, high), (-146.39, b, high), 2.83)
    start = -215.88
    for a, b in GAPS:
        screen(m, net, (start, EDGE, high), (a, EDGE, high), 2.83)
        n = 2 if b - a > 1.5 else 1
        for left, right in pairwise(np.linspace(a + 0.08, b - 0.08, n + 1)):
            screen(m, net, (left, EDGE, high), (right, EDGE, high), 2.45, True)
        start = b
    screen(m, net, (start, EDGE, high), (-126.55, EDGE, high), 2.83)
    for a, b in ((-126.43, LEFT), (RIGHT, EAST)):
        screen(m, net, (a, EDGE, landing), (b, EDGE, landing), 1.35)
    # A projecting coping and recessed vertical joints break up the
    # long retaining face. The green strip steps down towards ROAD2.
    width = 216 - 126.43
    for i in range(24):
        x = -216 + width * (i + 0.5) / 24
        m.cuboid(x, 393.32, 0.05, width / 24 - 0.032, 0.11, high - 0.19, "b9b3a7" if i % 3 else "b4afa4")
    m.cuboid(-216 + width / 2, 393.35, high - 0.17, width, 0.23, 0.17, CAP)
    m.skin(box(-215.9, 393.39, -146.5, 395.7), 0.54, STONE, -0.08)
    m.skin(box(-215.78, 393.42, -146.64, 395.54), 0.58, "719352", 0.52)
    # Reuse the existing shrub LODs, with a small clipped core that
    # remains visible at aerial distances. No change to the forest seed.
    m.skin(box(-215.64, 393.66, -146.82, 394.50), 0.94, "597935", 0.55)
    for j, x in enumerate(np.arange(-215.12, -147.12, 0.67)):
        layers3["trees/shrub"].inst(
            x, 394.14 + 0.13 * sin(j * 2), 0.76, 0.71 + 0.09 * sin(j), j * 2.39, 0.9 + 0.18 * sin(j * 0.52)
        )


def stair(m, landing):
    # Only the east opening and the toe lines (46435..37) are traced.
    # Divide the actual model drop evenly instead of hardcoding two levels.
    run = (END - 393.29) / STEPS
    rise = (landing - FLOOR) / STEPS
    for j in range(STEPS):
        y = 393.29 + j * run
        z = landing - (j + 1) * rise
        m.skin(box(LEFT, y, RIGHT, y + run), z, TREAD, -0.15, PIER)
        m.cuboid((LEFT + RIGHT) / 2, y + run - 0.032, z, RIGHT - LEFT, 0.052, 0.008, CAP)
    for x in (LEFT, RIGHT):
        handrail(m, (x, 393.29, landing), (x, END, FLOOR))


def paving(m):
    apron = box(-146.50, 393.29, EAST, 395.7)
    path = WALK.union(apron).difference(box(LEFT, 393.29, RIGHT, END))
    m.skin(path.difference(sh.union_all(DRAINS)), FLOOR, PAVE, -0.13, STONE)
    for g in DRAINS:
        a, b, c, d = g.bounds
        m.skin(g, FLOOR - 0.038, "354441", -0.08)
        m.skin(g.difference(g.buffer(-0.034, join_style=2)), FLOOR + 0.004, tennis.STEEL, FLOOR - 0.05)
        for i in range(1, 9):
            m.cuboid((a + c) / 2, b + (d - b) * i / 9, FLOOR - 0.045, c - a - 0.06, 0.024, 0.046, "768888")


def canopy(m):
    # Pale rectangle east of the pool in both Wayback captures. Approximate
    # as a shallow metal roof over an open walk. No walls inferred below.
    def z(y):
        return 3.96 - 0.064 * (y - 393.52)

    for x in BAYS:
        for y in (393.92, 397.79):
            m.cuboid(x, y, FLOOR, 0.34, 0.34, 0.24, STONE)
            m.cuboid(x, y, FLOOR + 0.24, 0.15, 0.15, z(y) - FLOOR - 0.32, CAP)
            v = 1 if y < 396 else -1
            m.beam(
                (x, y, z(y) - 0.94), (x, y + v * 0.95, z(y + v * 0.95) - 0.12), 0.057, 0.057, tennis.STEEL, 6
            )
        m.beam((x, 393.53, z(393.53) - 0.13), (x, 398.02, z(398.02) - 0.13), 0.108, 0.108, CAP, 6)
    for a, b in pairwise(BAYS):
        top = [(x, y, z(y)) for x, y in ((a, 393.52), (b, 393.52), (b, 398.02), (a, 398.02))]
        m.add([(x, y, h - 0.105) for x, y, h in top] + top, faces6, ROOF)
        for x in np.linspace(a, b, 7)[:-1]:
            m.beam((x, 393.52, z(393.52)), (x, 398.02, z(398.02)), 0.021, 0.021, "cac9bf", 5)
    for y in (393.53, 398.02):
        m.cuboid(np.mean(BAYS), y, z(y) - 0.2, np.ptp(BAYS) + 0.15, 0.13, 0.24, CAP)


def street_edge(m, grid, base, landing):
    # Meet the annex landing before the stair. On the street side the
    # longitudinal grade is independent of the flat playing surface.
    outside = -111.94
    kerb = -115.75

    def road(y):
        return level(grid, np.array([[-112, y]]))[0] - base + CURB

    def mouth(x, y):
        return landing + max(0, (x + 116.32) / (outside + 116.32)) * (road(y) - landing)

    for a, b in ((EAST, -116.32), (-116.32, outside)):
        m.skin(box(a, 388.24, b, MOUTH), mouth, "ad9580", -0.16, PIER)

    for start, end in STREET_RUNS:
        ys = [start, *range(2 * ceil(start / 2), int(end) + 1, 2), end]
        for a, b in pairwise(ys):

            def top(x, y):
                return road(y) + (0.11 if x < kerb else 0)

            m.skin(box(EAST + 0.125, a, kerb, b), top, "719352", -0.14, PIER)
            m.skin(box(kerb, a, kerb + 0.14, b), lambda x, y: road(y) + 0.14, STONE, -0.14)
            m.skin(box(kerb + 0.14, a, outside, b), lambda x, y: road(y), "ad9580", -0.14, PIER)

    # Open passage in the secondary fence, traced by 46426..28.
    def link(x, y):
        return FLOOR + (road(y) - FLOOR) * (x - EAST) / (outside - EAST)

    m.skin(box(EAST, STREET_RUNS[0][1], outside, STREET_RUNS[1][0]), link, PAVE, -0.14, PIER)


def perimeter(m, net, grid, base):
    # The outer mesh in the road photos is separate from the court nets.
    # Follow the street height above the level tennis-side walk.
    for start, end in STREET_RUNS:
        ys = np.linspace(start, end, ceil((end - start) / 3.12) + 1)
        road = level(grid, np.column_stack((np.full_like(ys, -112), ys))) - base
        for (a, h), (b, k) in pairwise(zip(ys, np.maximum(road + 0.68, 0.73))):

            def cap(x, y, h=h, k=k, a=a, b=b):
                return h + (y - a) * (k - h) / (b - a)

            m.skin(box(EAST - 0.14, a, EAST + 0.14, b), cap, CAP, -0.19, "938f84")
            screen(m, net, (EAST, a, h), (EAST, b, k), 2.84, continuation=a != start)
            if a == start or b == end:
                m.beam((EAST, a, h + 0.10), (EAST, b, k + 2.84), 0.035, 0.035, STEEL, 6)


def build_terrace(grid, meta):
    # Anchor both meshes, including the net shader, to the completed lower
    # pad. Do not warp the stairs or shelter over the concealed terrain cut.
    base = round(float(level(grid, np.array([[-160, 398]]))[0]), 2)
    for name in (LAYER, WIRE):
        meta["thresholds"][name] = base
    high, landing = datums(meta)
    # Camera support over the earth cut. Bounds, top and edge blend in
    # metres; leave the lower walk and the space under the shelter free.
    meta["terraces"] = [
        [*HIGH.bounds, base + high, 1.35],
        [*APRON.bounds, base + landing, END - 393.29],
    ]
    clear = HIGH.buffer(0.4)
    sh.prepare(clear)
    for name, rows in instances.items():
        if name.startswith("trees/"):
            rows[:] = [r for r in rows if not sh.contains_xy(clear, *r[:2])]
    m, net = Mesh(LAYER), Mesh(WIRE)
    boundary(m, net, high, landing)
    paving(m)
    stair(m, landing)
    canopy(m)
    street_edge(m, grid, base, landing)
    perimeter(m, net, grid, base)
