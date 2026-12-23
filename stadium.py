"""South stadium west stand. Depth runs west from the track axis, station north."""

from sports import tracks
from terrain import Mesh, P, blocks, faces6, instances, sh, shape, xy

X, Y, ANGLE = tracks[0][:3]
LAYER = "stand/南区田径场西看台"
BRICK = "b76b4e"
STONE = "c8c5bc"
IVORY = "ebe8dc"
STEEL = "53646a"
APRON = 0.20
DECK = APRON + 18 * 0.17
CROSS = DECK + 5 * 0.34
REAR = CROSS + 12 * 0.45
BAYS = range(-44, 45, 8)
FLIGHTS = [(side, foot, edge) for side in (-1, 1) for foot, edge in [(65.3, 55.7), (18, 54.5)]]
RUN = 18 * 0.32


def point(d, s, z=None):
    u, v = xy(-d, s, ANGLE)
    p = (X + u, Y + v)
    return p if z is None else (*p, z)


def strip(d, end, lo, hi):
    return P([point(d, lo), point(d, hi), point(end, hi), point(end, lo)])


# Extend the level playing surface through the sprint runout and under the
# colonnade. The ground may fall away under the enclosed rear of the stand.
PAD = strip(35, 60, -66, 74)
PAVING = strip(48.3, 59.6, -65.9, 65.9)
CORE = shape(63790).difference(strip(50, 59.5, -66, 66))
CLEAR = shape(63790).union(PAVING).buffer(2.7)
PIERS = (
    [strip(54.95, 55.45, s - 0.24, s + 0.24) for s in BAYS]
    + [strip(56.05, 56.55, s - 0.24, s + 0.24) for s in (-64, -54, 54, 64)]
    + [strip(52.84, 53.24, s - 0.21, s + 0.21) for s in (-11.8, -4, 4, 11.8)]
    + [strip(54.03, 54.43, s - 0.21, s + 0.21) for s in (-58.4, 58.4)]
)


def clear_stand():
    # Prune after placement to preserve seeded trees on the rest of campus.
    for name, rows in instances.items():
        if name.startswith("trees/"):
            rows[:] = [p for p in rows if not sh.contains_xy(CLEAR, *p[:2])]


def build():
    blocks.append(shape(63790))
    m = Mesh(LAYER)
    m.skin(PAVING, APRON, "aaa99f", 0.08)
    m.skin(CORE, DECK - 0.32, BRICK, -3.4)
    for pier in PIERS:
        m.skin(pier, DECK - 0.24, "abb1af", 0.14)

    def slab(d, end, lo, hi, bottom, top, tone):
        m.cuboid(*point((d + end) / 2, (lo + hi) / 2), bottom, end - d, hi - lo, top - bottom, tone, ANGLE)

    # The light fascia is carried above a continuous shaded passage.
    for lo, hi, edge in [(-44.2, 44.2, 54.5), (-65.3, -44.2, 55.7), (44.2, 65.3, 55.7)]:
        slab(edge, 57.3, lo, hi, DECK - 0.32, DECK, STONE)
        slab(edge - 0.06, edge + 0.27, lo, hi, DECK - 0.57, DECK - 0.04, IVORY)
        slab(59.43, 59.53, lo, hi, 0.24, DECK - 0.38, "495358")
    for s in range(-64, 65, 4):
        slab(59.29, 59.54, s - 0.13, s + 0.13, 0.18, DECK - 0.32, BRICK)
    for side, foot, edge in FLIGHTS:
        access(m, slab, side, foot, edge)
    slab(52.55, 54.5, -12.24, 12.24, DECK - 0.38, DECK, STONE)
    for start, end in [(-59.54, -57.65), (57.65, 59.54)]:
        slab(53.75, 55.7, start, end, DECK - 0.38, DECK, STONE)

    def rail(d, lo, hi, z):
        for h in (0.47, 0.96):
            slab(d - 0.035, d + 0.035, lo, hi, z + h, z + h + 0.055, "acb5b5")
        n = max(1, round((hi - lo) / 2.1))
        for i in range(n + 1):
            s = lo + i * (hi - lo) / n
            slab(d - 0.035, d + 0.035, s - 0.036, s + 0.036, z, z + 0.98, STEEL)

    def return_rail(s, start, end, z):
        for h in (0.47, 0.96):
            slab(start, end, s - 0.035, s + 0.035, z + h, z + h + 0.055, "acb5b5")

    rail(52.62, -12.24, 12.24, DECK)
    for side in (-1, 1):
        for d, a, b in [(54.6, 12.24, 44.2), (55.8, 44.2, 57.65), (53.82, 57.65, 59.54), (55.8, 59.54, 65.3)]:
            rail(d, *sorted((a * side, b * side)), DECK)
        return_rail(side * 44.2, 54.6, 55.8, DECK)
        return_rail(side * 57.65, 53.82, 55.8, DECK)
        return_rail(side * 65.23, 55.8, 57.3, DECK)
        return_rail(side * 44, 73.37, 79.86, REAR + 0.08)
        for d in (73.37, 75.54, 77.71):
            slab(d - 0.04, d + 0.04, side * 44 - 0.035, side * 44 + 0.035, REAR + 0.08, REAR + 1.06, STEEL)

    # Aisles have their own tread profile, with no full-height seating risers
    # across them. The two exposed wings change aisle at the cross passage.
    def tier(start, lo, hi, z, rows, rise, divisions, aisles, bench):
        edges = [lo, *(edge for s in aisles for edge in (s - 0.63, s + 0.63)), hi]
        for j in range(rows):
            d = start + j * 0.85
            top = z + (j + 1) * rise
            slab(d, d + 0.85, lo, hi, DECK - 0.32, top - rise, "949897")
            for a, b in zip(edges[::2], edges[1::2]):
                slab(d, d + 0.85, a, b, top - rise, top, "868c90")
                slab(d + 0.04, d + 0.47, a + 0.06, b - 0.06, top, top + 0.075, bench)
            for s in aisles:
                for k in range(divisions):
                    tread = d + 0.85 * k / divisions
                    slab(
                        tread,
                        tread + 0.85 / divisions,
                        s - 0.63,
                        s + 0.63,
                        top - rise,
                        top - rise + rise * (k + 1) / divisions,
                        STONE,
                    )

    tier(57.3, -65, 65, DECK, 5, 0.34, 2, [-61, -50, -36, -20, -4, 4, 20, 36, 50, 61], "87959e")
    slab(61.55, 63.05, -65, 65, DECK - 0.32, CROSS, STONE)
    tier(63.05, -44.2, 44.2, CROSS, 12, 0.45, 3, [-40, -24, -8, 8, 24, 40], "627585")
    for side in (-1, 1):
        lo, hi = sorted((side * 44.2, side * 65))
        tier(63.05, lo, hi, CROSS, 7, 0.36, 2, sorted([side * 46, side * 55, side * 64]), "ddd9cc")
        for v in (8, 24, 40):
            for offset in (-0.75, 0.75):
                s = side * v + offset
                slab(62.97, 64.93, s - 0.105, s + 0.105, CROSS, CROSS + 1.47, BRICK)
                slab(62.94, 64.96, s - 0.13, s + 0.13, CROSS + 1.47, CROSS + 1.54, STONE)
        # Stepped cheek walls follow the rake of the open seating.
        for start, n, rise, base in [(57.3, 5, 0.34, DECK), (63.05, 7, 0.36, CROSS)]:
            for j in range(n):
                d = start + 0.85 * j
                slab(
                    d,
                    d + 0.85,
                    *sorted((65 * side, 65.3 * side)),
                    DECK - 0.32,
                    base + rise * (j + 1) + 0.48,
                    BRICK,
                )
        slab(61.55, 63.05, *sorted((65 * side, 65.3 * side)), DECK - 0.32, CROSS + 0.48, BRICK)
        slab(69, 69.24, lo, hi, DECK - 0.32, CROSS + 3.04, BRICK)

    slab(73.25, 79.96, -44.2, 44.2, DECK - 0.32, REAR - 0.21, BRICK)
    slab(73.25, 80.17, -44.28, 44.28, REAR - 0.21, REAR + 0.08, STONE)
    slab(79.96, 84.86, -28.3, 28.3, DECK - 0.32, CROSS, BRICK)
    slab(79.96, 84.95, -28.4, 28.4, CROSS, CROSS + 0.18, STONE)
    for s in BAYS:
        slab(79.94, 80.22, s - 0.23, s + 0.23, CROSS + 0.18 if abs(s) < 28 else -3.4, REAR - 0.21, "a76040")
    for s in range(-28, 29, 8):
        slab(84.81, 84.94, s - 0.16, s + 0.16, -3.4, CROSS, "a76040")
    slab(79.95, 80.09, -44.2, 44.2, REAR - 1.23, REAR - 0.34, "46595f")
    rail(79.86, -44, 44, REAR + 0.08)
    canopy(m)


def access(m, slab, side, foot, edge):
    """Parallel to the track, up towards midfield. Open beneath the high end."""
    for j in range(18):
        s = side * (foot - j * 0.32)
        top = APRON + (j + 1) * 0.17
        slab(edge - 1.95, edge, *sorted((s, s - side * 0.32)), max(0.16, top - 0.52), top, STONE)
    for d in (edge - 1.87, edge - 0.08):
        for j in (0, 4, 8, 12, 17):
            s = side * (foot - (j + 0.5) * 0.32)
            z = APRON + (j + 1) * 0.17
            slab(d - 0.04, d + 0.04, s - 0.04, s + 0.04, z, z + 0.96, STEEL)
        for h in (0.46, 0.95):
            m.beam(
                point(d, side * (foot - 0.16), APRON + 0.17 + h),
                point(d, side * (foot - 5.6), DECK + h),
                0.043,
                0.043,
                IVORY,
            )


def canopy(m):
    # FZ: twelve transverse frames, paired stays converging between frames
    # on the spine. The shallow fall to the spine is an estimate.
    def roof(d, s):
        return point(d, s, 17.8 + abs(d - 74) * 0.034)

    for lo in BAYS:
        m.beam(point(74, lo, REAR), point(74, lo, 17.84), 0.26, 0.19, IVORY)
        for d, end in [(54.5, 74), (74, 79.96)]:
            a, b = roof(d, lo), roof(end, lo)
            m.beam((*a[:2], a[2] - 0.43), (*b[:2], b[2] - 0.43), 0.19, 0.19, STEEL, 6)
            if lo == BAYS[-1]:
                continue
            corners = [a, roof(d, lo + 8), roof(end, lo + 8), b]
            bottom = [(x, y, z - 0.28) for x, y, z in corners]
            m.add(bottom + corners, faces6, "e6e6df")
        if lo == BAYS[-1]:
            continue
        s = lo + 4
        m.beam(point(74, s, REAR), point(74, s, 25.65), 0.23, 0.13, IVORY)
        for offset in (-3.85, 3.85):
            for d in (54.7, 79.78):
                m.beam(point(74, s, 25.28), roof(d, s + offset), 0.122, 0.091, IVORY, 6)
        for d in (54.55, 74, 79.91):
            m.beam(roof(d, lo), roof(d, lo + 8), 0.095, 0.095, "c5c9c8", 6)
