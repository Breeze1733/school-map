"""Pool terrace and outdoor courts west of the University Town Hotel.

Approximate dimensions from aerials, details from the hotel's two leisure
photographs. Access and levels are estimates, see study/references.md.
"""

from itertools import pairwise
from math import ceil, pi, sin
import random

import numpy as np
import shapely as sh

import court_details
from planting import palm
from terrain import Mesh, border, box, faces6, ground_keep, rect, tags
import tennis

LAYER = "sport/酒店室外运动区"
WIRE = "net/酒店网球场"
PALMS = "planting/酒店泳池棕榈"
FLOOR = tennis.FLOOR
RIM, WATER = FLOOR + 0.018, FLOOR - 0.105
FINISH, COPING, BLUE = "dbd3c2", "eee5ce", "6ab3c1"
FRAME, DARK = "c8d7cf", "425659"

WEST, EAST = -73.6, -36.4
BASELINE, BACK = 782.7, 819.3
CENTRES = (-64.3, -45.7)
MIDDLE = sum(CENTRES) / 2
GATES = ((-59, -57), (-53, -51))
COURTS = box(WEST, BASELINE, EAST, BACK)
SITE = box(WEST, 745, EAST, BACK)
# Join the existing R12 footway exactly. Start the slope inside the site
# to leave a short landing before the first pool and court turns.
LINK = box(-39, 778.4, -35.2, 781.2).difference(border)
PAD = box(-74, 744, -36, 820)
TANK = box(-66.5, 751, -41.5, 771)
WELLS = [rect(x, 750.9, 2.6, 2.6) for x in (-63, -57, -51, -45)]
BASIN = TANK.difference(sh.union_all(WELLS))
BEDS = [
    box(WEST + 0.18, 745.18, WEST + 1.08, 777.4),
    box(WEST + 1.08, 745.18, EAST - 0.18, 746.16),
    box(EAST - 1.03, 746.16, EAST - 0.18, 777.4),
    box(WEST + 1.08, 776.45, -66.4, 777.4),
    box(-64, 776.45, -42, 777.4),
    box(-73.42, 779.05, -69, 781.3),
]
SEATS = [(x, y) for x in (-70.55, -39.9) for y in (755.3, 756.6, 765.4, 766.7)]


def fences():
    for x in (WEST, MIDDLE, EAST):
        yield (x, BASELINE), (x, BACK)
    yield (WEST, BACK), (EAST, BACK)
    start = WEST
    for left, right in GATES:
        yield (start, BASELINE), (left, BASELINE)
        start = right
    yield (start, BASELINE), (EAST, BASELINE)


def obstacles():
    yield from WELLS
    yield from BEDS
    for x, y in SEATS:
        yield rect(x, y, 2, 0.74)
    for x in CENTRES:
        yield rect(x, 801, 12.87, 0.12)
    for a, b in fences():
        yield sh.LineString([a, b]).buffer(0.08, cap_style="square")


def courts(m, wire):
    # Shared paint mask, sagged tape and net geometry with the teaching courts.
    play = [tennis.court(m, wire, x, 801) for x in CENTRES]
    m.skin(COURTS.difference(sh.union_all(play)), FLOOR, tennis.SURROUND)
    posts = set()
    for a, b in fences():
        n = ceil(sh.LineString([a, b]).length / 3.2)
        for p in np.linspace(a, b, n + 1):
            posts.add(tuple(p))
        # The reference has two stacked panels with paired centre rails.
        for z in (0.36, 1.27, 2.12, 2.27, 3.15, 4.04):
            radius = 0.022 if z in (1.27, 3.15) else 0.041
            m.beam((*a, z), (*b, z), radius, radius, FRAME, 6)
        wire.quad((*a, 0.36), (*b, 0.36), (*b, 4.04), (*a, 4.04), "304844")
    for x, y in sorted(posts):
        m.cuboid(x, y, FLOOR, 0.096, 0.096, 3.91, FRAME)

    # Pale standards and compact, flat heads over the side frames.
    for x in (WEST, MIDDLE, EAST):
        for y in (789.8, 801, 812.2):
            m.cuboid(x, y, FLOOR, 0.16, 0.16, 7.12, "9dafab")
            m.cuboid(x, y, 7.3, 0.19, 0.19, 0.18, FRAME)
            for s in (-1, 1):
                if (x == WEST and s < 0) or (x == EAST and s > 0):
                    continue
                m.cuboid(x + s * 0.21, y, 7.32, 0.4, 0.105, 0.085, FRAME)
                m.cuboid(x + s * 0.51, y, 7.24, 0.47, 0.62, 0.18, DARK)
                m.cuboid(x + s * 0.51, y, 7.42, 0.49, 0.64, 0.046, FRAME)
                m.cuboid(x + s * 0.51, y, 7.217, 0.39, 0.54, 0.023, "eee9d3")


def lounger(m, x, y):
    """Slatted recliner with the raised end facing away from the water."""
    s = 1 if x < -54 else -1
    B = m.frame(x, y, 0 if x < -54 else pi)
    for u in (-0.35, 0.76):
        for side in (-1, 1):
            B(u, side * 0.305, FLOOR, 0.062, 0.062, 0.31, DARK)
    for side in (-1, 1):
        B(0.23, side * 0.305, FLOOR + 0.28, 1.43, 0.058, 0.065, FRAME)
        v = y + side * 0.305
        m.beam((x - s * 0.42, v, FLOOR + 0.31), (x - s * 0.99, v, FLOOR + 0.99), 0.033, 0.033, FRAME)
    for i in range(11):
        B(-0.35 + 0.125 * i, 0, FLOOR + 0.345, 0.115, 0.72, 0.044, "f0eada")
    for i in range(7):
        u, h = -0.42 - 0.08 * i, FLOOR + 0.35 + 0.095 * i
        back = [(x + s * d, y + s * w, z) for d, z, w in (
            (u - 0.074, h + 0.088, -0.36), (u, h, -0.36), (u, h, 0.36), (u - 0.074, h + 0.088, 0.36)
        )]
        m.add([(a, b, c - 0.044) for a, b, c in back] + back, faces6, "f0eada")


def terrace(m):
    # The four square planting boxes project through the southern coping.
    # Partition pool, surround, grates and deck before triangulation.
    lip = TANK.buffer(0.45, join_style=2)
    drain = lip.buffer(0.26, join_style=2)
    wells = sh.union_all(WELLS)
    m.skin(BASIN, WATER, BLUE)
    m.skin(lip.difference(TANK).difference(wells), RIM, COPING, 0.06, "84babd")
    a, b, c, d = lip.bounds
    left, lo, right, hi = drain.bounds
    runs = [box(left, b, a, d), box(c, b, right, d), box(left, d, right, hi)]
    runs.extend(sh.get_parts(box(left, lo, right, b).difference(wells)))
    court_details.grilles(m, runs, FLOOR)
    deck = SITE.difference(sh.union_all([COURTS, drain, wells, LINK]))
    m.skin(deck, FLOOR, FINISH)

    rng = random.Random(771)
    palms = Mesh(PALMS)
    for i, well in enumerate(WELLS):
        x, y = well.centroid.coords[0]
        m.skin(well, 1.10, "d3c5ab", 0.04)
        m.skin(well.buffer(0.035, join_style=2), 1.19, COPING, 1.10)
        m.skin(well.buffer(-0.14), 1.205, "63503a")
        m.skin(well.buffer(-0.19), 1.42, "7c9943", 1.2, "64803f")
        palm(palms, x, y, 6.1 + rng.uniform(-0.25, 0.25), (-1) ** i, rng, base=1.31, scale=0.60)
    for i, bed in enumerate(BEDS):
        m.skin(bed, 0.62, "c7bda7", FLOOR)
        m.skin(bed.buffer(-0.105), 1.95 if i in (0, 2, 4) else 0.98, "64803f", 0.6, "46683b")
    for x, y in SEATS:
        lounger(m, x, y)


def plant_terrace(shrub):
    # Use the campus shrub LODs over the clipped cores. Isolate the
    # placements from the random stream for the roadside planting.
    for well in WELLS:
        x, y = well.centroid.coords[0]
        for i in range(9):
            dx, dy = i % 3 - 1, i // 3 - 1
            if dx == dy == 0:
                continue
            shrub.inst(x + dx * 0.68, y + dy * 0.68, 1.31, 0.55, i * 2.39, 0.56 + 0.08 * sin(i))
    for bed in (BEDS[0], BEDS[2], BEDS[4]):
        x, y = bed.centroid.coords[0]
        a, b, c, d = bed.bounds
        for i, t in enumerate(np.arange(0.45, max(c - a, d - b) - 0.2, 0.64)):
            u, v = (a + t, y) if c - a > d - b else (x, b + t)
            shrub.inst(u, v, 1.73, 0.54, i * 2.39, 0.69 + 0.1 * sin(i))


def link_height(x, y):
    start, _, end, _ = LINK.bounds
    return FLOOR + (0.13 - FLOOR) * (x - start) / (end - start)


def build():
    ground_keep.append(box(-76, 743, -33.7, 821))
    tags["中心酒店网球场"] = [MIDDLE, 801, 2]
    tags["中心酒店泳池"] = [-54, 761, 1]
    m = Mesh(LAYER)
    courts(m, Mesh(WIRE))
    terrace(m)
    m.skin(LINK, link_height, "c9c6bc")
    for a, b in pairwise(sh.orient_polygons(SITE.difference(LINK)).exterior.coords):
        if a[0] == b[0] == -39:
            continue
        m.quad((*a, 0), (*b, 0), (*b, FLOOR), (*a, FLOOR), "bda98d")
    for a, b in pairwise(sh.orient_polygons(LINK.difference(SITE)).exterior.coords):
        if a[1] == b[1]:
            m.quad((*a, 0), (*b, 0), (*b, link_height(*b)), (*a, link_height(*a)), "bda98d")
