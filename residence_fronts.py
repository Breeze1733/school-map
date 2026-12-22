"""Visible approaches along the road west of the first canteen."""

import numpy as np
from terrain import Mesh, box, points, ground_keep, drive, P
from residence_site import graded_surface

C4 = "entry/C4"
D5 = "entry/D5"
RAMP = "entry/D5下坡"
# The green-space returns flank the short C4 flight. The two ROAD2
# segments are the edges of the D5 drive all the way to the facade.
LEFT, RIGHT = points(23339)[0][0], points(23361)[2][0]
CX = (LEFT + RIGHT) / 2
WEST, EAST = points(51344)[0][0], points(51342)[0][0]
RX = (WEST + EAST) / 2
RECESS = box(WEST, 219.6, EAST, 229.4)
MOUTH = P(
    [
        (WEST, 230),
        (EAST, 230),
        *reversed(points(51343)),
        (-414.45, 236),
        (-427, 236),
        *[p for p in reversed(points(51373)) if p[0] > -427],
    ]
)
C4_FOOT = 234.35
D5_FOOT = -405.96
STEP = 0.15
C4_COUNT = 7
D5_COUNTS = (7, 6)
STONE = "948c80"
TILE = "d9d5c8"
METAL = "646865"


def c4():
    m = Mesh(C4)
    width = RIGHT - LEFT
    for i in range(C4_COUNT):
        y = C4_FOOT - 0.32 * (i + 0.5)
        m.cuboid(CX, y, -0.32, width, 0.321, 0.47 + (i + 1) * STEP, STONE)
        m.cuboid(CX, y + 0.135, 0.128 + (i + 1) * STEP, width, 0.053, 0.025, "b5ad9e")
    m.cuboid(CX, 234.62, 0.101, width, 0.56, 0.065, "9c7c6e")
    for u in np.arange(LEFT + 0.09, RIGHT, 0.18):
        m.cuboid(u, 234.62, 0.166, 0.014, 0.56, 0.003, "cbb9a7")
    # The continuous tiled face below the barred windows gets shorter uphill.
    top = 0.15 + C4_COUNT * STEP
    length = -546.16 - RIGHT
    m.cuboid(CX, 230.07, -0.36, width, 4.1, top + 0.36, STONE)
    # The barred ground-floor openings stop at the west return.
    # Continue the red end panel behind the head of the flight.
    m.cuboid(CX, 229.44, top, width, 0.21, 2.78, "af6247")
    bays = np.linspace(RIGHT, -546.16, 12)
    for a, b in zip(bays, bays[1:]):
        u = (a + b) / 2
        m.cuboid(u, 229.44, top, b - a, 0.18, 2.78, "484846")
        m.cuboid(a, 229.59, top, 0.26, 0.32, 2.78, TILE)
        m.cuboid(u, 229.59, top + 0.51, b - a, 0.28, 0.36, TILE)
        m.cuboid(u, 229.59, top + 1.76, 0.88, 0.23, 1.86, "ad5c43")
        for dx in np.arange(a + 0.2, b, 0.19):
            m.cuboid(dx, 229.575, top, 0.023, 0.03, 2.74, METAL)
        for dz in (0.25, 1.42, 2.32):
            m.cuboid(u, 229.608, top + dz, b - a, 0.035, 0.035, METAL)
    m.cuboid(RIGHT + length / 2, 230.42, -0.42, length, 3.06, top + 0.42, "c7ae96")
    m.cuboid(RIGHT + length / 2, 231.91, top - 0.03, length, 0.19, 0.09, "e0ccac")
    for x in np.arange(RIGHT + 0.35, -546.16, 0.35):
        m.cuboid(x, 231.956, -0.15, 0.012, 0.019, top + 0.14, "b29983")
    for z in np.arange(0.12, top - 0.03, 0.14):
        m.cuboid(RIGHT + length / 2, 231.956, z, length, 0.019, 0.012, "a48e7a")


def d5():
    m = Mesh(D5)
    # From the footpath, both flights climb west, interrupted by a landing.
    y = 229.71
    x = D5_FOOT
    z = 0.16
    for count in D5_COUNTS:
        a, b = x, z
        for _ in range(count):
            z += STEP
            m.cuboid(x - 0.158, y, -0.38, 0.316, 1.96, z + 0.33, TILE)
            m.cuboid(x - 0.158, y, z - 0.05, 0.319, 1.99, 0.05, STONE)
            x -= 0.315
        for j in range(3):
            u = a + (x - a) * j / 2
            m.cuboid(u, y + 0.905, b + (z - b) * j / 2, 0.052, 0.052, 0.99, METAL)
        for h in (0.4, 0.68, 0.98):
            m.beam((a, y + 0.905, b + h), (x, y + 0.905, z + h), 0.028, 0.028, METAL)
            m.cuboid(x - 0.66, y + 0.905, z + h, 1.32, 0.045, 0.045, METAL)
        m.cuboid(x - 0.66, y, -0.38, 1.32, 1.96, z + 0.33, TILE)
        m.cuboid(x - 0.66, y, z - 0.05, 1.32, 1.99, 0.05, STONE)
        x -= 1.32
    # Raised north gallery beside the descending drive.
    m.cuboid(x, 229.4, -0.5, 0.43, 2.72, 4.08, TILE)
    m.cuboid((x + EAST) / 2, 228.99, -0.58, x - EAST, 3.26, z + 0.58, TILE)
    for u in np.arange(EAST + 0.14, x, 0.29):
        m.cuboid(u, 230.54, z, 0.033, 0.033, 0.94, METAL)
    m.cuboid((x + EAST) / 2, 230.54, z + 0.94, x - EAST, 0.065, 0.068, METAL)
    m.cuboid((x + D5_FOOT) / 2, 228.35, -0.5, D5_FOOT - x, 0.85, z + 0.5, TILE)
    m.cuboid(x + 1, 228.83, z, 1.75, 0.13, 1.31, "4a413a")
    path = Mesh("paths/D5")
    graded_surface(path, box(D5_FOOT - 0.06, 228.68, -403.5, 235.34).difference(drive), 0.154, "a58676")


def ramp():
    # Stop at the shaded cut under the first bay. The basement layout
    # and the continuation of the ramp are not visible from the street.
    m = Mesh(RAMP)
    w = EAST - WEST
    back, lip = 220.5, 230
    m.quad((WEST, back, -1.45), (EAST, back, -1.45), (EAST, lip, 0.055), (WEST, lip, 0.055), "676561")
    for u in (WEST + 0.08, EAST - 0.08):
        m.cuboid(u, 224.77, -1.84, 0.18, 10.56, 4.1, TILE)
        m.cuboid(u, 230.65, -0.32, 0.18, 1.24, 0.56, TILE)
    m.cuboid(RX, back, -1.8, w, 0.16, 4.1, "27292a")
    m.cuboid(RX, back, 1.12, w, 0.2, 1.46, TILE)
    m.cuboid(RX, 228.17, 2.25, w, 0.82, 0.98, TILE)
    m.cuboid(RX, 230.02, 0.04, w, 0.12, 0.02, "494747")
    path = Mesh("paths/D5车道")
    graded_surface(
        path, MOUTH.difference(drive), lambda x, y: 0.055 - 0.067 * np.clip((y - 230) / 4.9, 0, 1), "787875"
    )


def build():
    ground_keep.extend([box(-587.6, 228.9, -546.1, 234.68), box(-425, 218, -403.1, 235.5)])
    c4()
    d5()
    ramp()
