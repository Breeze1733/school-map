"""Residence basketball courts in the frame of the west stair of the north bridge.

The aerial fixes the order, colours and approximate extent. Individual dimensions
and equipment are modelling estimates. See study/references.md.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin, tau

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

from bridges import court_fence, northXY
from terrain import L, Mesh, box, ground_keep, rect, tags

LAYER = "sport/生活区篮球场"
GLASS = "glazing/生活区篮板"
WIRE = "net/生活区篮球场"
NETS = "fine/生活区篮网"
FLOOR = 0.20
RED, GREEN, WHITE = "bf7467", "54a58b", "f0f0dd"
FRAME, PAD, TRIM = "297568", "399582", "dce5df"
ORANGE = "e26332"
EAST, WEST, SOUTH = 105.9, 183.8, -46.9
MID = -28.2
CENTRES = (116.04, 135.29, 154.50, 173.68)
GATES = (143.4, 162.6)
# Keep both entries beside the standards, clear of the bridge's stair foot.
EDGES = ((EAST, GATES[0] - 1.25), (GATES[0] + 1.25, GATES[1] - 1.25), (GATES[1] + 1.25, WEST))
MASTS = [(s, t) for s in (106.9, 125.7, 145.5, 164.7, 182.8) for t in (-12.8, -44.2)]
ANGLE = atan2(-0.33854, 0.94095)


def strip(a, b, lo, hi):
    return sh.Polygon([northXY(s, t) for s, t in ((a, lo), (b, lo), (b, hi), (a, hi))])


SITE = strip(EAST, WEST, SOUTH, court_fence)
LEVEL_END = -12.2
LEVEL = strip(EAST, WEST, SOUTH, LEVEL_END)
HEDGE = strip(EAST - 1.18, EAST - 0.19, SOUTH + 0.5, court_fence - 0.6)


def obstacles():
    yield HEDGE
    for a, b in EDGES:
        yield strip(a, b, court_fence - 0.27, court_fence + 0.27)
    yield strip(EAST - 0.1, EAST + 0.1, SOUTH, court_fence)
    for s, t in MASTS:
        yield rect(*northXY(s, t), 0.5, 0.5, ANGLE)
    for s in CENTRES:
        for side in (-1, 1):
            yield rect(*northXY(s, MID + side * 15.83), 1.08, 2.16, ANGLE)


def markings():
    """One local paint mask. Join the three-point curves to the corner straights."""
    area = box(-7.5, -14, 7.5, 14)
    paint = [area.difference(area.buffer(-0.075)), box(-7.5, -0.036, 7.5, 0.036)]
    circle = sh.Point(0, 0).buffer(1.8, quad_segs=24)
    paint.append(circle.difference(circle.buffer(-0.073)))
    for sign in (-1, 1):

        def stroke(coords, width=0.07):
            paint.append(L([(x, sign * y) for x, y in coords]).buffer(width / 2, cap_style="flat"))

        def arc(y, radius, angle):
            return [(radius * sin(t), y - radius * cos(t)) for t in np.linspace(-angle, angle, 65)]

        stroke([(-2.45, 14), (-2.45, 8.2), (2.45, 8.2), (2.45, 14)])
        stroke(arc(8.2, 1.8, pi / 2))
        stroke([(-6.6, 14), *arc(12.425, 6.75, np.arcsin(6.6 / 6.75)), (6.6, 14)])
        stroke([(-1.25, 12.8), *arc(12.425, 1.25, pi / 2), (1.25, 12.8)])
        for side in (-1, 1):
            for y in (9.2, 10.15, 11.1, 12.25):
                stroke([(side * 2.45, y), (side * 2.66, y)])
    return area, sh.union_all(paint).intersection(area)


def basket(m, glass, nets, s, sign):
    """A braced portable goal, with a transparent board and a tapered cord net."""
    x, y = northXY(s, MID)
    B = m.frame(x, y, ANGLE if sign == 1 else ANGLE + pi)

    def point(u, v, z):
        return *northXY(s - sign * u, MID + sign * v), FLOOR + z

    def brace(a, b, r, color=FRAME):
        m.beam(point(*a), point(*b), r, r, color, 6)

    B(0, 15.83, FLOOR, 1.08, 2.16, 0.17, FRAME)
    B(0, 16.24, FLOOR + 0.17, 1.02, 1.2, 0.48, PAD)
    B(0, 14.99, FLOOR + 0.17, 0.65, 0.48, 1.97, PAD)
    for k in (-1, 1):
        u = k * 0.24
        brace((u, 15, 2), (u, 14.52, 3.42), 0.095)
        brace((u, 16.57, 0.63), (u, 14.52, 3.42), 0.056, TRIM)
        brace((u, 14.52, 3.42), (u, 12.85, 3.42), 0.08)
        for z in (3.0, 3.92):
            brace((u, 14.15, 3.42), (k * 0.78, 12.85, z), 0.035, TRIM)
    backboard(m, glass, nets, B, point)


def backboard(m, glass, nets, B, point):
    """Common board, rim and net. Site-specific supports end at the frame."""
    for k in (-1, 1):
        B(k * 0.875, 12.85, FLOOR + 2.9, 0.05, 0.084, 1.05, TRIM)
        B(k * 0.277, 12.79, FLOOR + 3.05, 0.036, 0.024, 0.45, WHITE)
    for z in (2.9, 3.90):
        B(0, 12.85, FLOOR + z, 1.7, 0.084, 0.05, TRIM)
    for z in (3.05, 3.464):
        B(0, 12.79, FLOOR + z, 0.52, 0.024, 0.036, WHITE)
    glass.quad(*(point(u, 12.81, z) for u, z in [(-0.85, 2.95), (0.85, 2.95), (0.85, 3.9), (-0.85, 3.9)]), "a0cdd1")
    B(0, 12.73, FLOOR + 2.99, 0.15, 0.17, 0.06, ORANGE)

    def ring(i, radius, height):
        t = tau * i / 12
        return point(radius * cos(t), 12.425 + radius * sin(t), height)

    for i in range(24):
        m.beam(ring(i / 2, 0.23, 3.035), ring((i + 1) / 2, 0.23, 3.035), 0.015, 0.015, ORANGE, 6)
    for i in range(12):
        for j, (r, R) in enumerate(((0.23, 0.18), (0.18, 0.138), (0.138, 0.125))):
            for k in (-0.5, 0.5):
                a = ring(i + j / 2, r, 3.03 - j * 0.135)
                b = ring(i + j / 2 + k, R, 3.03 - (j + 1) * 0.135)
                nets.beam(a, b, 0.006, 0.006, WHITE, 4)


def lighting(m, s, t):
    x, y = northXY(s, t)
    B = m.frame(x, y, ANGLE if t < MID else ANGLE + pi)
    B(0, 0, FLOOR, 0.5, 0.5, 0.26, "959992")
    m.beam((x, y, FLOOR + 0.26), (x, y, 10.16), 0.117, 0.068, TRIM)
    for h in (9.57, 10.1):
        B(0, 0, h, 1.28, 0.09, 0.08, TRIM)
        for side in (-1, 1):
            B(side * 0.36, 0.05, h - 0.16, 0.54, 0.18, 0.36, "506366")
            B(side * 0.36, 0.155, h - 0.135, 0.48, 0.03, 0.31, "efeacf")
            B(side * 0.36, 0.12, h + 0.18, 0.56, 0.3, 0.038, TRIM)


def boundary(m, net):
    """High mesh at the stair and road, planted low edging along the open walk."""

    def screen(start, end, skip_first=False):
        color = "2e4c42"
        edge = L([start, end])
        pts = [edge.interpolate(d).coords[0] for d in np.linspace(0, edge.length, round(edge.length / 3.1) + 1)]
        for x, y in pts[int(skip_first):]:
            m.cuboid(x, y, FLOOR, 0.115, 0.115, 4.7, color)
        for a, b in pairwise(pts):
            for h in (0.42, 2.55, 4.82):
                m.beam((*a, h), (*b, h), 0.039, 0.039, color, 6)
            net.quad((*a, 0.42), (*b, 0.42), (*b, 4.82), (*a, 4.82), "304844")

    corner = northXY(EAST, court_fence)
    screen(northXY(EAST, SOUTH), corner)
    screen(corner, northXY(133.2, court_fence), skip_first=True)
    # Green edge between the backstop and the road, away from both entries.
    ground_keep.append(HEDGE)
    m.skin(HEDGE.segmentize(1), 0.32, "908d7d", 0.02)
    m.skin(HEDGE.buffer(-0.09).segmentize(1), 1.53, "587846", 0.30, "426139")
    m.skin(strip(EAST - 0.1, EAST + 0.1, SOUTH, court_fence), 0.42, "a09583", 0.03)
    for a, b in EDGES:
        m.skin(strip(a, b, court_fence - 0.27, court_fence + 0.27).segmentize(1), 0.42, "a09583", 0.14)
        start = max(133.2, a)
        m.skin(strip(start, b, court_fence - 0.22, court_fence + 0.22).segmentize(1), 1.08, "628349", 0.4, "47693c")
        for s in (start, b):
            m.cuboid(*northXY(s, court_fence), FLOOR, 0.2, 0.56, 0.99, "91938c", ANGLE)


def build():
    ground_keep.append(SITE)
    tags["生活区篮球场"] = [*northXY(145, MID), 2]
    m, glass, nets = Mesh(LAYER), Mesh(GLASS), Mesh(NETS)
    area, paint = markings()
    cs, sn = cos(ANGLE), sin(ANGLE)
    outlines = []
    for s in CENTRES:
        transform = [cs, -sn, sn, cs, *northXY(s, MID)]
        outlines.append(affine_transform(area, transform))
        m.skin(affine_transform(area.difference(paint), transform), FLOOR, GREEN)
        m.skin(affine_transform(paint, transform), FLOOR, WHITE)
        for side in (-1, 1):
            basket(m, glass, nets, s, side)
    m.skin(LEVEL.difference(sh.union_all(outlines)), FLOOR, RED)
    # Share the apron vertices so the shading follows the grade as one
    # continuous surface. Only the outside of the compound needs a skirt.
    stations = np.linspace(EAST, WEST, 101)
    depths = np.linspace(LEVEL_END, court_fence, 12)
    n = len(stations)
    apron = [northXY(s, t) for t in depths for s in stations]
    cells = [
        (i + 1, i, i + n, i + n + 1)
        for i in range(len(apron) - n) if (i + 1) % n
    ]
    m.add([(*p, FLOOR) for p in apron], cells, RED)
    perimeter = [
        northXY(WEST, SOUTH), northXY(EAST, SOUTH),
        *apron[::n], *apron[-n+1:], *apron[-n-1::-n], northXY(WEST, SOUTH),
    ]
    for a, b in pairwise(perimeter):
        m.quad((*a, 0.02), (*b, 0.02), (*b, FLOOR), (*a, FLOOR), RED)
    for s, t in MASTS:
        lighting(m, s, t)
    boundary(m, Mesh(WIRE))
