"""Faculty photographs registered against the existing campus survey, in metres."""

from terrain import *

brick = "b66e4c"
light = "e6e3d9"
frame = "455b60"
glass = "326472"
paving = "afa899"


def theatre():
    # Common centre of the three outer arcs 39839..39841 and their inner
    # edges 39842..39844. Retain the opening towards the round hall.
    x, y = 153.44, 401.26
    tags["B11 露天剧场"] = [x, y, 1.8]
    walk = Mesh("relief/B11露天剧场")
    m = Mesh("site/B11露天剧场饰面")
    foot = disk(x, y, 15.12, 32)
    ground_keep.append(foot.buffer(1.2))
    walk.skin(foot, 0.24, "ac9c89", 0.04)
    # The turf has a squared-off northwest corner. The two runs of
    # paving on either side of the diagonal are not continuous stripes.
    outline = []
    for i in (39906, 39913, 39914, 39915, 39912):
        outline.extend(points(i))
    outline += [
        (153.6, 411.9),
        (148.2, 411.9),
        (148.2, 408.9),
        (144.7, 408.9),
        (144.7, 409.9),
        (140.9, 409.9),
        (140.9, 401.8),
    ]
    stage = P(outline)
    walk.skin(stage, 0.29, "81983e", 0.23)
    pairs = [(i, i + 1) for i in range(39874, 39886, 2)] + [(39886, 39903)]
    pairs += [(i, i + 1) for i in range(39887, 39903, 2)]
    for i, j in pairs:
        band = join([L(points(i)), L(points(j))]).convex_hull
        m.skin(band.intersection(stage), 0.311, "d4bea0")
    path = line(L([(149.65, 392.23), (155.96, 411.5)]), 1.92)
    m.skin(path.intersection(stage), 0.314, "956c58")

    # Match the aisles by joining the ends of corresponding inner and outer arcs.
    def ring(indices, r, R):
        def ends(idx):
            return [atan2(b - y, a - x) % tau for a, b in (points(idx)[0], points(idx)[-1])]

        a, b = ends(indices[0])
        c, d = ends(indices[1])
        if b < a:
            b += tau
        if d < c:
            d += tau

        # The west endpoint can fall either side of the horizontal.
        def curve(radius):
            t = (radius - 10.03) / 4.48
            return [
                (x + radius * cos(q), y + radius * sin(q))
                for q in np.linspace(a + (c - a) * t, b + (d - b) * t, 32)
            ]

        return P(curve(R) + curve(r)[::-1])

    for pair in [(39842, 39841), (39843, 39840), (39844, 39839)]:
        for j in range(6):
            r = 10.03 + j * 4.48 / 6
            h = 0.56 + j * 0.27
            seat = ring(pair, r, r + 4.48 / 6)
            walk.skin(seat, h, "c4bfb3", 0.24, "897e74")
            m.skin(ring(pair, r, r + 0.115), h + 0.017, "ded8c7")
    for deg in (251, 341):
        for j in range(11):
            r = 9.95 + 0.42 * j
            h = 0.29 + 0.147 * (j + 1)
            walk.skin(arc(x, y, r, r + 0.425, radians(deg - 4.9), radians(deg + 4.9), 7), h, "ada69a", 0.23)
    theatre_approach(walk, m)
    # Paved connection to the B11 wing behind the seating.
    strip = box(131, 382.7, 181, 425).difference(join([foot, *blocks, water]))
    m.skin(strip, 0.186, "ae9e8f", 0.03)
    ground_keep.append(strip)
    for i in [39921, 39923, 39924, 39926, 39929, 39931, 39932, 39935, 39936, 39939, 39940, 39943]:
        pad = shape(i)
        m.skin(pad, 0.224, "b8b2a6", 0.18)
        m.skin(pad.buffer(-0.17), 0.24, "71884b")


def theatre_approach(walk, m):
    """B11 round hall approach. Treads follow sheet edges, risers are estimates."""
    tread, cheek, tile = "c8c1b6", "a8a19b", "896f63"

    def flight(left, right, edges, base, rise):
        for j, (y0, y1) in enumerate(zip(edges, edges[1:])):
            top = base + (j + 1) * rise
            walk.skin(box(left, y0, right, y1), top, tread, 0.21, "908984")
            m.skin(box(left, y0, right, y0 + 0.056), top + 0.009, "f1ebdc")
        return top

    # Two runs on the surveyed paving edges, with a broad intermediate landing.
    lower = [points(i)[0][1] for i in (39837, 39821, 39820)] + [411.72, 412.2]
    upper = [420] + [points(i)[0][1] for i in (39819, 39818, 39817, 39803, 39802, 39801)]
    mid = flight(140.42, 145.24, lower, 0.29, 0.155)
    high = flight(130.56, 145.36, upper, mid, 0.165)
    walk.skin(box(139.4, 412.2, 146.7, 420), mid, tile, 0.18)
    walk.skin(box(130.56, upper[-1], 145.36, 433.4), high, tile, 0.18)
    for y0, y1, h in [(412.2, 420, mid), (upper[-1], 432.9, high)]:
        x0 = 139.4 if h == mid else 130.56
        for y in np.arange(y0 + 0.4, y1, 0.47):
            m.skin(box(x0, y, 145.36, y + 0.021), h + 0.015, "bca99a")

    # Continuous sloping side walls with a lighter coping.
    def wall(x, y, X, Y, w, z, Z):
        g = line(L([(x, y), (X, Y)]), w)

        def top(u, v):
            return z + (Z - z) * (v - y) / (Y - y)

        m.skin(g, top, cheek, 0.19)
        m.skin(g.buffer(0.06, join_style="mitre"), lambda u, v: top(u, v) + 0.065, light)

    wall(139.92, 401.2, 139.92, 412.2, 0.99, 0.47, 1.49)
    wall(145.96, 409.5, 145.96, 420, 1.32, 0.67, 1.7)
    wall(145.96, 420, 145.96, 430.1, 1.32, 1.7, 2.84)
    wall(130, 419, 130, 433.7, 0.99, 1.27, 2.68)

    # The diagonal walk is bounded by 39723 and 39770. The two segments
    # meet at a landing. A separate wide stair returns to the paving on the east.
    a, b = sorted(points(39770), key=lambda q: q[1])
    slope = (b[0] - a[0]) / (b[1] - a[1])

    def edge(y):
        return a[0] + slope * (y - a[1])

    def ramp(y, Y, z, Z):
        g = P([(edge(y), y), (edge(Y), Y), (edge(Y) - 1.33, Y), (edge(y) - 1.33, y)])
        walk.skin(g, lambda u, v: z + (Z - z) * (v - y) / (Y - y), tread, 0.19)
        for offset in (0.15, -1.47):
            wall(edge(y) + offset, y, edge(Y) + offset, Y, 0.24, z + 0.68, Z + 0.68)

    ramp(a[1], 415.35, 0.32, 1.35)
    ramp(415.35, 417.75, 1.35, 1.35)
    ramp(417.75, 423, 1.35, high)
    walk.skin(
        P([(146.7, 423), (159, 423), (162.2, 433.4), (145.36, 433.4), (145.36, 430.1), (146.7, 430.1)]),
        high,
        tile,
        0.19,
    )
    for i in range(10):
        y = 418.8 + i * 0.42
        g = P(
            [
                (edge(y) + 0.31, y),
                (edge(y) + 3.22, y),
                (edge(y + 0.42) + 3.22, y + 0.42),
                (edge(y + 0.42) + 0.31, y + 0.42),
            ]
        )
        walk.skin(g, 0.25 + (i + 1) * (high - 0.25) / 10, tread, 0.19, "908984")
    wall(edge(418.8) + 3.36, 418.8, edge(433.4) + 3.36, 433.4, 0.34, 0.74, 2.75)


def planter(m, plant, x, y, w, d, r, kind):
    pad = rect(x, y, w, d)
    m.skin(pad, 0.83, "bdb7a8", 0.25, "a9a395")
    m.skin(pad.buffer(-0.21), 0.87, "73624b")
    if r:
        plant(x, y, 0.87, r, kind)
    if w > 3:
        m.skin(pad.buffer(-0.28), 1.33, "789339", 0.86, "607d32")


def court_gardens(plant):
    # Insets in the enclosed rear yards. Only B3 has a photographed
    # raised deck, garden furniture, and square tree surrounds.
    m = Mesh("site/学院内庭")
    for i, idx in [(3, 22443), (5, 22444), (7, 22445)]:
        g = shape(idx)
        x, y = g.centroid.coords[0]
        ground_keep.append(g.buffer(1.4))
        tags[f"B{i} 内庭"] = [x, y, 1]
        if i != 3:
            m.skin(g, 0.27, "7e9b51", 0.04)
            m.skin(g.difference(g.buffer(-1.65)), 0.29, "bbb3a5")
            for u, v in [(-5, 4), (5, 4), (-4, -4), (4, -4)]:
                plant(x + u, y + v, 0.27, 3.8, 3)
            continue
        B = m.frame(x, y, 0)
        m.skin(g, 0.258, "88705d", 0.02)
        for j in range(-44, 45):
            B(j * 0.225, 0, 0.258, 0.018, 18.15, 0.012, "b09a84")
        walk = Mesh("relief/B3内庭平台")
        for j in range(2):
            walk.skin(rect(x, y, 14.4 - j * 0.66, 13.2 - j * 0.66), 0.392 + 0.135 * j, "bdb6a7", 0.249)
        for s in (-1, 1):
            planter(m, plant, x + s * 5.9, y, 2.01, 2.23, 2.15, 3)
            planter(m, plant, x + s * 4.86, y + 4.63, 2.62, 2.68, 2.46, 1)
            planter(m, plant, x + s * 4.78, y - 4.5, 2.67, 2.76, 2.55, 2)
            planter(m, plant, x + s * 4.66, y - 6.65, 4.86, 1.82, 0, 2)
        for u, v in [(-1.6, 3.06), (1.65, -1.65)]:
            m.beam((x + u, y + v, 0.53), (x + u, y + v, 1.27), 0.065, 0.055, frame)
            m.beam((x + u, y + v, 1.27), (x + u, y + v, 1.33), 0.53, 0.53, "67564a", 16)
            for t in [0, 2.1, 4.2]:
                a, b = xy(0.94, 0, t)
                B(u + a, v + b, 0.94, 0.43, 0.44, 0.07, "725642", t)
                B(u + 1.2 * a, v + 1.2 * b, 0.96, 0.064, 0.44, 0.49, "705647", t)
                for s in (-1, 1):
                    du, dv = xy(0, 0.165 * s, t)
                    B(u + a + du, v + b + dv, 0.52, 0.07, 0.07, 0.44, frame)
        # White open galleries on the two sides, orange piers around the atrium.
        for s in [-1, 1]:
            for j in range(5):
                z = 0.17 + j * 4.224
                B(10.29 * s, 0, z, 0.47, 21.34, 0.49, light)
                for dz in (0.63, 0.87, 1.11, 1.35):
                    B(10.02 * s, 0, z + dz, 0.054, 21.29, 0.056, frame)
                for v in np.linspace(-10.41, 10.41, 13):
                    B(10.03 * s, v, z + 0.43, 0.076, 0.076, 0.98, light)
                B(0, 9.19 * s, z, 20.29, 0.46, 0.44, brick)
                for u in np.arange(-9.9, 10, 1.41):
                    B(u, 9.16 * s, z + 0.36, 0.19, 0.54, 3.89 if j > 1 else 1.06, brick)
            for v in [-10, -3.33, 3.33, 10]:
                B(10.21 * s, v, 0.17, 0.62, 0.53, 21.31, light)


def b3_wings():
    # Projecting east-facing return glazing, narrow end-wall openings and
    # vertical fins seen in the faculty's exterior series.
    for i, s in [(3, 1), (4, -1)]:
        m = layers3[f"block/B{i}"]
        B = m.frame(0, 0, A)
        v = 47.14 if s > 0 else 48
        B(309.02, s * (v - 4.9), 5.95, 0.4, 6.48, 8.86, "397582")
        for h in (5.94, 6.95, 10.23, 11.22, 14.76):
            B(309.27, s * (v - 4.9), h, 0.21, 6.6, 0.123, frame)
        for d in np.linspace(-8.1, -1.7, 8):
            B(309.3, s * (v + d), 6, 0.18, 0.084, 8.8, frame)
        for h in (5.76, 10.11, 14.87):
            B(306.09, s * (v - 4.9), h, 6.87, 6.76, 0.16, "d4d4ca")
        for z in (5.72, 10, 14.66, 18.94):
            B(309.04, s * v, z, 0.13, 15.81, 0.092, "a56347")
        B(309.05, s * (v - 6.16), 18.29, 0.17, 2.18, 2.49, "3a3933")
        B(309.19, s * (v - 6.15), 18.25, 0.45, 2.35, 0.11, "d39f7c")
        for u in (262, 268, 274, 280, 286, 292):
            B(u, s * (v - 8.32), 0.2, 0.41, 0.87, 21.2, brick)
        for j in range(19):
            B(260.4 + j * 1.72, s * (v - 8.39), 9.1, 0.185, 0.71, 11.88, "b97955")
        for j in range(3):
            B(276, s * (v - 8.38), 8.68 + j * 4.23, 33.51, 0.68, 0.46, "bd815f")
    m = layers3["block/B3"]
    for x0, x1, y in [(268.5, 292.5, -0.5), (292.5, 323.1, 0.2)]:
        B = m.frame((x0 + x1) / 2, y, 0)
        w = x1 - x0
        for j in range(4):
            z = 4.53 + j * 4.19
            B(0, 0.6, z, w, 0.27, 3.77, "395560")
            B(0, 0.88, z, w, 0.89, 0.43, "bf815a")
        for u in np.linspace(0.25 - w / 2, w / 2 - 0.25, round(w / 1.63) + 1):
            B(u, 0.93, 4.68, 0.21, 1.14, 16.64, "ba724e")
        B(0, 0.84, 21.18, w, 1.06, 0.46, "b87a53")


def b1_front():
    # The facade towards the teaching loop, seen behind the runners on
    # WenYong Road. The upper windows continue over the spandrel panels.
    m = layers3["block/B1"]
    B = m.frame(0, 0, A)
    for start, end, u in [(74, 97, 349.25), (109, 122, 346.63), (132, 157.7, 346.62)]:
        v = (start + end) / 2
        w = end - start
        B(u, v, 6.83, 1.12, w, 13.94, "304655")
        n = round(w / 3.38)
        for k in range(n + 1):
            t = start + k * w / n
            B(u - 0.65, t, 6.56, 1.36, 0.84, 14.52, "ac644a")
            if k < n:
                B(u - 0.65, t + w / n * 0.5, 6.85, 0.17, 0.087, 13.76, frame)
                for j in range(4):
                    z = 6.89 + 3.47 * j
                    B(u - 0.64, t + w / n * 0.5, z, 0.114, w / n - 0.72, 2.71, "426775")
                    for dz in (0.04, 2.02, 2.76):
                        B(u - 0.735, t + w / n * 0.5, z + dz, 0.12, w / n - 0.68, 0.098, "283e4a")
        B(u - 0.29, v, 6.21, 2.08, w + 0.7, 0.58, brick)
        B(u - 0.18, v, 20.68, 1.83, w + 0.6, 0.49, brick)
        B(u + 0.27, v, 0.12, 1.23, w, 6.1, glass)
        for k in range(0, n + 1, 2):
            B(u - 0.52, start + k * w / n, 0.18, 1.32, 0.79, 6.21, "b87454")
    B(345.15, 126.96, 6.61, 3.21, 9.23, 14.65, "ae654a")
    for j in range(4):
        B(343.46, 125.91, 7.34 + j * 3.48, 0.21, 4.19, 1.78, "325865")
        for v in (124, 125.26, 126.56, 127.84):
            B(343.33, v, 7.34 + j * 3.48, 0.11, 0.066, 1.78, frame)
    B(343.33, 130.16, 6.33, 0.52, 2.56, 14.88, "ca8769")
    B(346.16, 126.86, 0.19, 1.21, 10.23, 6.43, "273f48")
    B(344.21, 126.86, 5.93, 4.18, 10.47, 0.37, "999d98")
    for v in np.arange(122.2, 132, 1.24):
        B(345.43, v, 0.16, 0.15, 0.088, 5.93, "77868a")
    for h in (1.72, 3.38, 4.55):
        B(345.41, 126.86, h, 0.14, 9.75, 0.086, "89938d")
    g = axial(box(331, 120.5, 348, 133.4)).difference(drive)
    m.skin(g, 0.187, "b7b3a8", 0.03)
    ground_keep.append(g)
    tags["国际教育学院门厅"] = [*xy(344, 127, A), 6]


def b9_front(plant):
    # Looking east from the waterfront, past the inscription toward the
    # recessed corridor between the white teaching wing and the brick core.
    m = layers3["block/B9"]
    B = m.frame(112.44, 177, -pi / 2)
    B(0, 1.12, 0.18, 7.4, 3.04, 24.91, "bd7853")
    B(-1.03, -0.44, 0.6, 0.43, 0.08, 3.38, "e3caa4")
    for j in range(6):
        z = 0.22 + 4.11 * j
        B(6.16, 0.58, z, 5.42, 2.28, 3.93, "396477")
        B(6.16, -0.72, z, 5.81, 1.18, 0.38, light)
        for t in (3.61, 4.94, 6.27, 7.6, 8.7):
            B(t, -0.65, z + 0.24, 0.076, 0.11, 3.74, frame)
        for h in (1.58, 3.36):
            B(6.13, -0.74, z + h, 5.43, 0.1, 0.103, frame)
    # Recessed white gallery facing the courtyard.
    F = m.frame(123.52, 194, -pi / 2)
    for i in range(6):
        z = 0.21 + i * 4.12
        F(0, 0.37, z, 17.3, 1.38, 0.54, light)
        for h in (0.79, 1.07, 1.4):
            F(0, -0.39, z + h, 17.2, 0.085, 0.065, "959c99")
        for t in range(-8, 9):
            F(t, -0.39, z + 0.45, 0.046, 0.065, 0.96, "777f80")
    for t in (-8.6, -2.88, 2.88, 8.6):
        F(t, -0.17, 0.19, 0.53, 0.78, 24.87, light)
    # Keep the tree-lined approach and a gap to the inscription.
    g = box(75, 166, 111, 198)
    ground_keep.append(g)
    court = Mesh("site/法学院前庭")
    court.skin(g, 0.199, "719352", 0.04)
    court.skin(box(79, 184, 111, 191), 0.246, "bcb7ae", 0.18)
    for x, y, r in [
        (78, 171, 4.1),
        (81, 194, 4.1),
        (89, 195, 3.34),
        (102, 195, 3.78),
        (107, 170, 3.4),
        (79, 177, 3),
    ]:
        plant(x, y, 0.21, r, 2)
    # Irregular granite face. The inscription is rendered with other signs.
    stone(court, 88, 182, 3.38, 2.16, pi, "c4a885")
    tags["法学院题字石"] = [88, 182, 2.17]
    for y in (175.5, 193.5):
        court.cuboid(91, y, 0.23, 0.63, 12, 0.8, "999689")
        court.cuboid(91, y, 1.03, 0.75, 12, 0.121, "d3cdc0")
        court.cuboid(89.94, y, 0.22, 1.36, 11.9, 0.66, "64803f")


def stone(m, x, y, w, h, a, c):
    # Front is planar for the painted characters, sides have broken facets.
    prev = None
    for depth, scale in [(-0.44, 0.73), (-0.31, 1), (0.27, 0.94), (0.49, 0.78)]:
        band = []
        for u, v in [
            (-0.53, 0.38),
            (-0.42, 0.74),
            (-0.27, 0.97),
            (0.05, 1),
            (0.39, 0.84),
            (0.51, 0.51),
            (0.47, 0.06),
            (0.3, -0.09),
            (-0.38, -0.06),
        ]:
            dx, dy = xy(w * u * scale, w * 0.39 * depth, a + pi / 2)
            band.append((x + dx, y + dy, 0.23 + h * (0.4 + (v - 0.4) * scale)))
        if prev:
            for i in range(len(band)):
                m.quad(prev[i - 1], prev[i], band[i], band[i - 1], c)
        if abs(depth) > 0.4:
            m.add(band, [tuple(range(len(band)))], c)
        prev = band


def campus_views(plant):
    b1_front()
    b3_wings()
    b9_front(plant)
    court_gardens(plant)
    theatre()
    m = Mesh("site/计算机学院树丛")
    lawn = box(277, -87, 309, -54).intersection(landscape)
    m.skin(lawn, 0.083, "799646", 0.01)
    stone(m, 296, -73, 4.06, 1.84, 0, "ac8e69")
    tags["启悟未来石"] = [296, -73, 2]
    ground_keep.append(box(292, -78, 309, -68))
    for x, y in [(284, -64), (290, -83), (293, -61), (288, -72), (295, -80), (302, -65), (302, -60)]:
        if lawn.contains(Point(x, y)):
            plant(x, y, 0.1, 4.77, 2)
