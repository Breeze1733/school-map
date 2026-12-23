"""Gymnasium. Plan coordinates from the sheet, heights and bay spacing estimated."""

from math import atan2, ceil, cos, dist, sin, tau

from terrain import Mesh, P, blocks, box, faces6, join, mix, points, shape

LAYER = "block/体育馆"
STONE = "e7e6de"
PIER = "b6aa98"
METAL = "676f70"
GLASS = "345969"
LIGHT = "d7bb80"
FLOOR = 0.16
CROWN, VALLEY, PEAK = 29.7, 11.9, 17.3
PLAN = shape(63789)
# The four narrow projections are the brace feet, not glazed wings.
# Walk anticlockwise from the east wall, taking the midpoint of each pair.
outline = points(63789)
AXES = [mix(outline[i], outline[j], 0.5) for i, j in ((14, 17), (19, 2), (4, 7), (9, 12))]
FEET = [mix(outline[i], outline[i + 1], 0.5) for i in (15, 0, 5, 10)]
CORNERS = [outline[i] for i in (18, 3, 8, 13)]
CENTRE = (AXES[3][0], AXES[0][1])
WINDOWS = (46735, 46705, 46722, 46692)
HALL = P([p for pair in zip(AXES, CORNERS) for p in pair])
BEDS = [shape(i) for i in (22761, 22762, 22765)]
# The slab takes over from the two landings west of the ramp and stair.
EAST = box(-161, 199, -126.71, 282.85)
PAVING = PLAN.buffer(2.2, join_style=2).union(EAST)
for bed in BEDS:
    PAVING = PAVING.difference(bed.difference(PLAN))


def leaf(m, k):
    # A ruled saddle between two adjacent low points, the high corner
    # and the lantern. Adjacent leaves share the full straight ridge.
    a, b = AXES[k], AXES[(k + 1) % 4]

    def pt(u, v):
        return mix(mix((*CENTRE, CROWN), (*a, VALLEY), u), mix((*b, VALLEY), (*CORNERS[k], PEAK), u), v)

    n = 18
    for i in range(n):
        for j in range(n):
            u, v = i / n, j / n
            U, V = (i + 1) / n, (j + 1) / n
            tone = ("dedfdc", "e1e2df", "e3e4e0", "dfe1df")[(i + 3 * j) % 4]
            m.quad(pt(u, v), pt(U, v), pt(U, V), pt(u, V), tone)
        if i % 3 == 0 and i:
            for x, y in ((pt(u, 0), pt(u, 1)), (pt(0, u), pt(1, u))):
                m.beam(x, y, 0.035, 0.035, "b3b8b6", 5)
    m.beam(pt(0, 0), pt(1, 0), 0.15, 0.15, STONE)


def roof_light(m, k):
    # The glazing widens towards the crown. Interpolate the actual
    # transverse edges rather than stretching a radial stripe over the roof.
    a, b, c, d = shape(WINDOWS[k]).bounds
    if k % 2:
        start, end = (d, b) if k == 3 else (b, d)
        axis = 1
    else:
        start, end = (a, c) if k == 0 else (c, a)
        axis = 0

    def point(t, s):
        length = start + (end - start) * t
        r = (length - CENTRE[axis]) / (AXES[k][axis] - CENTRE[axis])
        z = CROWN + (VALLEY - CROWN) * r + 0.85
        w = 2.98 - 1.4 * t
        return (CENTRE[0] + s * w, length, z) if axis else (length, CENTRE[1] + s * w, z)

    n = ceil(abs(end - start) / 2.18)
    for j in range(n + 1):
        p, q = point(j / n, -1), point(j / n, 1)
        m.beam(p, q, 0.053, 0.053, METAL, 6)
        if j in (0, n):
            m.quad(p, q, (*q[:2], q[2] - 2.7), (*p[:2], p[2] - 2.7), "797872")
    for s in (-1, -0.5, 0, 0.5, 1):
        p, q = point(0, s), point(1, s)
        m.beam(p, q, 0.073, 0.073, METAL, 6)
        if abs(s) == 1:
            m.quad(p, q, (*q[:2], q[2] - 2.7), (*p[:2], p[2] - 2.7), "9a9383")
    m.quad(point(0, -1), point(0, 1), point(1, 1), point(1, -1), LIGHT)


def lantern(m):
    x, y = CENTRE
    m.skin(shape(46550), CROWN + 0.16, "b6bab7", CROWN - 3.5, "858b8a")
    m.beam((x, y, 29.8), (x, y, 31.74), 2.45, 4.45, "454f50", 32)
    for i in range(16):
        a = tau * i / 16
        m.beam(
            (x + 2.49 * cos(a), y + 2.49 * sin(a), 29.86),
            (x + 4.48 * cos(a), y + 4.48 * sin(a), 31.74),
            0.1,
            0.145,
            STONE,
            6,
        )
    m.beam((x, y, 31.65), (x, y, 31.98), 5.12, 5.12, STONE, 40)
    m.beam((x, y, 31.98), (x, y, 32.23), 5.03, 0.25, "98a4a8", 40)


def buttress(m, k):
    # Two rectangular sloping members and horizontal ties, embedded in
    # masonry shoes. The support and its roof share the building datum.
    x, y = AXES[k]
    X, Y = FEET[k]
    ang = atan2(Y - y, X - x)
    dx, dy = cos(ang), sin(ang)
    run = dist((X, Y), (x, y))

    def at(t, w, h):
        return (x + t * dx - w * dy, y + t * dy + w * dx, h)

    for side in (-1, 1):
        w = side * 1.13
        m.cuboid(*at(run - 0.66, w, FLOOR), 1.69, 0.83, 0.68, "bab7ad", ang)
        m.add(
            [
                at(r + u, w + v, z)
                for r, z in ((run - 0.55, 0.44), (0, VALLEY + 0.26))
                for u, v in ((-0.7, -0.32), (0.7, -0.32), (0.7, 0.32), (-0.7, 0.32))
            ],
            faces6,
            STONE,
        )
    for j in range(1, 10):
        t = j / 10
        m.cuboid(
            *at((run - 0.55) * t, 0, 0.44 * t + (1 - t) * (VALLEY + 0.26)), 0.36, 1.7, 0.21, "bcc2c0", ang
        )


def facade(m, k, side):
    # Local x goes from the brace to the high corner, depth into the hall.
    a = AXES[k]
    b = CORNERS[k if side == 1 else k - 1]
    length = dist(a, b)
    dx, dy = ((q - p) / length for p, q in zip(a, b))
    ang = atan2(dy, dx)

    def pt(u, v, z):
        return a[0] + dx * u - side * dy * v, a[1] + dy * u + side * dx * v, z

    def block(u, v, z, w, d, h, tone):
        m.cuboid(*pt(u, v, z), w, d, h, tone, ang)

    def top(u):
        return VALLEY + (PEAK - VALLEY) * u / length

    def band(left, right, front, back, lower, upper, tone):
        m.add(
            [
                pt(u, v, top(u) + dz)
                for dz in (lower, upper)
                for u, v in ((left, front), (right, front), (right, back), (left, back))
            ],
            faces6,
            tone,
        )

    # Fascia, clerestory and continuous upper chord.
    band(0, length, -0.12, 2.22, -0.83, 0.09, STONE)
    band(0, length, 1.42, 2.07, -2.03, -0.82, "37464a")
    band(0, length, 0.22, 2.11, -2.21, -1.85, STONE)
    block(length / 2, 1.2, 4.77, length, 1.92, 0.46, STONE)
    # Close behind the recessed arcade, including the taller end bays.
    m.quad(
        pt(0, 1.92, FLOOR),
        pt(length, 1.92, FLOOR),
        pt(length, 1.92, PEAK - 1.93),
        pt(0, 1.92, VALLEY - 1.93),
        "a59787",
    )
    count = round((length - 5.5) / 3.72)
    pitch = (length - 5.5) / count
    for j in range(count + 1):
        u = 3.05 + pitch * j
        block(u, 1.05, FLOOR, 0.69, 1.94, top(u) - 1.92 - FLOOR, PIER)
        block(u, 1.04, FLOOR, 0.77, 2.01, 0.37, "918a80")
        block(u, 1.08, top(u) - 1.94, 0.39, 1.54, 1.24, STONE)
        if j == count:
            continue
        center = u + pitch / 2
        # Small vertical openings between the masonry fins.
        if j == 0 or j == count - 1 or j % 3 == 2:
            block(center, 1.86, FLOOR, 1.43, 0.18, 2.98, "33444b")
            block(center, 1.74, FLOOR, 0.065, 0.1, 2.99, METAL)
            block(center, 1.73, 2.58, 1.44, 0.1, 0.068, METAL)
        else:
            block(center, 1.86, 0.41, 1.11, 0.19, 2.49, "767975")
            for i in range(10):
                block(center, 1.72, 0.5 + i * 0.24, 1.14, 0.15, 0.059, "a3a19a")
    # Two glazed entrance bays flanking each ladder-like support.
    block(1.51, 1.82, FLOOR, 3.02, 0.22, 4.6, GLASS)
    for j in range(4):
        block(0.12 + 0.92 * j, 1.68, FLOOR, 0.083, 0.09, 4.6, METAL)
    for z in (2.92, 3.98):
        block(1.51, 1.67, z, 3.02, 0.12, 0.09, STONE)
    for x in (1.77, 1.99):
        block(x, 1.57, 1.05, 0.043, 0.13, 0.64, STONE)
    # Broad return and an inset of blue glass at the corner.
    block(length - 1.26, 1.09, FLOOR, 2.52, 1.82, PEAK - 0.74 - FLOOR, PIER)
    block(length - 0.09, 0.08, 3.5, 0.18, 0.22, PEAK - 4.24, STONE)
    block(length - 0.56, 0.14, FLOOR, 1.16, 0.16, 3.35, "366d7c")
    block(length - 0.56, 0.14, 3.51, 1.16, 0.17, 0.12, STONE)
    m.quad(
        pt(length - 1.14, 0.048, 3.63),
        pt(length, 0.048, 3.63),
        pt(length, 0.048, 5.12),
        pt(length - 0.06, 0.048, 5.12),
        "42838b",
    )
    m.beam(pt(length - 1.14, 0.045, 3.63), pt(length, 0.045, 5.12), 0.068, 0.068, METAL)
    for i in range(22):
        block(length - 1.35, 0.16, 6 + i * 0.365, 2.16, 0.105, 0.067, "a19587")


def apron(m):
    m.skin(PAVING, FLOOR, "d6cdbc", -0.15)
    # Long paving bands stop at the lawn edges, including the notch
    # for the eastern brace in 22765.
    stripes = []
    for i in range(20):
        y = 200.1 + 4.24 * i
        stripes.append(box(-162, y, -126.71, y + 0.135))
    for x in (-154.23, -135.08, -129.52):
        stripes.append(box(x, 199, x + 0.135, 282.85))
    m.skin(join(stripes).intersection(PAVING).difference(HALL), FLOOR + 0.012, "aa9986")
    for bed in BEDS:
        m.skin(bed.difference(bed.buffer(-0.19, join_style=2)), 0.22, "bcb5a5", -0.04)
        m.skin(bed.buffer(-0.19, join_style=2), 0.19, "719352", -0.04)


def build():
    m = Mesh(LAYER)
    blocks.append(PLAN)
    apron(m)
    m.skin(HALL.buffer(-1.96, join_style=2), 5.16, "898780", -0.15, "988c7e")
    for k in range(4):
        leaf(m, k)
        roof_light(m, k)
        buttress(m, k)
        for side in (-1, 1):
            facade(m, k, side)
    lantern(m)
