"""University Town library. Polar coordinates about the flag plaza in sheet metres."""

from terrain import *

# 1-12, H=40.1. The heights of the setbacks and the reading-room roof
# use proportions from the central plaza aerial, not floor surveys.
HEIGHT = 40.1
FRONT = 67.5
REAR_ROOF = 125.63
SKYLIGHT = (90.68, 102.58)
PORTICO = [xy(-61, v, A) for v in (-9, -3, 3, 9)]
CORNICE = 28.4
stone = "bb7855"
reveal = "875239"
pale = "dcded4"
steel = "576668"
glass = "304957"
shade = "233d49"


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


def entrance(m):
    B = m.frame(0, 0, A)
    # Recessed two-storey entrance and the four round piers in the aerial.
    B(-70.45, 0, 6, 1.34, 26.8, 9.16, shade)
    for j in range(-9, 10):
        B(-69.72, j * 1.39, 6.07, 0.18, 0.087, 8.48, "93a5a2")
    for z in (6.12, 8.58, 9.06, 10.85, 12.65, 14.39):
        B(-69.68, 0, z, 0.14, 25.2, 0.094, steel)
    for v in (-6.95, 0, 6.95):
        B(-69.53, v, 6.09, 0.21, 4.17, 2.69, "395665")
        B(-69.28, v, 8.73, 0.89, 4.4, 0.21, "bfc1ba")
        for t in np.linspace(-2.08, 2.08, 5):
            B(-69.37, v + t, 6.09, 0.19, 0.082, 2.67, pale)
            if abs(t) < 1.6:
                for off in (-0.116, 0.116):
                    B(-69.243, v + t + off, 6.84, 0.07, 0.053, 0.81, "d2d5cf")
    for sign in (-1, 1):
        B(-67.3, 12.4 * sign, 2, 6.9, 0.91, 13.5, stone)
    # Deep tiled eaves and exposed trusses on the canopy.
    B(-64.05, 0, 14.28, 11.7, 25.66, 0.87, stone)
    B(-64.05, 0, 15.15, 11.57, 25.51, 0.08, "a07865")
    for i in range(-16, 17):
        B(-58.187, i * 0.77, 14.28, 0.033, 0.022, 0.87, reveal)
    for x, y in PORTICO:
        m.beam((x, y, 3.7), (x, y, 14.3), 0.52, 0.52, pale, 20)
        m.beam((x, y, 3.64), (x, y, 4.1), 0.67, 0.61, "b2aba1", 16)
    for t in np.linspace(-12.36, 12.36, 9):
        B(-63.7, t, 15.23, 10.8, 0.13, 0.16, "aaa196")
        m.beam((*xy(-58.57, t, A), 15.29), (*xy(-67.61, t, A), 16.46), 0.053, 0.053, "aaaca5")
    for u in (-59.4, -62.7, -65.6):
        B(u, 0, 15.34, 0.081, 24.9, 0.071, steel)
    tags["图书馆正门"] = [*xy(-66, 0, A), 8]


def facade(m):
    # Narrow slit, paired lights with a pale centre mullion, narrow slit.
    # Look into the real openings, rather than painting windows on the wall.
    lo, hi = 108.9, 178.62
    lower = sector(lo, hi, FRONT + 0.52, 90.72).difference(axial(box(-70, -13.2, -55, 13.2)))
    m.skin(lower, 14.69, shade, 5.87)
    m.skin(sector(lo, hi, FRONT + 0.52, 90.72), CORNICE, shade, 14.68)
    pitch = (177.56 - 111.91) / 21
    H = (CORNICE - 5.88) / 5
    for floor in range(5):
        z = 5.88 + floor * H
        lobby = floor < 2
        balcony = floor >= 3
        spans = [(lo, 137.12), (159.91, hi)] if lobby else [(lo, hi)]
        for start, end in spans:
            if balcony:
                # Open balcony spans the top two storeys.
                spans_here = [(start, 112.1), (119.26, end)]
            else:
                spans_here = [(start, end)]
            for a, b in spans_here:
                for bottom, top in ((z, z + 1.08), (z + H - 0.64, z + H)):
                    m.skin(sector(a, b, FRONT, FRONT + 0.63), top, stone, bottom)
                for h in (z + 0.24, z + H - 0.035):
                    m.skin(sector(a, b, FRONT - 0.019, FRONT + 0.01), h + 0.023, "93583f", h)
                cursor = a
                for j in range(21):
                    t = 111.91 + pitch * (j + 0.5)
                    for dt, width in ((-0.95, 0.45), (0, 0.98), (0.95, 0.45)):
                        angle = t + dt
                        l = angle - degrees(width / 2 / FRONT)
                        r = angle + degrees(width / 2 / FRONT)
                        if l < a or r > b:
                            continue
                        m.skin(sector(cursor, l, FRONT, FRONT + 0.6), z + H - 0.64, stone, z + 1.08)
                        B = polar(m, angle)
                        B(FRONT + 0.29, 0, z + 1.08, 0.13, width + 0.08, H - 1.72, shade)
                        if dt == 0:
                            B(FRONT + 0.033, 0, z + 1.08, 0.23, 0.139, H - 1.72, pale)
                        B(FRONT + 0.16, 0, z + 1.09, 0.4, width, 0.055, "d79d78")
                        B(FRONT + 0.19, 0, z + H - 1.23, 0.08, width, 0.06, "50676b")
                        cursor = r
                m.skin(sector(cursor, b, FRONT, FRONT + 0.65), z + H - 0.64, stone, z + 1.08)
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
    for a, b, r, R, z in [(107.1, 188, FRONT, 82.7, 34.27), (124.28, 165, 110.2, REAR_ROOF, HEIGHT)]:
        front = r < 100
        edge, inner = (69.8, 75.55) if front else (117.72, 123.5)
        for l, h in [(r, edge), (inner, R)]:
            m.skin(sector(a, b, l, h), z, stone, z - 0.65)
            m.skin(sector(a, b, l + 0.09, h - 0.09), z + 0.008, "aaa39b")
        for t in np.linspace(a + 0.64, b - 0.64, 19 if front else 11):
            B = polar(m, t)
            if front:
                B(68.54, 0, CORNICE, 0.81, 0.86, z - CORNICE - 0.59, pale)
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
    B(70, 0, 1.68, 7.9, 7.86, 32.49, "945d48")
    for j in range(10):
        B(66.036, -3.55 + j * 0.784, 1.7, 0.06, 0.021, 32.39, "744332")
    for z in np.arange(2.43, 34, 0.795):
        B(66.02, 0, z, 0.061, 7.81, 0.022, "744332")


def music_link(m):
    # The connecting walls are plan segments 63777 and 63788.
    bridge = P([points(63777)[0], points(63777)[-1], points(63788)[0], points(63788)[-1]])
    m.skin(bridge.buffer(0.48), 12.65, "8e8a83", 0.31, "304957")
    for j in range(3):
        m.skin(bridge.buffer(0.71), 0.66 + 4.13 * j, pale, 0.29 + 4.13 * j)
    m.skin(bridge.buffer(0.81), 13.09, pale, 12.62)
    for i in (63777, 63788):
        a, b = points(i)
        for t in np.arange(0.05, 1, 0.125):
            x, y = mix(a, b, t)
            m.cuboid(x, y, 0.33, 1.12, 1.12, 12.41, steel)
    # The broad stair rises west from a landing by the hall entrance.
    # Outside edges 36770 / 36773 and short returns 36765 / 36766.
    a, b = points(36773)
    direction = atan2(a[1] - b[1], a[0] - b[0])
    u, v = xy(0, -2.29, direction)
    x, y = b[0] + u, b[1] + v
    stairs = Mesh("relief/音乐厅南阶")
    B = stairs.frame(x, y, direction)
    F = m.frame(x, y, direction)
    for j in range(17):
        B(j * 0.395 + 0.197, 0, 0.09, 0.398, 4.55, 0.21 + 0.161 * (j + 1), "bbb8ad")
        F(j * 0.395 + 0.036, 0, 0.301 + 0.161 * (j + 1), 0.076, 4.55, 0.013, "e5e0d6")
    B(8.03, 0, 0.17, 2.65, 4.55, 2.867, "b2ada2")
    F(8.04, -2.31, 3.04, 2.52, 0.44, 3.34, "602f27")
    for d in (-0.72, 0.72):
        F(8.04 + d, -2, 3.04, 1.33, 0.23, 3.09, "88503a")
    for sign in [-1, 1]:

        def pin(t, z):
            return (x + xy(t, sign * 2.21, direction)[0], y + xy(t, sign * 2.21, direction)[1], z)

        for t in np.linspace(0.24, 6.71, 7):
            h = 0.36 + 0.4 * t
            m.beam(pin(t, h), pin(t, h + 1.04), 0.044, 0.044, steel)
        for h in (0.57, 0.86, 1.08, 1.38):
            m.pipe([pin(0.07, h), pin(6.71, h + 2.686), pin(9.24, h + 2.686)], 0.044, steel)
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
