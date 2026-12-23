"""Teaching district swimming complex. Survey line IDs refer to plan XY only."""

from itertools import pairwise
from math import atan2, ceil, cos, dist, sin, tau

from tennis import panel
from terrain import L, Mesh, P, box, faces6, ground_keep, join, mix, points, rect, tags

LAYER = "sport/游泳场"
WIRE = "net/游泳场"
CENTRES = (-198.3, -165.1)
Y = 357.3
FLOOR, RIM, WATER = 0.30, 0.335, 0.21
WHITE, SILVER = "efeee4", "a2b6b8"
BASINS = [rect(x, Y, 25, 50) for x in CENTRES]
ROWS = [L(points(i)).bounds for i in range(48347, 48354)]
AISLES = [L(points(i)).bounds[1::2] for i in (48372, 48379, 48387, 48393, 48397)]
STAND = P([(-215.88, 326.78), (-215.88, 374.83), (-218.45, 374.83), (-222.65, 338.13), (-222.65, 326.78)])
# Two intermediate treads between the exposed site surface (-0.058)
# and the gate. The levels and runs are inferred, not plan dimensions.
GATE = [(box(-215.88, y, -213.93, y + 0.5), z) for y, z in [(325.5, 0.06), (326, 0.18)]]
DECK = box(-216, 326.5, -146.39, 388).union(STAND)
# South gate from the break between 48405 and 48346. The north
# enclosure continues over the retaining wall in sports_terrace.
# Keep the full corner post on the pool pad before the concealed cut.
WEST_JOIN = (-215.88, 387.94)
FENCES = [
    ((-213.93, 326.78), (-146.5, 326.78)),
    ((-146.5, 326.78), (-146.5, 354.5)),
    (WEST_JOIN, (-215.88, 374.83)),
]
# Three longitudinal walks. Reserve footings in the same places as the columns.
ARCADES = [(-181.65, 3.48, 2.43, "439e91"), (-149.24, 2.69, 1.94, "af7757")]
BAYS = [332.3 + i * 5 for i in range(11)]
ARCH_X = [CENTRES[0] + s * 13.43 for s in (-1, 1)]
BENCHES = [(x + 0.98, y) for x, *_ in ARCADES for y in (336, 346, 366, 376)]
FRONT = -213.8
STATIONS = [326.78, 332.46, 338.13, 344.25, 350.37, 356.48, 362.6, 368.72, 374.83]
POSTS = [x + s * d for x, _, d, _ in ARCADES for s in (-1, 1)] + ARCH_X


def obstacles():
    for x in POSTS:
        for y in BAYS:
            yield rect(x, y, 0.34, 0.34)
    for y in STATIONS:
        yield rect(FRONT, y, 0.34, 0.34)
    for x, y in BENCHES:
        yield rect(x, y, 0.5, 2.87)
    for x in CENTRES:
        for s in (-1, 1):
            for j in range(10):
                yield rect(x + (j - 4.5) * 2.5, Y + s * 25.33, 0.6, 0.56)
            for y in (335.1, 355.6, 379.7):
                yield rect(x + s * 12.68, y, 0.43, 0.65)


# Annex east elevation. Keep the roof datum separate from the entry's
# street datum. The entrance paving is 16 cm above the building pad.
ANNEX = "block/游泳场配楼"
GLASS = "326472"
ROOF = "514d4a"
SLOTS = "31565e"
FRAME = "465457"


def curved_bays(g):
    # Fit each reveal to the actual faceted wall, keeping both jambs
    # clear of its corners. The narrow vertical lights are from street views.
    for p, q in pairwise(g.exterior.coords):
        if max(p[0], q[0]) < -126.4 or min(p[1], q[1]) < 354.43 or max(p[1], q[1]) > 372.65:
            continue
        if p[1] > q[1]:
            p, q = q, p
        length = dist(p, q)
        if length < 1.6:
            continue
        count = round(length / 1.37)
        for i in range(count):
            x, y = mix(p, q, (i + 0.5) / count)
            yield x, y, atan2(p[0] - q[0], q[1] - p[1])


def frontage(m, g, h, brick):
    bays = list(curved_bays(g))
    # Recess the glazing into real openings in the masonry between sill
    # and lintel. The narrow panes have horizontal divisions in the photos.
    slots = join(rect(x, y, 0.52, 0.45, angle) for x, y, angle in bays)
    door = box(-126.93, 378.19, -126, 382.13)
    side = join(box(-126.8, y - 0.61, -126, y + 0.61) for y in (377.1, 383.23))
    m.skin(g.difference(door), 1.06, brick, -0.21)
    m.skin(g.difference(door.union(slots).union(side)), 3.02, brick, 1.06)
    m.skin(g.difference(slots), 3.94, brick, 3.02)
    m.skin(g, h, ROOF, 3.94, brick)
    for x, y, angle in bays:
        b = m.frame(x, y, angle)
        b(-0.18, 0, 1.06, 0.16, 0.45, 2.88, SLOTS)
        for j in range(1, 15):
            b(-0.088, 0, 1.05 + 0.192 * j, 0.038, 0.45, 0.024, "839493")
        b(-0.03, 0, 1.05, 0.24, 0.5, 0.055, FRAME)
    # Extend the landing into the door recess. Mullions, transom, paired
    # pulls and dark sills are estimates, with no signs or poster textures.
    m.cuboid(-126.67, 380.16, -0.08, 0.44, 3.94, 0.24, "bdbab2")
    m.cuboid(-126.81, 380.16, 0.16, 0.24, 3.94, 2.86, GLASS)
    m.cuboid(-126.65, 380.16, 2.43, 0.12, 3.94, 0.082, FRAME)
    for i in range(-2, 3):
        m.cuboid(-126.65, 380.16 + i * 0.964, 0.16, 0.11, 0.062, 2.86, FRAME)
    for sign in (-1, 1):
        m.cuboid(-126.55, 380.16 + sign * 0.11, 1.01, 0.11, 0.032, 0.57, SILVER)
    for y in (377.1, 383.23):
        m.cuboid(-126.69, y, 1.06, 0.22, 1.22, 1.96, GLASS)
        m.cuboid(-126.54, y, 1.07, 0.09, 0.05, 1.94, FRAME)
        m.cuboid(-126.54, y, 2.42, 0.09, 1.22, 0.06, FRAME)
        m.cuboid(-126.48, y, 1.04, 0.42, 1.34, 0.088, "444846")
    m.cuboid(-125.61, 380.16, 3.04, 1.73, 7.25, 0.16, "d2c7b7")
    m.cuboid(-124.75, 380.16, 3.07, 0.07, 7.29, 0.16, WHITE)
    for y in (377.99, 382.33):
        m.cuboid(-125.8, y, 2.92, 1.31, 0.13, 0.14, FRAME)


def roof_light(m, h):
    # The long roof-side window outline is 48567/68/74. Treat the
    # transverse lines as frame centres, deduplicating coincident strokes.
    west, east = points(48567)[1][0], points(48575)[0][0]
    rows = sorted(
        {
            points(i)[0][1]
            for i in (
                48576,
                48577,
                *range(48578, 48593, 3),
                48594,
                48595,
                48598,
                48600,
                48603,
                48606,
                48608,
                48609,
            )
        }
    )
    lo, hi = rows[0], rows[-1]
    m.cuboid((west + east) / 2, (lo + hi) / 2, h, east - west, hi - lo, 0.26, FRAME)

    def edge(y, z=0):
        return (west, y, h + 0.73 + z), (east, y, h + 0.26 + z)

    for a, b in pairwise(rows):
        p, q = edge(a)
        r, s = edge(b)
        m.quad(p, q, s, r, "395665")
    m.cuboid(west, (lo + hi) / 2, h + 0.25, 0.07, hi - lo, 0.48, FRAME)
    for y in (lo, hi):
        p, q = edge(y)
        m.add([p, q, (west, y, h + 0.26)], [(0, 1, 2)], FRAME)
    for y in rows:
        m.beam(*edge(y, 0.018), 0.038, 0.038, SILVER, 6)
    for x, z in ((west, 0.73), (east, 0.26)):
        m.cuboid(x, (lo + hi) / 2, h + z - 0.03, 0.085, hi - lo + 0.075, 0.1, SILVER)


def annex(m, g, h, brick):
    frontage(m, g, h, brick)
    band = g.difference(g.buffer(-0.24))
    m.skin(band, h + 0.32, "d5c9b5", h - 0.035, brick)
    # Follow the inner arc and its straight north return as one coping.
    trim = L(points(48551) + points(48554)[1:] + [[-146.28, 385.952]])
    m.skin(trim.buffer(0.115, cap_style="flat"), h + 0.24, "c59779", h - 0.02, brick)
    roof_light(m, h)
    m.cuboid(-135.59, 354.39, 0.1, 21.48, 0.16, h - 0.12, "e4e1d5")
    m.cuboid(-123.57, 354.35, 0.13, 1.26, 0.22, 2.38, "31515b")
    m.cuboid(-123.57, 354.19, 2.51, 1.58, 0.52, 0.13, WHITE)
    # Pale wall on the pool side with a high louvred strip.
    m.cuboid(-146.36, 370.2, 0.18, 0.23, 31.42, h - 0.22, "e0ded4")
    for y in (358.5, 365.9, 373.3, 380.7):
        m.cuboid(-146.5, y, 2.58, 0.1, 6.92, 1.18, "495657")
        for j in range(9):
            m.cuboid(-146.58, y, 2.61 + j * 0.13, 0.13, 6.96, 0.052, "a9aea7")
    # Paired life rings against the pool wall, with pale webbing.
    for y in (356.6, 357.7):
        m.cuboid(-146.53, y, 1.63, 0.15, 0.08, 0.27, SILVER)

        def loop(i, y=y):
            return -146.61, y + 0.31 * cos(i * tau / 20), 1.41 + 0.31 * sin(i * tau / 20)

        for i in range(20):
            m.beam(loop(i), loop(i + 1), 0.068, 0.068, "e36128" if i % 5 else WHITE, 6)


def basin(m, fine, x, pool):
    lip = pool.buffer(0.68, join_style=2)
    # The water is an opaque optical surface. Cut the deck all the way
    # through and carry the tiled wall below the waterline.
    m.skin(lip.difference(pool), RIM, "eee5ce", 0.08, "77b9c1")
    m.skin(pool, WATER, "49b5d2")
    for side in (-1, 1):
        edge = x + side * 12.5
        for t in (0.425, 0.495, 0.565):
            fine.cuboid(edge + side * t, Y, RIM, 0.043, 49.95, 0.01, "67777a")
        for j in range(10):
            u = x + (j - 4.5) * 2.5
            end = Y + side * 25
            m.cuboid(u, end, WATER, 0.24, 0.015, RIM - WATER, "164354")
            if side == 1:
                m.cuboid(u, end + 0.31, RIM, 0.34, 0.29, 1.28, "dad9d1")
                fine.cuboid(u, end + 0.155, 0.95, 0.16, 0.04, 0.31, SILVER)
                fine.pipe(
                    [
                        (u + d, end + 0.31, h)
                        for d, h in [(-0.08, 1.6), (-0.08, 1.8), (0.08, 1.8), (0.08, 1.6)]
                    ],
                    0.018,
                    SILVER,
                )
            else:
                m.cuboid(u, end - 0.35, RIM, 0.39, 0.38, 0.43, WHITE)
                m.cuboid(u, end - 0.35, RIM + 0.43, 0.6, 0.56, 0.082, "427ba0")
        for y in (335.1, 355.6, 379.7):
            for offset in (-0.29, 0.29):
                fine.pipe(
                    [
                        (edge + side * t, y + offset, z)
                        for t, z in [
                            (0.31, RIM),
                            (0.31, 0.94),
                            (0.26, 1.10),
                            (0.12, 1.21),
                            (-0.08, 1.24),
                            (-0.27, 1.21),
                            (-0.4, 1.1),
                            (-0.46, 0.94),
                            (-0.46, 0.18),
                        ]
                    ],
                    0.034,
                    SILVER,
                )
            for z in (0.4, 0.68):
                fine.cuboid(edge - 0.46 * side, y, z, 0.09, 0.58, 0.041, SILVER)


def enclosure(m, wire):
    for a, b in FENCES:
        count = ceil(dist(a, b) / 3)
        for j in range(count + 1):
            x, y = mix(a, b, j / count)
            m.cuboid(x, y, FLOOR, 0.087, 0.087, 2.86, "314841")
        m.beam((*a, 3.13), (*b, 3.13), 0.045, 0.045, "314841", 6)
        wire.quad((*a, FLOOR), (*b, FLOOR), (*b, 3.13), (*a, 3.13), "304844")


def arcade(m, fine, x, half, offset, tone):
    # Shallow paired pitches. The outer chord, branch tips, lattice and
    # transverse ties all share the same nodes, even in the end bays.
    for s in (-1, 1):
        u = x + s * offset
        a, b = sorted([x, x + s * half])

        def ridge(t):
            return t, 331.48, 4.52 - 0.09 * abs(t - x)

        panel(m, ridge(a), ridge(b), 50.8, 0.14, tone)
        upper = ridge(u)[2] - 0.16
        lower = upper - 0.47
        m.cuboid(x + s * half, 356.88, ridge(x + s * half)[2] - 0.19, 0.105, 50.8, 0.2, WHITE)
        for h in (lower, upper):
            m.cuboid(u, Y, h - 0.054, 0.105, 50.2, 0.108, WHITE)
        for j, y in enumerate(BAYS):
            m.cuboid(u, y, FLOOR, 0.146, 0.16, lower - FLOOR, WHITE)
            m.cuboid(u, y, FLOOR, 0.25, 0.26, 0.18, "b1b2ac")
            if s == 1:
                m.cuboid(x, y, lower - 0.05, offset * 2, 0.105, 0.11, WHITE)
            for direction in (-1, 1):
                if 0 <= j + direction < len(BAYS):
                    m.beam((u, y, 2.18), (u, y + direction * 1.25, lower), 0.069, 0.048, WHITE, 6)
                    fine.beam((u, y, 2.75), (u, y + direction * 0.63, lower), 0.031, 0.031, WHITE, 5)
            if j:
                fine.pipe(
                    [(u, y - 5 + 0.625 * k, upper if k % 2 else lower) for k in range(9)], 0.032, WHITE, 5
                )
    # Ridge caps and dark floodlights on brackets above the outer chords.
    m.cuboid(x, 356.88, 4.49, 0.16, 50.8, 0.07, tone)
    for y in (342.3, 372.3):
        for s in (-1, 1):
            u = x + s * offset
            m.cuboid(u, y, 4.2, 0.078, 0.08, 0.86, SILVER)
            m.cuboid(u, y, 4.91, 0.16, 0.49, 0.38, "2f3839")
            m.cuboid(u + s * 0.084, y, 4.96, 0.02, 0.42, 0.27, "9ba6a9")
    for u, y in BENCHES:
        if abs(u - x) > half:
            continue
        for d in (-1.16, 1.16):
            m.cuboid(u, y + d, FLOOR, 0.41, 0.12, 0.39, "777b76")
        for d in (-0.16, 0, 0.16):
            m.cuboid(u + d, y, FLOOR + 0.39, 0.145, 2.87, 0.07, "b58b63")


def vault(m):
    # Later bright segmented cover over the western pool only.
    def arch(j, y):
        return CENTRES[0] + 13.43 * j / 12, y, 7.38 - 1.69 * (j / 12) ** 2

    for j in range(-12, 12):
        panel(m, arch(j, 331.55), arch(j + 1, 331.55), 51.5, 0.11, "c7d4d1" if j in (-7, 6) else "ebe7dc")
    for y in BAYS:
        m.pipe([arch(j, y) for j in range(-12, 13, 2)], 0.086, "bcbcb2")
        for s, u in zip((-1, 1), ARCH_X):
            m.cuboid(u, y, FLOOR, 0.15, 0.2, 5.33, WHITE)
            m.beam((u, y, 4.31), arch(s * 10, y), 0.072, 0.072, WHITE)
    for u in ARCH_X:
        m.cuboid(u, Y, 5.4, 0.17, 51.5, 0.21, WHITE)


def stand(m):
    for j, (x, lo, _, hi) in enumerate(ROWS):
        z = FLOOR + 0.34 * (j + 1)
        back = ROWS[j + 1][0] if j + 1 < len(ROWS) else x - 0.8
        # Half steps project into the row below in each of five aisles.
        m.skin(box(back, lo, x, hi).intersection(STAND), z, "c1c0b9", FLOOR - 0.02)
        start = lo
        for a, b in AISLES:
            if a >= hi:
                break
            m.skin(box(x, a, x + 0.39, b), z - 0.17, "b4b2a9", z - 0.36)
            m.skin(box(x - 0.43, start + 0.12, x - 0.06, a - 0.12), z + 0.067, "ac7753", z)
            start = b
        if hi - start > 0.3:
            m.skin(box(x - 0.43, start + 0.12, x - 0.06, hi - 0.12), z + 0.067, "ac7753", z)

    # Taper the high edge with the western retaining line (48367–68).
    def rear(y):
        return -222.65 + max(0, y - 338.13) * 4.2 / 36.70

    def top(x):
        return 5.16 - 0.135 * (x - FRONT)

    for a, b in pairwise(STATIONS):
        rim = [(rear(a), a), (FRONT, a), (FRONT, b), (rear(b), b)]
        m.add([(x, y, top(x) + t) for t in (-0.17, 0) for x, y in rim], faces6, "ae7452")
        m.beam((rear(a), a, 4.57), (rear(b), b, 4.57), 0.067, 0.067, WHITE)
        screen = L([(rear(a), a), (rear(b), b)]).buffer(0.095, cap_style=2)
        m.skin(screen, 3.06, "b9b6ac", -0.06)
    m.cuboid(FRONT, 350.805, 4.78, 0.18, 48.05, 0.25, WHITE)
    for y in STATIONS:
        x = rear(y)
        m.cuboid(x, y, 3.06, 0.17, 0.17, top(x) - 3.2, WHITE)
        m.cuboid(FRONT, y, FLOOR, 0.16, 0.16, 4.7, WHITE)
        m.beam((FRONT, y, 3.32), (FRONT - 1.51, y, 5.21), 0.063, 0.063, WHITE)
        m.beam((FRONT, y, 4.87), (x, y, top(x) - 0.24), 0.088, 0.088, WHITE)


def pools():
    tags["游泳场"] = [-181.7, Y, 3]
    ground_keep.extend([box(-219, 321, -147, 389), box(-222, 325, -215, 376)])
    m = Mesh(LAYER)
    fine = Mesh("fine/游泳场桁架与扶梯")
    cut = BASINS[0].union(BASINS[1]).buffer(0.68, join_style=2)
    for step, z in GATE:
        m.skin(step, z, "cbc6b8", -0.11)
    m.cuboid(-219.26, 326.74, -0.11, 6.76, 0.16, 3.15, "b9b6ac")
    m.skin(DECK.difference(cut), FLOOR, "dbd3c2", -0.14)
    for x, g in zip(CENTRES, BASINS):
        basin(m, fine, x, g)
    for row in ARCADES:
        arcade(m, fine, *row)
    vault(m)
    stand(m)
    enclosure(m, Mesh(WIRE))
