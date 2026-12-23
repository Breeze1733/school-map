"""Ground and details between the gym, pool gate and annex. Heights inferred."""

from math import atan2, cos, pi, sin, sqrt

import shapely as sh

import gymnasium
import swimming
from terrain import Mesh, P, box, faces6, instances, landscape, points, rect, shape

LAYER = "site/体育馆北园"
PAVE = "d3c9b6"
BAND = "aa9986"
JOINT = "aca499"
WALK_COLORS = (PAVE, BAND, JOINT, "a9a397")
STEEL = "bcc9ca"
FLOOR = gymnasium.FLOOR
# Two inner traces coincide with the east rim. Keep the outer footprint
# and infer the missing reveal from the other three sides.
WELLS = []
for i in range(46821, 46831, 2):
    outer = shape(i + 1)
    WELLS.append((shape(i).intersection(outer.buffer(-0.114, join_style=2)), outer))
DRAINS = [shape(i) for i in range(48517, 48520)]
# 22778 turns around the NE corner of the gym. The narrow gap through
# the lawns is visible in the grading lines either side of the walk.
NORTH = box(-220, 292, -157.17, 298.34).union(box(-162, 282.85, -157.17, 292)).difference(gymnasium.PAVING)
CROSSING = P([(-165.34, 298.34), (-162.74, 298.34), (-159.46, 317.83), (-162.1, 317.83)])
WEST = -217.45
POOL = box(WEST, 317.83, -122.8, 326.5).union(box(-146.39, 326.5, -122.8, 354.415))
LAWN = box(-144.2, 324.7, -125.25, 352.15)
# Let the paving meet the first pool tread at +0.06, leaving the two
# short risers to +0.30 inside the opening between 48405 and 48346.
TOE = box(-215.88, 322.3, -213.93, 325.5)
GATE = sh.union_all([step for step, _ in swimming.GATE])
POOL = POOL.difference(LAWN.union(TOE).union(GATE))
# Retain the rounded return traced by 48528/48529.
BORDER = P([(-213.93, 323.337), *reversed(points(48528)), *points(48529), (-213.93, 325.401)])
DRAIN_BED = BORDER.difference(sh.union_all(DRAINS))
WALK = sh.union_all([NORTH, CROSSING, POOL, TOE])
# The tall white face in the 2022 aerial runs across the oblique bay
# in 46549. Use the stair direction to align the entrance and lawn.
ANGLE = atan2(0.92, 6.42)
TX, TY = -139.28, 310.84
SX, SY = -137.25, 293.5
BASE = rect(SX, SY, 2.06, 1.64, ANGLE)
HOUSE = rect(TX, TY, 6.2, 6.5, ANGLE)
STAIR = rect(
    TX - 1.87 * cos(ANGLE) + 4.745 * sin(ANGLE),
    TY - 1.87 * sin(ANGLE) - 4.745 * cos(ANGLE),
    2.82,
    2.99,
    ANGLE,
)
SOLIDS = [HOUSE, STAIR, BASE, *(outer for _, outer in WELLS)]
GARDEN = box(-157.17, 282.85, -126.71, 317.83).difference(landscape)
CLEAR = sh.union_all(
    [
        WALK.buffer(0.5),
        HOUSE.union(STAIR).buffer(2.0),
        BASE.buffer(4.6),
        *(outer.buffer(0.65) for _, outer in WELLS),
    ]
)


def levels(x, y):
    """Fraction of the descent from the gym pad to the pool pad."""

    def ramp(t):
        return min(1, max(0, t))

    # Keep the gym's north brace and the square light wells on the upper
    # shelf. Spread the same drop over the full length of the footpath.
    path = ramp((y - 298) / 20)
    shelf = ramp((y - 308) / 10)
    if x < -166:
        return path + ramp((-166 - x) / 6) * (shelf - path)
    # The white structure sits on a second shelf, below the sculpture.
    garden = 0.42 * ramp((y - 298) / 6) + 0.58 * ramp((y - 316) / 8)
    return path + ramp((x + 152) / 6) * (garden - path)


def paving(m):
    # Break the incline at each grade row, matching the browser's ground
    # interpolation even at the small changes caused by cm quantisation.
    def strips(plan, bands, color, *rows):
        left, south, right, north = plan.bounds
        for y in (*rows, north):
            # Do not let either shelf pull a long diagonal across the
            # entrance to the incline, even in the narrow end strips.
            cuts = [x for x in (-166, -152) if left < x < right] if south >= 298 and y <= 318 else []
            x0 = left
            for x1 in (*cuts, right):
                tile = plan.intersection(box(x0, south, x1, y))
                # Cut flush inlays into each grade strip. A raised ribbon
                # spanning a change in grade can disappear into the paving.
                m.skin(tile.difference(bands), FLOOR, PAVE, -0.1)
                m.skin(tile.intersection(bands), FLOOR, color, -0.1)
                x0 = x1
            south = y

    north_lines = [-219.5 + 4.24 * i for i in range(15)]
    north_bands = sh.union_all([box(x, 292, x + 0.125, 298.34) for x in north_lines])
    joints = sh.union_all([box(-170, y, -150, y + 0.055) for y in range(300, 318, 2)])
    pool_bands = sh.union_all([box(x, 317.83, x + 0.11, 323.33) for x in range(-214, -118, 8)])
    strips(NORTH, north_bands, BAND, 298)
    strips(CROSSING, joints, JOINT, *range(300, 318, 2))
    strips(POOL.difference(BORDER), pool_bands, BAND, 318, 320, 322, 324)
    start, end = TOE.bounds[1::2]
    drop = FLOOR - swimming.GATE[0][1]
    m.skin(TOE, lambda x, y: FLOOR - drop * (y - start) / (end - start), PAVE, -0.1)
    m.skin(DRAIN_BED, FLOOR, "a9a397", -0.1)
    for g in DRAINS:
        m.skin(g, FLOOR - 0.024, "333d40", -0.04)
        m.skin(g.difference(g.buffer(-0.043, join_style=2)), FLOOR + 0.004, "686e6a", FLOOR - 0.03)
        a, b, c, d = g.bounds
        for j in range(1, 9):
            m.cuboid(a + j * (c - a) / 9, (b + d) / 2, FLOOR - 0.03, 0.023, d - b - 0.076, 0.033, "717876")
    m.skin(LAWN.difference(LAWN.buffer(-0.18, join_style=2)), 0.207, "b3b2af", -0.05)
    m.skin(LAWN.buffer(-0.18, join_style=2), 0.18, "719352", -0.05)
    for inner, outer in WELLS:
        # The plan shows nested outlines. The glazed caps and mullions
        # are an interpretation, without a model of the rooms below.
        m.skin(outer.difference(inner), 0.49, "dbd9ce", -0.06, "aaa99f")
        m.skin(inner, 0.445, "395665", 0.08)
        x, y = inner.centroid.coords[0]
        for s in (-1, 0, 1):
            m.cuboid(x + s * 0.435, y, 0.44, 0.048, 1.84, 0.064, "8d999a")
        m.cuboid(x, y, 0.442, inner.bounds[2] - inner.bounds[0], 0.05, 0.064, "8d999a")


def white_structure(m):
    # Outline and three transverse step lines: 46549, 46863–65.
    b = m.frame(TX, TY, ANGLE)
    # Close the gaps left in the base turf for the plan outlines.
    m.skin(GARDEN, 0.012, "7ca760")
    m.skin(HOUSE, 0.54, "c9c7bf", -0.025, "9d9d96")
    b(0, 0.22, 0.54, 4.32, 4.95, 10.56, "dfdfd6")
    b(0, 0.22, 11.1, 4.56, 5.19, 0.19, "babdb8")
    b(0, 0.22, 11.29, 4.22, 4.85, 0.055, "8d918a")
    for s in (-1, 1):
        b(s * 2.1, -2.36, 0.54, 0.21, 0.48, 10.75, "f6f4e9")
        b(s * 2.57, 0.32, 0.54, 0.94, 4.75, 4.61, "8e9e9d")
        b(s * 2.57, 0.32, 5.15, 1.07, 4.95, 0.16, "f1efe4")
        for j in range(17):
            b(s * 2.57, -2.07, 0.74 + 0.248 * j, 0.93, 0.084, 0.065, "d3d6d0")
    # The stair occupies the west half of the front, offset from the axis.
    for j in range(3):
        b(-1.87, -6.08 + j * 0.32, -0.04, 2.72, 0.32, 0.052 + 0.176 * (j + 1), "c5bfb2")
    b(-1.87, -4.265, -0.04, 2.72, 2.03, 0.58, "c5bfb2")
    for s in (-1, 1):
        b(-1.87 + s * 1.34, -4.72, -0.04, 0.14, 2.94, 0.79, "ebebe4")
    b(-1.32, -2.31, 0.54, 1.42, 0.14, 2.52, "485a5d")
    b(-1.32, -2.57, 3.06, 1.76, 0.94, 0.14, "dadbd6")
    b(0.59, -2.29, 2.72, 1.81, 0.12, 0.61, "788885")
    for j in range(5):
        b(0.59, -2.39, 2.8 + j * 0.107, 1.79, 0.09, 0.042, "adb7b6")


def sculpture(m):
    # Approximate openwork disk in the photograph, without the inscription.
    # Ring and horizontal blades have depth on both faces.
    r = 2.18
    z0 = 3.12

    def pt(u, v, h):
        return SX + u * cos(ANGLE) - v * sin(ANGLE), SY + u * sin(ANGLE) + v * cos(ANGLE), z0 + h

    m.skin(BASE, 0.89, "252a2b", -0.025, "33383a")
    m.skin(BASE.buffer(0.055, join_style=2), 0.99, "464949", 0.89, "262c2f")

    def point(t, d, z):
        a = pi * min(1, max(0, t))
        return pt(-d * sin(a), z, -d * cos(a))

    def section(t):
        width = 0.18 + 0.28 * sin(t * pi)
        return [point(t, d, z) for z, d in ((-0.49, r), (-0.49, r - width), (0.49, r - width), (0.49, r))]

    def sweep(sections):
        # Share vertices and cap only the ends of each strip.
        vertices = [p for ring in sections for p in ring]
        end = len(vertices) - 8
        faces = [faces6[0], tuple(end + i for i in faces6[1])]
        for start in range(0, end + 1, 4):
            faces.extend(tuple(start + i for i in face) for face in faces6[2:])
        m.add(vertices, faces, STEEL)

    sweep(section(j / 32) for j in range(33))

    # The lower rim turns back up into the sail. Leave the upper right open.
    def return_section(t):
        a = 2.17 * t
        return [
            pt(d * sin(a), y, -r + 1.23 - d * cos(a))
            for y, d in ((-0.49, 1.23), (0.49, 1.23), (0.49, 1.05), (-0.49, 1.05))
        ]

    sweep(return_section(j / 22) for j in range(23))
    for j in range(-9, 10):
        h = j * 0.22
        w = sqrt(r * r - h * h)

        # Single bent blade. The fin depth falls away at both tips.
        def edge(t, w=w, h=h):
            x = w * t
            depth = 0.51 * sqrt(max(0, 1 - t * t))
            return [
                pt(x, v, h + dz + 0.12 * (1 - t * t))
                for v, dz in ((-depth, -0.035), (depth, -0.035), (depth, 0.035), (-depth, 0.035))
            ]

        sweep(edge(0.198 * k) for k in range(-5, 6))
    # Recessed spine behind the fold ties the two faces to the blades.
    m.beam(pt(0.27, -0.68, 0.06), pt(0.27, 0.68, 0.06), 0.055, 0.055, STEEL)
    # Shallow fold along the sail catches a different part of the sky.
    for s in (-1, 1):
        peak = pt(0.21, 0.53 * s, 1.79)
        foot = pt(0.28, 0.71 * s, -0.16)
        m.add(
            [peak, pt(-0.75, 0.52 * s, -0.37), foot, pt(1.37, 0.49 * s, 0.02)], [(0, 1, 2), (0, 2, 3)], STEEL
        )


def build():
    # Keep unrelated instance placement deterministic.
    for name, rows in instances.items():
        if name.startswith("trees/"):
            rows[:] = [row for row in rows if not sh.contains_xy(CLEAR, *row[:2])]
    m = Mesh(LAYER)
    paving(m)
    white_structure(m)
    sculpture(m)
