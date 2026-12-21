"""Teaching complex above Yun Lake. Plan in local metres, facade spacing from the 2022 aerials."""

from terrain import *

BRICK = "bb704a"
REVEAL = "935233"
COPING = "cf916a"
GLASS = "304957"
FRAME = "71828a"
DARK = "223d49"
SLAB = "c3bdb0"
RAIL = "737b7d"
BASE = 0.25
STOREY = 4.02
ENTRY = BASE + STOREY
TOP = 53.75
CENTER = shape(30164).centroid.x
WELL = shape(30165)
ATRIUM = shape(30001)
TOWER = shape(30397)
NORTH = points(29997)[0][1]
SOUTH = points(29999)[0][1]
WING = points(30218)
# South and north entrance frames, measured between the two garden beds.
LEFT, RIGHT = sorted(p[0] for p in points(30003))
BAY = (RIGHT - LEFT) / 6


def glazing(B, x, z, w, h, n=4, transom=True, shade=False):
    """The local -Y side faces outwards. Window plane is behind the masonry grid."""
    B(x, 0, z, w, 0.12, h, GLASS if not shade else DARK)
    for i in range(n + 1):
        B(x + w * (i / n - 0.5), -0.08, z, 0.069, 0.094, h, FRAME)
    B(x, -0.12, z - 0.08, w + 0.1, 0.34, 0.1, COPING)
    if transom:
        B(x, -0.093, z + h * 0.73, w, 0.114, 0.086, FRAME)
    if shade:
        for dz in np.linspace(0.21, h - 0.17, 4):
            B(x, -0.235, z + dz, w, 0.39, 0.088, "9c9d96")


def portal(m, north):
    # Central three-storey recess with paired doorways. Keep the entrance clear below the top beams.
    angle = pi if north else 0
    B = m.frame(CENTER, NORTH if north else SOUTH, angle)
    G = m.frame(CENTER, NORTH - 3.18 if north else SOUTH + 3.18, angle)
    width = RIGHT - LEFT
    for side in (-1, 1):
        B(side * (width / 2 + 0.09), 1.65, ENTRY, 0.28, 3.31, 12.16, REVEAL)
    B(0, 3.24, 0.11, width, 0.23, ENTRY - 0.11, REVEAL)
    B(0, 1.67, 16.14, width, 3.36, 0.33, "a9a79f")
    G(0, 0.05, ENTRY, width, 0.11, 12.16, DARK)
    for x in np.linspace(-width / 2, width / 2, 25):
        G(x, -0.078, ENTRY, 0.097, 0.138, 11.95, FRAME)
    for z in (7.18, 7.88, 8.36, 9.25, 10.91, 12.33, 13.11, 14.78, 15.99):
        G(0, -0.085, z, width, 0.16, 0.088, FRAME)
    for x in (-9.19, 0, 9.19):
        G(x, -0.17, ENTRY, 6.82, 0.15, 2.91, "395665")
        G(x, -0.43, 7.19, 7.18, 0.82, 0.17, SLAB)
        for k in range(-3, 4):
            G(x + 1.12 * k, -0.29, ENTRY, 0.091, 0.1, 2.91, "a5afb0")
            if k % 2 == 0:
                for s in (-1, 1):
                    G(x + 1.12 * k + 0.12 * s, -0.38, 5.02, 0.05, 0.075, 0.89, "d4d4c9")
    for i in range(-6, 7):
        if i == 0:
            continue
        z = ENTRY if abs(i) < 3 else 0.16
        B(i * BAY, -0.13, z, 0.83, 1.52, 20.43 - z, BRICK)
    # Piers stop under the long ribbon of windows on the sixth floor.
    for j in range(6):
        z = BASE + STOREY * j
        for i in range(-6, 6):
            if j < 4 and -3 <= i < 3:
                continue
            x = (i + 0.5) * BAY
            w = BAY - (0.52 if j == 5 else 0.79)
            if j == 5:
                B(i * BAY, -0.08, z, 0.48, 0.69, STOREY, BRICK)
            h = 2.11 if j == 5 else 2.48
            start = z + (1.02 if j == 5 else 0.78)
            B(x, -0.065, z, BAY, 0.85, start - z, BRICK)
            B(x, -0.065, start + h, BAY, 0.85, z + STOREY - start - h, BRICK)
            glazing(B, x, start, w, h, 3 if j == 5 else 4, j != 5, j == 4)
    for side in (-1, 1):
        x = side * (6 * BAY + 2.04)
        B(x, 0.08, 0.15, 4.18, 1.29, 24.51, BRICK)
        F = m.frame(CENTER + (x if not north else -x), NORTH + 0.61 if north else SOUTH - 0.61, angle)
        for j in range(6):
            if not north and side == 1 and j == 1:
                continue
            glazing(F, 0, 1.13 + STOREY * j, 1.33, 2.17, 2)
        for j in range(1, 9):
            B(x, -0.576, j * 2.76, 4.05, 0.038, 0.022, REVEAL)
    B(0, 0.15, 24.36, 63.4, 1.34, 0.97, BRICK)
    B(0, -0.64, 24.69, 63.4, 0.15, 0.059, COPING)


def link(m, x0, x1, y, w, count):
    # Recessed, open-air bridges with the parapet set back between the buildings.
    x = (x0 + x1) / 2
    for j in range(count):
        z = ENTRY + j * STOREY
        m.cuboid(x, y, z - 0.42, x1 - x0, w, 0.42, BRICK)
        for s in (-1, 1):
            edge = y + s * (w / 2 - 0.09)
            m.cuboid(x, edge, z, x1 - x0, 0.19, 0.39, BRICK)
            for h in (0.61, 0.85, 1.11):
                m.cuboid(x, edge, z + h, x1 - x0, 0.086, 0.075, RAIL)
            for u in np.linspace(x0 + 0.38, x1 - 0.38, 8):
                m.cuboid(u, edge, z + 0.36, 0.064, 0.092, 0.8, FRAME)


def wing(m):
    # The curved, two-storey west wing follows the wall arc rather than the
    # chord which closes shape(63830). The courtyard to the south stays open.
    outline = P([*WING, (-64.74, 435.15), (-44.32, 435.15), (-40.31, 439.16), (-40.31, 459.58)]).buffer(0)
    g = outline.union(box(-66.46, 430.4, -57.63, 436.52))
    blocks.append(g)
    m.skin(g, 8.62, "837c72", 0.13, BRICK)
    m.skin(g.difference(g.buffer(-0.36)), 9.13, COPING, 8.6, BRICK)
    curve = L(WING)
    for i in range(9):
        a, b = [curve.interpolate((i + k) / 9, normalized=True).coords[0] for k in (0, 1)]
        t = atan2(b[1] - a[1], b[0] - a[0])
        # Keep local -Y facing the outside of the arc.
        angle = t if a[0] > b[0] else t + pi
        B = m.frame(*curve.interpolate((i + 0.5) / 9, normalized=True).coords[0], angle)
        for j in range(2):
            glazing(B, 0, 1.17 + 4.05 * j, 2.21, 1.88, 3)
        B(-1.73, -0.15, 0.13, 0.43, 0.43, 8.44, BRICK)
    B = m.frame(-40.26, 449.28, pi / 2)
    for j in range(2):
        for i in (-7, -3.5, 0, 3.5, 7):
            glazing(B, i, 1.14 + j * 4.05, 2.27, 1.89, 3)
    link(m, -40.33, -30.76, 441.96, 3.48, 2)
    tags["A4 西翼"] = [-53, 445, 9.13]


def roof(m):
    # The atrium is open. Both rooftop stair enclosures flank it, not the end walls.
    rim = ATRIUM.buffer(0.22, join_style=2).difference(ATRIUM)
    m.skin(rim, 25.47, COPING, 24.44, BRICK)
    for side in (-1, 1):
        x = CENTER + side * 23.63
        m.cuboid(x, 432.92, 24.41, 12.81, 14.65, 4.78, BRICK)
        m.cuboid(x, 432.92, 29.19, 12.87, 14.75, 0.19, COPING)
        m.cuboid(x, 432.92, 29.39, 12.25, 14.12, 0.04, "776f68")
        for sign in (-1, 1):
            B = m.frame(x, 432.92 + sign * 7.35, 0 if sign < 0 else pi)
            B(0, -0.04, 24.47, 1.43, 0.133, 2.69, SLAB)
            for u in (-3.27, 3.27):
                glazing(B, u, 25.87, 2.42, 1.02, 2, False)
            for k in range(5):
                u = x + (k - 2) * 2.11
                v = 432.92 + sign * 9.02
                m.cuboid(u, v, 24.44, 1.54, 1.57, 1.65, "dedcd3")
                m.cuboid(u, v + sign * 0.81, 24.82, 1.29, 0.084, 0.95, "879091")
                m.beam((u, v, 26.09), (u, v, 26.15), 0.55, 0.55, FRAME, 10)
    # Rear and front banks as well as collectors on the western stair roof.
    for x, y, n, rows, h in [
        (-28.1, 414.1, 57, 4, 24.46),
        (-28.1, 447.35, 26, 2, 24.46),
        (-11.5, 442.1, 11, 2, 24.46),
        (-28.6, 426.9, 11, 6, 29.43),
    ]:
        for j in range(rows):
            v = y + j * 2.18
            m.cuboid(x + n / 2, v + 1.73, h, n, 0.14, 0.57, FRAME)
            m.cuboid(x + n / 2, v + 0.12, h, n, 0.13, 0.19, FRAME)
            for k in range(n):
                u = x + k
                m.quad(
                    (u, v, h + 0.19),
                    (u + 0.955, v, h + 0.19),
                    (u + 0.955, v + 1.85, h + 0.62),
                    (u, v + 1.85, h + 0.62),
                    "435b70" if k % 4 else "436485",
                )
    tags["A4 内庭"] = [CENTER, 432.9, 24.6]


def main_block():
    m = Mesh("block/A4 教学主楼")
    body = box(-30.79, SOUTH, 32.74, NORTH).union(box(-48.8, SOUTH, -30.7, 425.75))
    body = body.difference(box(-44.78, SOUTH - 1, -39.62, 413.13)).difference(ATRIUM)
    recessed = body.difference(box(LEFT, SOUTH - 1, RIGHT, SOUTH + 3.21)).difference(
        box(LEFT, NORTH - 3.21, RIGHT, NORTH + 1)
    )
    blocks.append(body)
    m.skin(recessed, 16.2, BRICK, 0.12, BRICK)
    m.skin(body, 24.46, "bcb7ab", 16.2, BRICK)
    m.skin(body.difference(body.buffer(-0.34, join_style=2)), 25.34, COPING, 24.45, BRICK)
    for side in (False, True):
        portal(m, side)
    for x, y, t, n, d in [
        (-35.2, SOUTH - 0.07, 0, 2, 4.01),
        (-42.19, 413.02, 0, 1, 5.15),
        (-46.69, SOUTH - 0.07, 0, 1, 2.42),
        (-39.71, 425.85, pi, 4, 4.08),
        (-48.89, 418.93, -pi / 2, 3, 3.94),
        (-30.88, 439.74, -pi / 2, 6, 4.31),
        (32.83, 432.93, pi / 2, 9, 4.33),
    ]:
        B = m.frame(x, y, t)
        for k in range(n):
            u = (k - (n - 1) / 2) * d
            if t == pi / 2 and 5 < u < 12:
                continue
            for j in range(6):
                glazing(B, u, 1.05 + STOREY * j, d - 0.89, 2.32, 3, True, j == 4)
    # Inward-facing spandrels and corridor rails, clear of the opening.
    for x, y, t, w in [
        (CENTER, 425.61, pi, 26.77),
        (CENTER, 440.22, 0, 26.77),
        (-12.36, 432.91, pi / 2, 14.42),
        (14.3, 432.91, -pi / 2, 14.42),
    ]:
        B = m.frame(x, y, t)
        for j in range(1, 6):
            z = BASE + j * STOREY
            B(0, 0, z, w, 0.15, 3.12, DARK)
            B(0, -0.44, z, w, 1, 0.5, SLAB)
            for h in (0.74, 1.11):
                B(0, -0.87, z + h, w, 0.07, 0.065, FRAME)
            for u in np.linspace(-w / 2, w / 2, round(w / 3) + 1):
                B(u, -0.36, z, 0.24, 0.86, 3.91, BRICK)
    m.skin(ATRIUM, 0.27, SLAB, 0.08)
    roof(m)
    wing(m)
    link(m, 32.73, 43.2, 441.92, 5.27, 5)
    tags["A4 教学主楼"] = [CENTER, 420, 25.34]


def tower():
    m = Mesh("block/A5")
    x, y = TOWER.bounds[:2]
    X, Y = TOWER.bounds[2:]
    cx, cy = (x + X) / 2, (y + Y) / 2
    blocks.append(TOWER)
    # Recessed ground and mezzanine. The two short return walls step inwards
    # at the centre of the plan. The upper side slots stand forward of them.
    m.skin(TOWER.buffer(-3.24, join_style=2), 8.84, DARK, 0.12, GLASS)
    m.skin(TOWER, 49.77, "847b71", 8.83, BRICK)
    m.skin(TOWER.difference(TOWER.buffer(-0.8, join_style=2)), TOP, COPING, 49.74, BRICK)
    head = shape(30398)
    m.skin(head, 50.51, "736e65", 49.72, BRICK)
    m.skin(head.difference(head.buffer(-0.34)), 51.02, COPING, 50.49, BRICK)
    m.cuboid(cx + 0.8, cy + 4.1, 50.5, 3.05, 3.01, 3.1, BRICK)
    m.cuboid(cx + 0.8, cy + 4.1, 53.6, 3.17, 3.09, 0.15, SLAB)
    for side in (-1, 1):
        B = m.frame(cx, cy + side * (Y - y) / 2, pi if side > 0 else 0)
        pitch = (X - x - 3.56) / 7
        for i in range(8):
            v = (i - 3.5) * pitch
            width = 0.74 if 0 < i < 7 else 1.88
            B(v, -0.24, 0.14, width, 1.14, 49.35, BRICK)
            if i == 7:
                continue
            u = v + pitch / 2
            w = pitch - (1.32 if i in (0, 6) else 0.71)
            u += 0.28 if i == 0 else -0.28 if i == 6 else 0
            for j in range(9):
                z = 10.37 + 4.05 * j
                glazing(B, u, z, w, 2.59, 2)
                B(u, -0.22, z + 2.61, w, 0.49, 0.16, REVEAL)
            glazing(B, u, 47.1, w, 2.79, 2, False, True)
            B(u, -0.24, 49.72, w + 0.05, 0.64, TOP - 49.72, BRICK)
            B(u, 3.02, 0.17, 0.084, 0.19, 8.41, FRAME)
        B(0, 1.29, 4.17, X - x, 3.78, 0.73, BRICK)
        B(0, 1.29, 7.34, X - x, 3.78, 1.56, BRICK)
        B(0, -0.13, 49.74, X - x, 0.63, TOP - 49.74, BRICK)
        B(0, -0.18, TOP - 0.13, X - x + 0.1, 0.75, 0.13, COPING)
        # Horizontal bands of narrow side lights and a deep five-bay screen.
        C = m.frame(cx + side * (X - x) / 2, cy, side * pi / 2)
        for s in (-1, 1):
            C(12.39 * s, 0.53, 0.14, 9.48, 1.12, 8.74, BRICK)
            for k in (-1, 1):
                glazing(C, s * 12.39 + k * 1.78, 47.07, 2.29, 2.71, 2, False, True)
            for j in range(1, 15):
                C(12.39 * s, -0.032, 3.2 * j, 9.47, 0.062, 0.032, "a96141")
        C(0, 1.39, 0.16, 15.22, 0.32, 49.55, DARK)
        for i in range(6):
            C((i - 2.5) * 3.01, 0.31, 0.14, 0.74, 2.15, 46.66, BRICK)
        for j in range(11):
            z = 1.01 + 4.06 * j
            C(0, 0.98, z - 0.77, 15.32, 0.68, 0.7, BRICK)
            for k in range(-2, 3):
                C(k * 3.01, 1.12, z, 2.31, 0.14, 2.77, GLASS)
                C(k * 3.01, 1.02, z, 0.09, 0.11, 2.77, FRAME)
                C(k * 3.01, 1.02, z + 1.81, 2.31, 0.12, 0.089, FRAME)
        C(0, 0.04, 45.48, 18.42, 1.58, 1.27, BRICK)
        C(0, 0.04, 49.4, 18.42, 1.58, TOP - 49.4, BRICK)
        for h in np.arange(47, 49.4, 0.48):
            C(0, 0.16, h, 15.61, 1.94, 0.16, FRAME)
    # Return canopy at the lake end.
    for side in (-1, 1):
        v = y if side < 0 else Y
        m.cuboid(68.21, v + side * 2.55, 4.19, 12.97, 6.1, 0.59, BRICK)
        m.cuboid(68.21, v + side * 2.55, 4.78, 13.11, 6.23, 0.13, COPING)
        for u in (62.41, 72.59):
            m.cuboid(u, v + side * 4.72, 0.14, 0.51, 0.51, 4.07, BRICK)
    tags["A5"] = [cx, cy, TOP]
    tags["A4 与 A5 连廊"] = [37.3, 441.92, 16.6]


# Heights below are relative to the surrounding walks. Only the plan positions
# and stair breaks are dimensioned. The two main entries share a storey.
RISE = ENTRY - 0.45
EDGE = points(30003)[0][1]
START = points(39640)[-1][1]
AXIS = P([(-13.76, START), (bank_x, START), (bank_x, EDGE), (-25.06, EDGE), (-13.76, 373.8)]).difference(
    water
)
NORTH_X = [points(k)[0][0] for k in (30085, 30114, 30148, 30155)]
LANDING = (points(30114)[1][1], points(30119)[0][1])
STAIR_END = points(30155)[1][1]


def grade(x, y):
    return 0.26 + (RISE - 0.26) * min(1, max(0, (y - START) / (EDGE - START)))


def steps(surface, m, x, X, breaks, levels):
    for a, b, z in zip(breaks[:-1], breaks[1:], levels, strict=True):
        surface.skin(box(x, a, X, b), z, SLAB, 0.12, "a3998c")
        m.cuboid((x + X) / 2, b - 0.05, z + 0.001, X - x, 0.047, 0.009, "e2ddd2")


def northern_stairs(surface, m):
    # Tread lines cross three stair aisles. Use the middle aisle to locate
    # each nosing and the full-width landing in the gap from 457.05 to 458.89.
    y, Y = LANDING
    x, X = NORTH_X[0], NORTH_X[-1]
    upper = sorted(points(k)[0][1] for k in [30087, 30088, 30089, *range(30106, 30114)])
    lower = sorted(points(k)[0][1] for k in range(30090, 30106))
    dz = STOREY / (len(upper) + len(lower) - 1)
    mid = ENTRY - len(upper) * dz
    steps(surface, m, x, X, [NORTH, *upper, y], ENTRY - dz * np.arange(len(upper) + 1))
    surface.skin(box(x, y, X, Y), mid, SLAB, 0.12, REVEAL)
    steps(surface, m, x, X, lower, mid - dz * np.arange(1, len(lower)))
    surface.skin(box(x, NORTH - 3.17, X, NORTH), ENTRY, SLAB, 0.12, REVEAL)
    for i, u in enumerate(NORTH_X):
        path = [(u, NORTH, ENTRY), (u, y, mid), (u, Y, mid), (u, STAIR_END, BASE)]
        if i in (0, 3):
            s = -1 if i == 0 else 1
            for a, b in zip(path, path[1:]):
                m.skin(
                    box(u, a[1], u + 0.42 * s, b[1]),
                    lambda _, v: a[2] + 0.32 + (v - a[1]) / (b[1] - a[1]) * (b[2] - a[2]),
                    BRICK,
                    0.13,
                    REVEAL,
                )
        for h in (0.62, 1.04):
            m.pipe([(a, b, z + h) for a, b, z in path], 0.053, RAIL)
        for a, b in zip(path, path[1:]):
            for k in np.linspace(0, 1, ceil((b[1] - a[1]) / 1.12) + 1):
                _, v, z = mix(a, b, k)
                m.cuboid(u, v, z - 0.16, 0.072, 0.072, 1.23, RAIL)
    tags["A4 北阶"] = [CENTER, (y + Y) / 2, mid + 1.2]


def forecourt(surface, m):
    surface.skin(AXIS, grade, "c9c6bc", 0.1, "998e81")
    for y in np.arange(363, 386, 2.34):
        g = box(-25.06, y, 26.98, y + 0.052).intersection(AXIS)
        m.skin(g, grade(0, y) + 0.013, "969586")
    # The three shallow central risers lead onto a deck around a rectangular lightwell.
    edges = [points(i)[0][1] for i in (30003, 30004, 30005)]
    steps(surface, m, LEFT, RIGHT, edges, [RISE + 0.15, RISE + 0.3])
    deck = box(LEFT, edges[-1], RIGHT, SOUTH + 3.17).difference(WELL)
    surface.skin(deck, ENTRY, "c8c5bc", ENTRY - 0.46, BRICK)
    for y in np.arange(387.6, 412.2, 1.52):
        m.skin(box(LEFT, y, RIGHT, y + 0.044).difference(WELL), ENTRY + 0.008, "a19c91")
    for x in np.arange(-12.21, 14.8, 1.51):
        m.skin(box(x, 387.36, x + 0.035, SOUTH).difference(WELL), ENTRY + 0.009, "a19c91")
    m.skin(WELL, 0.29, "736e65")
    for x in (LEFT, RIGHT):
        m.cuboid(x, 401.23, 0.19, 0.36, 22.1, ENTRY - 0.21, BRICK)
    m.skin(WELL.buffer(0.31, join_style=2).difference(WELL), ENTRY + 0.41, BRICK, ENTRY - 0.48, REVEAL)
    for h in (0.49, 0.78, 1.09):
        m.pipe([(x, y, ENTRY + h) for x, y in WELL.exterior.coords], 0.047, RAIL)
    for p, q in zip(WELL.exterior.coords, list(WELL.exterior.coords)[1:]):
        for k in np.arange(0, 1, 1 / ceil(dist(p, q) / 1.42)):
            u, v = mix(p, q, k)
            m.cuboid(u, v, ENTRY + 0.36, 0.069, 0.069, 0.77, RAIL)
    for x in (LEFT, RIGHT):
        m.cuboid(x, 403.76, ENTRY, 0.31, 16.97, 0.69, BRICK)
        m.pipe([(x, 395.34, ENTRY + 1.09), (x, 412.14, ENTRY + 1.09)], 0.062, RAIL)
        for y in np.arange(395.5, 412, 1.41):
            m.cuboid(x, y, ENTRY + 0.66, 0.063, 0.063, 0.44, RAIL)
    # Two lateral flights descend to the lower, brick-paved forecourt.
    for idx, ids in [(22463, range(30331, 30355)), (22464, range(30510, 30534))]:
        lines = [L(points(i)) for i in ids]
        x, _, X, _ = lines[0].bounds
        edges = [EDGE, *sorted(g.centroid.y for g in lines)]
        mid = (edges[12] + edges[13]) / 2
        heights = np.interp(edges[:-1], [EDGE, edges[12], edges[13], edges[-1]], [RISE, 2.03, 2.03, BASE])
        steps(surface, m, x, X, edges, heights)
        a, b, c, d = shape(idx).bounds
        for k in range(5):
            y = b + (d - b) * k / 5
            z = np.interp(y, edges[:-1], heights) + 0.36
            m.skin(box(a, y, c, y + (d - b) / 5), z, SLAB, 0.1, REVEAL)
            m.skin(box(a + 0.16, y + 0.12, c - 0.16, y + (d - b) / 5 - 0.13), z + 0.38, "617a38", z - 0.02)
        for u in (x + 0.16, X - 0.16):
            m.pipe(
                [
                    (u, t, z + 1.07)
                    for t, z in [(EDGE, RISE), (mid - 0.93, 2.03), (mid + 0.93, 2.03), (edges[-1], BASE)]
                ],
                0.043,
                RAIL,
            )
            for y, z in zip(edges[::3], heights[::3]):
                m.cuboid(u, y, z - 0.14, 0.065, 0.065, 1.27, RAIL)
    tags["A4 南门平台"] = [CENTER, 392.4, ENTRY + 0.7]


def lakeside_trees(m, plant):
    # Inner paving and outer curb are duplicate sets. Keep one outline per pit.
    curb = north_shore.offset_curve(0.38)
    m.skin(line(curb, 0.77), lambda x, y: grade(x, y) + 0.39, "cecbc3", -0.26, "a19e92")
    hedge = north_shore.offset_curve(0.98)
    m.skin(line(hedge, 1.07), lambda x, y: grade(x, y) + 0.91, "617a38", 0.26)
    for t in np.arange(0.61, hedge.length - 0.6, 1.18):
        c = hedge.interpolate(t)
        m.skin(
            disk(c.x, c.y, 0.49, 5),
            lambda x, y: grade(x, y) + 0.99 + 0.048 * sin(2 * t),
            "78953b",
            grade(c.x, c.y) + 0.72,
        )
    for i in range(39427, 39436):
        g = shape(i)
        x, y = g.centroid.coords[0]
        z = grade(x, y) + 0.23
        m.skin(g.buffer(0.13, join_style=2), z, "b3b2af", z - 0.46)
        m.skin(g, z + 0.04, "68834c")
        plant(x, y, z + 0.038, 3.01 + 0.2 * cos(i), 3)
    tags["韵湖弧岸"] = [23.15, 363.9, 2.59]


def grounds(plant):
    surface = Mesh("relief/A4 台地")
    m = Mesh("shore/教学主楼广场")
    for g in [
        box(-59.68, 395.32, 73.48, SOUTH),
        box(32.71, SOUTH, 73.45, 438.9),
        box(-47, 453.63, 42, 478.1),
    ]:
        m.skin(g.difference(drive).difference(water), 0.242, "b38770", 0.06)
        for x in np.arange(g.bounds[0] + 1, g.bounds[2], 5.03):
            m.skin(
                box(x, g.bounds[1], x + 0.44, g.bounds[3]).difference(drive).difference(water),
                0.253,
                "aa9181",
            )
        ground_keep.append(g)
    # P3 and P4 are on the finished brick plaza, above the generic road layer.
    parking = shape(25020).union(shape(25021))
    for _, ring in chains("停车"):
        if ring.is_ring and parking.covers(ring.centroid):
            stall = P(ring)
            m.skin(stall.difference(stall.buffer(-0.089, join_style=2)), 0.274, "efeee1")
            x, y = stall.centroid.coords[0]
            for dx in (-0.67, 0.67):
                m.cuboid(x + dx, y - 1.72, 0.257, 0.54, 0.15, 0.085, RAIL)
    ground_keep.extend([AXIS, box(-25.1, 386, 27.03, 415)])
    forecourt(surface, m)
    northern_stairs(surface, m)
    lakeside_trees(m, plant)
    m.skin(shape(22465).difference(AXIS), 0.29, "749546", 0.1)
    # Turn the raised platform back to grade on the outer edge of each stair.
    breaks = np.linspace(EDGE, 395.356, 7)
    for side, x in ((-1, -25.06), (1, 27.007)):

        def bank(u, v, edge=x):
            return 0.29 + (RISE - 0.29) * (395.356 - v) / (395.356 - EDGE) * max(0, 1 - abs(u - edge) / 4.65)

        for y0, y1 in zip(breaks, breaks[1:]):
            surface.skin(box(x, y0, x + side * 4.65, y1), bank, "749546", 0.17)
    for x, y, w in [
        (-16.34, 396.98, 5.52),
        (18.4, 397.22, 5.13),
        (24.85, 403.81, 4.56),
        (52.7, 417.9, 5.82),
        (45.15, 415.64, 4.53),
        (-32.21, 391, 4.91),
        (-39.44, 388.36, 4.01),
        (32.4, 390.2, 4.27),
        (41.4, 390.2, 4.56),
        (51.2, 390.2, 4.33),
        (62.6, 389.9, 4.55),
        (61.4, 400.3, 4.79),
        (65.9, 408.7, 4.23),
        (16.5, 463.3, 6.21),
        (24.7, 461.2, 6.62),
        (35.1, 464, 6.65),
    ]:
        if plant(x, y, 0.68, w, 2):
            m.skin(rect(x, y, 3.57, 3.57), 0.54, "bbb9af", 0.15)
            m.skin(rect(x, y, 3.23, 3.23), 0.69, "557a31", 0.53)
