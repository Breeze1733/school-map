"""C6 volleyball courts and the path between the courts and the dormitory.

Court, bench and opening outlines from the planning sheet. See
study/references.md for the inferred equipment, fences and elevations.
"""

from itertools import pairwise
from math import ceil

import numpy as np
import shapely as sh

from sheet import points, shape
from terrain import Mesh, border, box, ground_keep, rect, tags

LAYER, WIRE = "sport/C6 南排球场", "net/C6 南排球场"
RED, GREEN, WHITE = "b86350", "438869", "f0f0dd"
STEEL, MESH = "365556", "304844"
PAVING, SILL = "c7bda7", "b0a692"
FLOOR, WALK_Z = 0.20, 0.155
WEST, EAST = [p[0] for p in points(57951)]
NORTH = points(57952)[0][1]
# The model's tree pits and pavement reach further north than 57951.
SOUTH = 247.42
SITE = box(WEST, SOUTH, EAST, NORTH)
PAD = box(-514, 248, -440, 262)
DIVIDERS = [points(i)[0][0] for i in (57925, 57914)]
CENTRES = [np.mean(points(i, i + 1), axis=0) for i in (57949, 57926, 57932)]
BENCHES = [shape(i) for i in range(57228, 57234)]
GATES = [sorted(points(i + j)[0][0] for j in (0, 1)) for i in range(56958, 56968, 2)]
INNER, OUTER = points(56838)[0][1], points(56949)[0][1]
THRESHOLDS = [box(a, NORTH, b, INNER) for a, b in GATES]
BEDS = [box(a, NORTH, b, INNER) for a, b in zip([WEST] + [b for _, b in GATES], [a for a, _ in GATES] + [EAST])]


def walkway():
    # Join the two inner corner arcs to the long straight. The CAD paths
    # have a small offset at the tangent. Snap their ends to the path line.
    west, east = points(56954), points(57197)
    west = [(x, y + (INNER - west[0][1])) for x, y in west]
    east = [(x, y + (INNER - east[-1][1])) for x, y in east]
    width = OUTER - INNER
    a, b = west[-1][0], east[0][0]
    # Shift the final few metres west of the roadside tree pit.
    ring = [
        *west, (a, 246), (a - width, 246), (a - width, OUTER),
        (b + width, OUTER), (b + width, 252), (-439, 247.5), (-439, 246),
        (-440.55, 246), (-440.55, 247.5), (b, 252), *east,
    ]
    return sh.Polygon(ring).difference(border)


WALK = walkway()


def fences():
    for x in [WEST, *DIVIDERS, EAST]:
        yield (x, SOUTH), (x, NORTH)
    yield (WEST, SOUTH), (EAST, SOUTH)
    for bed in BEDS:
        a, _, b, _ = bed.bounds
        yield (a, NORTH), (b, NORTH)


def obstacles():
    yield from BENCHES
    yield from BEDS
    for x, y in CENTRES:
        yield rect(x, y, 0.24, 10.86)
    for a, b in fences():
        yield sh.LineString([a, b]).buffer(0.07, cap_style="square")


def enclosure(m, wire):
    posts = set()
    for a, b in fences():
        n = ceil(sh.LineString([a, b]).length / 3.1)
        posts.update(map(tuple, np.linspace(a, b, n + 1)))
        for z in (0.32, 2.06, 3.82):
            m.beam((*a, z), (*b, z), 0.033, 0.033, STEEL, 6)
        wire.quad((*a, 0.32), (*b, 0.32), (*b, 3.82), (*a, 3.82), MESH)
    for x, y in sorted(posts):
        m.cuboid(x, y, FLOOR, 0.09, 0.09, 3.69, STEEL)
        m.cuboid(x, y, FLOOR, 0.18, 0.18, 0.15, "687570")


def net(m, wire, x, y):
    for s in (-1, 1):
        v = y + s * 5.3
        m.beam((x, v, FLOOR), (x, v, FLOOR + 2.56), 0.049, 0.049, "728486")
        m.beam((x, v, FLOOR), (x, v, FLOOR + 1.94), 0.123, 0.123, "296396", 10)
        for h in (0.23, 1.71):
            m.beam((x, v, FLOOR + h), (x, v, FLOOR + h + 0.06), 0.126, 0.126, "214869", 10)
        for h in (1.45, 2.41):
            m.beam((x, y + s * 4.95, FLOOR + h), (x, v, FLOOR + h), 0.012, 0.012, STEEL)
        # Binding and red/white antenna just outside each sideline.
        v = y + s * 4.52
        m.cuboid(x, v, FLOOR + 1.45, 0.025, 0.05, 0.97, WHITE)
        for j in range(8):
            m.cuboid(x, v, FLOOR + 2.42 + j * 0.10, 0.022, 0.022, 0.10, "d64335" if j % 2 else WHITE)

    def edge(t, offset=0):
        return x, y + 4.95 * t, FLOOR + 2.43 + 0.02 * t * t - offset

    for a, b in pairwise(np.linspace(-1, 1, 9)):
        wire.quad(edge(a, 1), edge(b, 1), edge(b), edge(a), "7194ad")
        for h, r in ((0.035, 0.035), (0.98, 0.02)):
            m.beam(edge(a, h), edge(b, h), r, r, WHITE, 6)


def seating(m):
    for bench in BENCHES:
        a, b, c, d = bench.bounds
        x, y = bench.centroid.coords[0]
        for u in (a + 0.28, c - 0.28):
            m.cuboid(u, y, FLOOR, 0.095, 0.34, 0.35, STEEL)
            m.cuboid(u, y, FLOOR + 0.35, 0.12, d - b, 0.054, STEEL)
        for j in range(5):
            m.cuboid(x, b + (j + 0.5) * (d - b) / 5, FLOOR + 0.404, c - a, (d - b) / 5 - 0.012, 0.045,
                     "ae7752" if j % 2 else "b98159")


def plant_beds(shrub):
    for bed in BEDS:
        left, bottom, right, top = bed.bounds
        for i, x in enumerate(np.arange(left + 0.54, right - 0.38, 0.69)):
            shrub.inst(x, (bottom + top) / 2, 0.57, 0.59, i * 2.39, 0.54 + 0.1 * np.sin(i))


def build():
    # Keep the drawn field as the exclusion zone for seeded planting.
    # The path uses the existing gap between the trees and the dormitory.
    ground_keep.append(box(WEST, points(57951)[0][1], EAST, NORTH))
    tags["C6 南排球场"] = [*CENTRES[1], 2]
    m, wire = Mesh(LAYER), Mesh(WIRE)
    courts = []
    for x, y in CENTRES:
        court = rect(x, y, 18, 9)
        courts.append(court)
        # Cut a single mask for the perimeter, centre and attack lines.
        lines = [court.difference(court.buffer(-0.055))]
        lines.extend(rect(x + dx, y, 0.055, 9) for dx in (-3, 0, 3))
        paint = sh.union_all(lines)
        m.skin(paint, FLOOR, WHITE)
        m.skin(court.difference(paint), FLOOR, GREEN)
        net(m, wire, x, y)
    # Break the runout at the level pad so the slight fall toward the
    # road does not propagate through a long triangle into the courts.
    m.skin(SITE.intersection(PAD).difference(sh.union_all(courts)), FLOOR, RED)
    m.skin(SITE.difference(PAD).segmentize(1), FLOOR, RED)
    for a, b in pairwise(SITE.exterior.coords):
        if a[1] != NORTH or b[1] != NORTH:
            m.quad((*a, 0), (*b, 0), (*b, FLOOR), (*a, FLOOR), "a79180")
    enclosure(m, wire)
    seating(m)
    for bed in BEDS:
        m.skin(bed, 0.36, "b2ac9c", 0.02)
        m.skin(bed.buffer(-0.11), 0.82, "67834c", 0.34, "50693c")
    for gate in THRESHOLDS:
        m.skin(gate, lambda x, y: FLOOR + (WALK_Z - FLOOR) * (y - NORTH) / (INNER - NORTH), SILL)
    m.skin(
        WALK.segmentize(1),
        lambda x, y: 0.13 + (WALK_Z - 0.13) * np.clip((y - 247) / 1.5, 0, 1),
        PAVING, 0.01,
    )
