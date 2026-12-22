"""University Town library. Polar coordinates about the flag plaza in sheet metres."""

from terrain import *

# 1-12, H=40.1. The heights of the setbacks and the reading-room roof
# use proportions from the central plaza aerial, not floor surveys.
HEIGHT = 40.1
FRONT = 67.5
REAR_ROOF = 125.63
SKYLIGHT = (90.68, 102.58)
PORTICO = [xy(-61, v, A) for v in (-9.34, -3.52, 3.52, 9.34)]
CORNICE = 28.4
stone = "a77869"
reveal = "875239"
pale = "dcded4"
steel = "576668"
glass = "304957"
shade = "22313e"


def sector(a, b, r, R):
    return arc(0, 0, r, R, radians(a), radians(b), max(3, ceil((b - a) * 1.65)))


def polar(m, t):
    return m.frame(0, 0, radians(t))


def screen(B, x, z, w, h, n, sign=1):
    """Recessed glass, with a light grid and dark horizontal sunshades."""
    B(x, 0, z, 0.26, w, h, glass)
    for v in np.linspace(-w / 2, w / 2, n + 1):
        B(x + sign * 0.16, v, z, 0.11, 0.072, h, steel)
    for j in range(1, round(h / 0.96)):
        B(x + sign * 0.21, 0, z + j * h / round(h / 0.96), 0.18, w, 0.072, "384851")


# 2022 plaza aerial, native crop (1340,779)..(1890,1159). Repeated
# nosings below and above the column bases have different counts. Keep
# the shared endpoints exact even if a survey later changes either count.
APRON, THRESHOLD = 1.962, 6.08
LANDING = APRON + (THRESHOLD - APRON) * 18 / 32
FLIGHTS = [(53.92, 59.68, APRON, LANDING, 18), (61.74, 66.22, LANDING, THRESHOLD, 14)]
paving = "c4c0ba"


def stair_slabs():
    for start, end, low, high, count in FLIGHTS:
        step = (end - start) / count
        for j in range(count):
            yield start + step * j, start + step * (j + 1), low + (high - low) * (j + 1) / count
    yield FLIGHTS[0][1], FLIGHTS[1][0], LANDING
    yield FLIGHTS[1][1], 70.2, THRESHOLD


def stairs(m):
    B = m.frame(0, 0, A)
    for a, b, top in stair_slabs():
        B(-(a + b) / 2, 0, top - 0.29, b - a, 22, 0.29, paving)
        if b - a < 0.5:
            B(-a - 0.017, 0, top - 0.028, 0.054, 22.01, 0.03, "ada9a3")
    # Sloping soffit and exposed edges, visible obliquely from the plaza.
    # The short upper run clears the ground. Keep a recessed backing wall.
    B(-66.76, 0, 1.88, 1.08, 21.94, THRESHOLD - 2.08, reveal)
    B(-60.72, 0, 1.9, 2.09, 21.94, LANDING - 2.15, reveal)
    for a, b, low, high, count in FLIGHTS:

        def edge(u, v, z):
            return (*xy(-u, v, A), z)

        m.quad(
            edge(a, -11, low - 0.43),
            edge(b, -11, high - 0.43),
            edge(b, 11, high - 0.43),
            edge(a, 11, low - 0.43),
            "837975",
        )
        for s in (-1, 1):
            v = 11 * s
            m.quad(
                edge(a, v, low - 0.43),
                edge(a, v, low - 0.14),
                edge(b, v, high - 0.14),
                edge(b, v, high - 0.43),
                paving,
            )
            for j in range(0, count, 2):
                h = low + (high - low) * (j + 1) / count
                t = a + (j + 0.5) * (b - a) / count
                m.beam(edge(t, s * 10.91, h), edge(t, s * 10.91, h + 0.98), 0.026, 0.026, steel)
            for z in (0.29, 0.49, 0.69, 1.01):
                m.pipe(
                    [edge(a, s * 10.91, low + z), edge(b, s * 10.91, high + z)],
                    0.036 if z > 1 else 0.018,
                    "939da0",
                )
    for s in (-1, 1):
        for a, b, z in list(stair_slabs())[-2:]:
            for h in (0.29, 0.49, 0.69, 1.01):
                B(-(a + b) / 2, 10.91 * s, z + h - 0.026, b - a, 0.053, 0.052, "939da0")
            for t in np.linspace(a, b, ceil(b - a) + 1):
                B(-t, 10.91 * s, z, 0.05, 0.05, 1.01, steel)


def entrance(m):
    B = m.frame(0, 0, A)
    stairs(m)
    # Recessed glazed wall behind the two side galleries and central doors.
    B(-70.37, 0, THRESHOLD, 0.64, 33.4, 9.04, shade)
    for j in range(-12, 13):
        B(-69.98, j * 1.38, THRESHOLD, 0.16, 0.066, 8.87, steel)
    for h in (6.12, 8.79, 10.37, 12.38, 14.6):
        B(-69.96, 0, h, 0.16, 33.2, 0.085, steel)
    B(-69.94, 0, 7.33, 0.09, 24.6, 0.105, "2e566a")
    B(-69.86, 0, 6.09, 0.16, 4.16, 2.68, glass)
    for h in (6.1, 8.68):
        B(-69.72, 0, h, 0.13, 4.2, 0.1, "79858a")
    for j in range(-2, 3):
        B(-69.73, j * 1.035, 6.09, 0.13, 0.066, 2.64, steel)
        if j in (-1, 1):
            for off in (-0.105, 0.105):
                B(-69.62, j * 1.035 + off, 6.81, 0.068, 0.038, 0.84, pale)
    # Vertical frames flank the central entrance. Keep the side panels glazed.
    for s in (-1, 1):
        B(-69.73, 4.82 * s, 6.08, 0.24, 0.59, 6.24, "343a3e")
        B(-69.77, 2.53 * s, 6.08, 0.19, 0.86, 2.04, "2a3236")
        B(-69.65, 2.53 * s, 6.17, 0.046, 0.74, 1.86, "76888b")
        B(-69.79, 7.92 * s, 8.54, 0.12, 1.37, 0.073, steel)
        B(-66.8, 12.32 * s, 1.93, 7.1, 0.9, 10.44, stone)
        for z in (6.04, 10.38):
            B(-68.16, 14.45 * s, z - 0.55, 4.08, 7.1, 0.55, "989d9c")
        # Openings below the low wall flanking the entrance.
        B(-66.54, 17.14 * s, 4.93, 1.2, 8.76, 1.14, stone)
        for j in range(7):
            B(-66.54, (13.09 + 1.33 * j) * s, 0.16, 1.2, 0.64, 4.77, stone)
    # Lower piers stand on the intermediate landing. A separate, recessed
    # row rises through the BACK of the canopy to the curved lintel.
    for x, y in PORTICO:
        m.beam((x, y, LANDING), (x, y, 12.36), 0.52, 0.52, pale, 36)
        m.beam((x, y, 12.21), (x, y, 12.38), 0.55, 0.6, "9b9a95", 32)
        m.beam((x, y, 12.12), (x, y, 12.22), 0.53, 0.54, "5a564d", 32)
    for v in (-10.32, -3.44, 3.44, 10.32):
        x, y = xy(-67.4, v, A)
        m.beam((x, y, 13.34), (x, y, 15.14), 0.49, 0.49, pale, 32)
    B(-64.05, 0, 12.34, 11.7, 25.66, 1.03, stone)
    B(-64.05, 0, 12.32, 11.57, 25.52, 0.03, "826052")
    B(-64.05, 0, 13.37, 11.54, 25.51, 0.04, "927e72")
    for t in np.linspace(-12.36, 12.36, 9):
        B(-63.66, t, 13.41, 10.6, 0.22, 0.17, "ad9180")
        m.beam((*xy(-58.52, t, A), 13.48), (*xy(-67.61, t, A), 14.5), 0.069, 0.069, "b6ab9e")
    # Two horizontal rails and a row of closely spaced vertical pickets.
    for v in np.linspace(-12.55, 12.55, 209):
        B(-58.56, v, 13.41, 0.025, 0.024, 0.79, "bec2be")
    for u in (-58.56, -68.81):
        for v in np.linspace(-12.55, 12.55, 17):
            B(u, v, 13.4, 0.04, 0.045, 0.92, steel)
        for z in (13.46, 14.17, 14.31):
            B(u, 0, z, 0.054, 25.16, 0.05, "a3a9ab")
    tags["图书馆正门"] = [*xy(-66, 0, A), 8]


def window_bays(m, a, b, z, H, floor):
    # One narrow opening BETWEEN pairs, not one on each side of
    # every pair. The two storeys alongside the lobby shift half a bay.
    cursor = a
    pitch = 3.13
    for i in range(43):
        angle = 112.17 + i * pitch / 2
        paired = i % 2 == (0 if floor < 2 else 1)
        width = 1.37 if paired else 0.55
        half = degrees(width / 2 / FRONT)
        if angle - half < a or angle + half > b:
            continue
        m.skin(sector(cursor, angle - half, FRONT, FRONT + 0.6), z + H - 0.64, stone, z + 1.08)
        cursor = angle + half
        B = polar(m, angle)
        B(FRONT + 0.39, 0, z + 1.08, 0.09, width + 0.05, H - 1.72, shade)
        for s in (-1, 1):
            B(FRONT + 0.291, s * (width / 2 - 0.023), z + 1.08, 0.115, 0.052, H - 1.72, "3b4146")
        if paired:
            B(FRONT + 0.12, 0, z + 1.08, 0.37, 0.20, H - 1.72, "e4e7e8")
        B(FRONT + 0.15, 0, z + 1.08, 0.46, width, 0.059, "967364")
        B(FRONT + 0.28, 0, z + 2.31, 0.093, width, 0.038, steel)
        B(FRONT + 0.27, 0, z + H - 0.71, 0.135, width, 0.07, "313338")
    m.skin(sector(cursor, b, FRONT, FRONT + 0.65), z + H - 0.64, stone, z + 1.08)


def facade(m):
    # Narrow slit, paired lights with a pale centre mullion, narrow slit.
    # Look into the real openings, rather than painting windows on the wall.
    lo, hi = 108.9, 178.62
    lower = sector(lo, hi, FRONT + 0.52, 90.72).difference(axial(box(-70.2, -16.8, -55, 16.8)))
    m.skin(lower, 14.69, shade, 5.87)
    m.skin(sector(lo, hi, FRONT + 0.52, 90.72), CORNICE, shade, 14.68)
    H = (CORNICE - 5.88) / 5
    for floor in range(5):
        z = 5.88 + floor * H
        lobby = floor < 2
        balcony = floor >= 3
        spans = [(lo, 134.47), (162.63, hi)] if lobby else [(lo, hi)]
        for start, end in spans:
            if balcony:
                # Open balcony spans the top two storeys.
                spans_here = [(start, 112.1), (119.26, end)]
            else:
                spans_here = [(start, end)]
            for a, b in spans_here:
                for bottom, top in ((z, z + 1.08), (z + H - 0.64, z + H)):
                    m.skin(sector(a, b, FRONT, FRONT + 0.63), top, stone, bottom)
                window_bays(m, a, b, z, H, floor)
    # Full-height reveals on the inset gallery. The parapet is open.
    F = polar(m, 115.68)
    F(67.24, 0, 19.35, 0.19, 8.52, 9.04, shade)
    screen(F, 67.08, 19.56, 8.12, 3.49, 6, -1)
    for s in (-1, 1):
        F(66.77, s * 4.12, 19.25, 1.48, 0.54, 9.15, stone)
    for z in (19.24, 27.96):
        F(66.8, 0, z, 1.53, 8.73, 0.45, stone)
    F(66.43, 2.6, 19.65, 0.81, 0.84, 8.34, pale)
    F(66.51, 0, 22.68, 1.48, 8.14, 0.33, "838b88")
    for v in np.linspace(-3.8, 3.8, 10):
        F(65.93, v, 22.97, 0.05, 0.065, 1.13, steel)
    for z in np.arange(23.09, 24.18, 0.25):
        F(65.91, 0, z, 0.06, 7.86, 0.054, "9daba6")
    # Gallery piers and shadow under the raised reading rooms.
    for angle in np.linspace(109.9, 177.7, 19):
        if abs(angle - 148.55) < 11:
            continue
        x, y = xy(68.55, 0, radians(angle))
        m.beam((x, y, 0.14), (x, y, 6.02), 0.485, 0.485, pale, 16)
    m.skin(sector(lo, hi, 76.09, 90.52), 5.86, "354957", 0.13)
    for t in np.arange(lo, hi, 1.59):
        polar(m, t)(75.92, 0, 0.14, 0.41, 0.114, 5.79, steel)
    # Solid end with glazed end-wall return and recessed horizontal fins.
    B = polar(m, lo)
    B(79.5, 0, 5.86, 24.6, 0.64, 22.8, stone)
    F = m.frame(*xy(79.5, 0, radians(lo)), radians(lo) - pi / 2)
    screen(F, 0.44, 6.5, 18.7, 20.93, 13)
    for z in (6.53, 11.02, 15.55, 20.06, 24.56, 27.32):
        F(0.91, 0, z, 1.1, 19.6, 0.31, pale)
    entrance(m)


def roof(m):
    # Plan lines 36595..36602 and 36793..36798 locate two open radial grids.
    # Recessed rooms and the open roof gallery behind the row of round piers.
    # Stop at the solid ends. The side roof returns to the lower west wing.
    for j in range(11):
        a = 121.4 + 4.75 * j
        m.skin(sector(a, a + 4.75, 75.8, 82.63), 33.66, stone if j % 2 else shade, CORNICE)
        if j % 2 == 0:
            for angle in np.linspace(a + 0.13, a + 4.62, 6):
                polar(m, angle)(75.74, 0, CORNICE, 0.15, 0.075, 5.21, steel)
            for z in (29.49, 31.21, 32.87):
                m.skin(sector(a, a + 4.75, 75.65, 75.86), z + 0.068, steel, z)
    for z in (28.64, 28.94, 29.25):
        m.skin(sector(109, 178.55, 67.67, 67.72), z + 0.048, steel, z)
    for a in np.linspace(109, 178.55, 53):
        polar(m, a)(67.71, 0, CORNICE, 0.045, 0.051, 0.91, "8e9393")
    for a, b, r, R, z in [(107.1, 188, FRONT, 82.7, 34.27), (124.28, 165, 110.2, REAR_ROOF, HEIGHT)]:
        front = r < 100
        edge, inner = (69.8, 75.55) if front else (117.72, 123.5)
        for l, h in [(r, edge), (inner, R)]:
            m.skin(sector(a, b, l, h), z, stone, z - 0.65)
            m.skin(sector(a, b, l + 0.09, h - 0.09), z + 0.008, "aaa39b")
        for t in np.linspace(a + 0.64, b - 0.64, 19 if front else 11):
            B = polar(m, t)
            if front:
                x, y = xy(68.54, 0, radians(t))
                if t < 108.9:
                    B(74.99, 0, 5.87, 15.06, 1.01, z - 6.47, stone)
                elif t > 186.46:
                    m.beam((x, y, 22.87), (x, y, z - 0.59), 0.45, 0.45, pale, 24)
                elif t < 178.62:
                    m.beam((x, y, CORNICE), (x, y, z - 0.59), 0.45, 0.45, pale, 24)
            B((r + R) / 2, 0, z - 0.81, R - r, 0.34, 0.23, pale)
        for t in (a, b):
            polar(m, t)((r + R) / 2, 0, z - 0.65, R - r, 0.54, 0.65, stone)
    for idx, g in chains("建筑构架"):
        if not 36759 <= idx <= 37315:
            continue
        x, y = g.centroid.coords[0]
        h = 34.27 if hypot(x, y) < 90 else HEIGHT
        m.skin(line(g, 0.115), h - 0.08, pale, h - 0.35)
    # Roof light between the wings. Three alternating banks of cross members.
    m.skin(sector(120.6, 164.3, *SKYLIGHT), 32.12, "526c73", 0.35, glass)
    for idx, g in chains("WINDOW"):
        if 36857 <= idx <= 37276:
            m.skin(line(g, 0.148), 32.31, "a8adac", 32.09)
    for r in np.arange(91.6, 102.4, 1.11):
        for a, b in [(121.4, 127.46), (136.22, 143.71), (151.25, 158.08)]:
            m.skin(sector(a, b, r, r + 0.13), 32.37, pale, 32.1)
    # Tall louvred screen visible behind the open front arcade.
    m.skin(sector(124.9, 164.1, 101.43, 110.36), HEIGHT - 0.16, glass, 32.11)
    for h in np.arange(32.46, 39.87, 0.67):
        m.skin(sector(124.9, 164.1, 101.21, 101.46), h + 0.088, steel, h)
    for t in np.linspace(124.9, 164.1, 49):
        polar(m, t)(101.26, 0, 32.22, 0.37, 0.108, 7.68, "414c4c")
    for r in (82.9, 88.7):
        m.skin(sector(109.7, 178.8, r, r + 0.36), 29.18, pale, 28.36)
    for t in np.linspace(110, 169, 22):
        polar(m, t)(85.9, 0, 28.43, 6.8, 0.34, 0.58, "bcb4ab")
    tags["图书馆采光顶"] = [*xy(-96, 0, A), 33]


def rear(m):
    from field_details import library_back

    # The 40.1 m height on the plan includes the top screen.
    h = HEIGHT - 5.98
    m.skin(sector(124.9, 164.97, 102, 125.31), h, glass, 0.18)
    library_back(m, 124.9, 164.97, 125.58, h)
    # The slope photograph looks east at the southwest end of the stack.
    # End glazing lies along the measured return 63763.
    for t, sign in ((164.97, 1), (124.9, -1)):
        F = m.frame(*xy(113.64, 0, radians(t)), radians(t) + sign * pi / 2)
        F(0, 0, 0.14, 0.58, 24.32, h - 0.17, stone)
        screen(F, 0.4, 5.78, 15.51, 26.2, 11)
        for z in np.linspace(5.61, 31.63, 7):
            F(0.67, 0, z, 0.77, 15.71, 0.41, pale)
        for v in (-8.9, 8.9):
            F(0.65, v, 0.2, 1.81, 2.31, 33.85, stone)
        for z in np.arange(6.5, 32, 0.39):
            F(0.85, -9.95, z, 1.42, 1.05, 0.088, "a6aaac")
        for z in (10.1, 18.8, 27.59):
            F(1.33, 0, z, 1.52, 15.5, 0.4, pale)
    for t in (120.63, 164.28):
        sign = 1 if t > 150 else -1
        B = m.frame(*xy(96.6, 0, radians(t)), radians(t) + sign * pi / 2)
        screen(B, 0.27, 0.31, 11.91, 31.73, 9)
        for j in range(8):
            B(0.54, 0, 1.05 + 4.27 * j, 0.88, 12.02, 0.66, pale)
            for z in (0.15, 0.48, 0.81):
                B(0.69, 0, 2.2 + 4.27 * j + z, 0.31, 12.11, 0.069, steel)
    tags["图书馆西立面"] = [*xy(125.6, 0, radians(149)), 21]


def library(m):
    blocks.append(chain(63763, 63776).union(chain(63843, 63847)))
    tags["图书馆"] = [-70, 39, HEIGHT]
    facade(m)
    rear(m)
    roof(m)
    west_wing(m)
    # Stacked white spandrels at the shorter wing and the inscription pier.
    B = polar(m, 183)
    B(70, 0, 1.68, 7.9, 7.86, 32.49, stone)


def music_link(m):
    # The connecting walls are plan segments 63777 and 63788.
    bridge = P([points(63777)[0], points(63777)[-1], points(63788)[0], points(63788)[-1]])
    m.skin(bridge.buffer(0.48), 12.65, "8e8a83", 0.31, "304957")
    for j in range(3):
        m.skin(bridge.buffer(0.71), 0.66 + 4.13 * j, pale, 0.29 + 4.13 * j)
    m.skin(bridge.buffer(0.81), 13.09, pale, 12.62)
    for i in (63777, 63788):
        a, b = points(i)
        w = dist(a, b)
        F = m.frame(*mix(a, b, 0.5), atan2(b[1] - a[1], b[0] - a[0]))
        for t in np.linspace(-w / 2, w / 2, 9):
            F(t, 0.51, 0.33, 0.085, 0.18, 12.27, steel)
        for level in range(3):
            for h in (0.91, 1.67, 2.43, 3.19, 3.95):
                F(0, 0.55, level * 4.13 + h, w, 0.18, 0.058, steel)
    # The south stair rises west, narrowing against the curved wall.
    # Outside edges 36770 / 36773 and short returns 36765 / 36766.
    a, b = points(36773)
    direction = atan2(a[1] - b[1], a[0] - b[0])
    u, v = xy(0, -2.29, direction)
    x, y = b[0] + u, b[1] + v
    stairs = Mesh("relief/音乐厅南阶")
    B = stairs.frame(x, y, direction)
    F = m.frame(x, y, direction)

    def inner(t):
        return -2.24 + 2.44 * (t / 9.32) ** 0.84

    for j in range(17):
        t = j * 0.395 + 0.1975
        width = 2.27 - inner(t)
        center = (2.27 + inner(t)) / 2
        B(t, center, 0.09, 0.395, width, 0.21 + 0.161 * (j + 1), "bbb8ad")
        F(t - 0.162, center, 0.301 + 0.161 * (j + 1), 0.075, width, 0.009, "c8c3ba")
    landing = [
        xy(t, v, direction)
        for t, v in [(6.715, inner(6.715)), (9.32, inner(9.32)), (9.32, 2.27), (6.715, 2.27)]
    ]
    from concert import SOUTH, SOUTH_DOOR, skin

    left, right, h, _, _ = SOUTH_DOOR
    sill = P([skin(SOUTH, t, h, -0.33)[:2] for t in np.linspace(left, right, 8)])
    landing = translate(P(landing), x, y).union(sill).convex_hull
    stairs.skin(landing, h, "b2ada2", 0.15)
    ground_keep.append(landing)
    for sign in (-1, 1):

        def pin(t, z):
            u, v = xy(t, inner(t) + 0.08 if sign < 0 else 2.18, direction)
            return x + u, y + v, z

        run = list(np.linspace(0, 6.715, 9))
        if sign > 0:
            run.extend([8.0, 9.32])
        for t in run:
            h = 0.3 + 2.737 * min(1, t / 6.715)
            m.beam(pin(t, h), pin(t, h + 1.04), 0.028, 0.028, steel)
        for h in (0.64, 0.85, 1.06, 1.34):
            m.pipe([pin(t, h + 2.737 * min(1, t / 6.715)) for t in run], 0.023, steel)
    tags["音乐厅南阶"] = [x, y, 3.4]
    ground_keep.append(translate(rect(*xy(4.3, 0, direction), 10, 5, direction), x, y))


def west_wing(m):
    # 63772..63776. The old rectangular block projected into the hall's south stair.
    a, b = 178.55, 194.69
    inner, outer = 67.58, 87.77
    shell = sector(a, b, inner, outer)
    m.skin(shell, 22.38, glass, 5.84)
    for j in range(4):
        z = 5.84 + j * 4.13
        m.skin(shell.buffer(0.27), z + 0.91, pale, z)
        for dz in (1.51, 2.22, 2.93, 3.64):
            m.skin(shell.buffer(0.16), z + dz + 0.087, steel, z + dz)
    for t in np.linspace(a, b, 15):
        for r in (inner, outer):
            polar(m, t)(r, 0, 5.84, 0.24, 0.084, 16.6, steel)
    m.skin(shell.buffer(0.37), 22.89, pale, 22.36)
    m.skin(shell.buffer(-0.52), 22.96, "a8a299", 22.88)
    F = m.frame(*xy((inner + outer) / 2, 0, radians(b)), radians(b) + pi / 2)
    for v in np.linspace(-9.8, 9.8, 14):
        F(0.045, v, 5.85, 0.15, 0.08, 16.49, steel)
        F(0.15, v, 22.89, 0.052, 0.052, 1.01, steel)
    for h in (0.43, 0.69, 1):
        F(0.15, 0, 22.89 + h, 0.057, 19.73, 0.044, steel)
        for r in (inner, outer):
            m.skin(sector(a, b, r, r + 0.06), 22.92 + h, steel, 22.87 + h)
    for t in (180.1, 186.6, 193.1):
        for r in (69, 77.5, 86):
            polar(m, t)(r, 0, 0.08, 0.83, 0.83, 5.8, pale)
    # Recessed strip linking the library and the covered glass spine.
    m.skin(sector(164.1, 187.87, 88.2, 92.67), 28.44, glass, 3.95)
    for z in np.arange(4.03, 28.5, 4.02):
        m.skin(sector(164, 187.95, 87.87, 92.99), z + 0.53, pale, z)
        for dz in (0.86, 1.61, 2.36, 3.11):
            if z + dz < 28.4:
                m.skin(sector(164.1, 187.9, 92.66, 92.81), z + dz + 0.108, steel, z + dz)
    for t in np.arange(164.2, 187.9, 1.17):
        polar(m, t)(92.69, 0, 4, 0.19, 0.12, 24.44, steel)
    for r in (82.8, 87.25):
        m.skin(sector(169.8, 187.9, r, r + 0.22), 28.97, pale, 28.4)
    for t in np.arange(170.1, 187.9, 1.55):
        polar(m, t)(85.07, 0, 28.44, 4.69, 0.148, 0.43, pale)
