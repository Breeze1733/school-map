"""Entrance, transit and residential details. See README.md for sources and limitations."""

from terrain import *

stone = "c3c2bc"
metal = "929a9a"
glass = "365461"
tile = "b76b4e"
white = "e0e2df"
steel = "344043"


def b2():
    # Historic entrance facing the entrance square. Only the close-up is documented.
    m = layers3["block/B2"]
    f = Mesh("fine/B2门厅")
    walk = Mesh("deck/B2台阶")
    x, y = xy(372, -62.41, A)
    angle = A + pi
    B = m.frame(x, y, angle)
    F = f.frame(x, y, angle)
    W = walk.frame(x, y, angle)

    def pt(u, v, z):
        a, b = xy(u, v, angle)
        return (x + a, y + b, z)

    W(0, -3.65, 0.17, 16.2, 2.88, 0.77, "b4b3ae")
    for i in range(6):
        d = -7.18 + i * 0.38
        z = 0.296 + i * 0.128
        W(0, d, 0.14, 16.26, 0.39, z - 0.14, "a09e99")
        F(0, d - 0.154, z, 16.28, 0.064, 0.015, "d6d4ce")
        for k in range(-5, 6):
            F(1.48 * k, d, z, 0.013, 0.36, 0.01, "818580")
    for s in (-1, 1):
        for u in (7.89, 6.38):
            for v, h in [(-7.14, 0.32), (-6.02, 0.72), (-4.96, 0.95), (-3.46, 0.95)]:
                F(s * u, v, h, 0.062, 0.064, 1.012, metal)
            for z in (0.21, 0.47, 0.74, 1.02):
                m.pipe(
                    [pt(s * u, -7.29, z + 0.29), pt(s * u, -5.01, z + 0.95), pt(s * u, -3.47, z + 0.95)],
                    0.04 if z > 1 else 0.022,
                    metal,
                    7,
                )
    # Two white pier casings with narrow horizontal joints and stainless bases.
    B(0, -1.83, 0.29, 16.42, 1.64, 9.58, "203339")
    B(0, -3.18, 9.69, 16.58, 4.23, 0.57, "898d8d")
    for s in (-1, 1):
        u = s * 4.49
        B(u, -4.69, 0.94, 0.96, 0.97, 8.98, white)
        B(u, -4.69, 0.91, 1.03, 1.02, 0.31, metal)
        for j in range(1, 6):
            F(u, -4.69, 0.95 + j * 1.46, 0.98, 0.99, 0.031, "90928f")
        B(u, -5.211, 4.39, 0.604, 0.093, 3.53 if s > 0 else 0.54, "bec6c4")
        for k in range(2):
            F(s * (7.14 + 0.51 * k), -3.97, 9.648, 0.22, 0.24, 0.06, "fff1ce")
        B(5.91 * s, -2.7, 0.96, 2.49, 0.26, 8.56, glass)
        for dz in (1.1, 2.89, 4.35, 6.04, 7.91):
            F(5.91 * s, -2.879, dz, 2.52, 0.08, 0.053, steel)
        B(s * 3.88, -2.82, 0.93, 0.61, 0.47, 3.27, "93afab")
    B(0, -2.713, 4.27, 8.44, 0.23, 5.42, "345969")
    B(0, -2.942, 4.42, 8.38, 0.18, 0.91, "487780")
    B(0, -2.74, 0.957, 6.31, 0.15, 3.41, "293e45")
    for t in range(-5, 6):
        F(1.38 * t, -3.061, 4.31, 0.069, 0.078, 5.37, steel)
    for z in (4.31, 5.32, 6.27, 7.79, 9.18):
        B(0, -3.008, z, 15.25, 0.13, 0.076, steel)
    for t in [-3.18, -2.28, -1.54, -0.78, 0, 0.78, 1.54, 2.28, 3.18]:
        B(t, -2.887, 0.94, 0.077, 0.12, 3.39, metal)
    for z in (0.99, 1.21, 3.52, 4.18):
        B(0, -2.89, z, 6.31, 0.121, 0.083, metal)
    for t in (-1.54, 0, 1.54):
        for s in (-1, 1):
            F(t + s * 0.109, -3.04, 1.83, 0.033, 0.043, 0.87, "c3c7c7")
            for z in (1.89, 2.66):
                F(t + s * 0.109, -2.99, z, 0.045, 0.14, 0.048, metal)
    B(0, -3.28, 0.948, 4.43, 0.81, 0.024, "7a3330")
    for j in range(3):
        z = 10.15 + j * 3.62
        B(0, -3.46, z, 16.52, 3.6, 3.66, glass)
        B(0, -5.29, z, 16.46, 0.19, 1.04, "487780")
        for k in range(-5, 6):
            F(k * 1.38, -5.413, z + 0.09, 0.064, 0.081, 3.58, steel)
        for dz in (0.03, 1.06, 2.11, 3.31):
            B(0, -5.412, z + dz, 16.5, 0.11, 0.083, steel)
        for dz in np.arange(1.17, 3.34, 0.159):
            for t in (-4.46, 0, 4.46):
                F(t, -5.32, z + dz, 3.09, 0.061, 0.031, "9bafac")
    for i in range(-6, 7):
        B(1.37 * i, -5.44, 10.07, 0.09, 0.137, 10.92, steel)
    B(0, -3.58, 21.023, 16.98, 3.95, 0.31, "ddd8ca")
    ground_keep.append(rect(*pt(0, -5.51, 0)[:2], 18.8, 9.14, angle))


def transit():
    # Pull each platform back from the curb even if the POI falls in a traffic lane.
    groups = [
        (5, -302.9, 61.3),
        (5, -358.4, 37.8),
        (5, -192.4, 573),
        (5, -229.8, 587.2),
        (0, 303.5, 902.6),
        (0, 288.1, 876.4),
    ]
    m = Mesh("street/中环与北路站台")
    f = Mesh("fine/候车亭")
    for k, (i, x, y) in enumerate(groups):
        g, w = roads[i]
        t = g.project(Point(x, y))
        X, Y = g.interpolate(t).coords[0]
        u, v = g.interpolate(t + 0.5).coords[0]
        a = atan2(v - Y, u - X)
        if (y - Y) * cos(a) - (x - X) * sin(a) < 0:
            a += pi
        X -= sin(a) * (w * 0.5 + 2.18)
        Y += cos(a) * (w * 0.5 + 2.18)
        B = m.frame(X, Y, a)
        F = f.frame(X, Y, a)
        p = rect(X, Y, 16.41, 3.66, a).difference(drive.buffer(0.12))
        ground_keep.append(p.buffer(0.35))
        m.skin(p, 0.24, "bdbcb7", 0.081)
        for j in range(-6, 7):
            F(j * 1.24, -1.56, 0.245, 1.18, 0.31, 0.029, "d0b779")
        for j in range(2):
            x0 = -3.54 + 7.08 * j
            B(x0, 0.9, 0.62, 6.51, 0.14, 1.78, "688d82")
            B(x0, 0.788, 0.74, 6.15, 0.09, 1.53, "c3d3ca")
            B(x0, 0.721, 1.96, 6.16, 0.05, 0.245, "336554")
            for h in range(5):
                if k == 0:
                    for sign in (-1, 1):
                        F(x0 + sign * 2.117, 0.72, 1.04 + h * 0.157, 1.72, 0.048, 0.036, "93a89d")
                else:
                    F(x0, 0.72, 1.04 + h * 0.157, 5.97, 0.048, 0.036, "93a89d")
            if k == 0:
                B(x0, 0.694, 1.059, 2.39, 0.05, 0.894, "c1ded4")
            for t0 in (-3.26, 3.26) if k == 0 else (-3.26, 0, 3.26):
                B(x0 + t0, 0.91, 0.23, 0.139, 0.22, 2.93, "245746")
                B(x0 + t0, 0.913, 0.237, 0.32, 0.41, 0.21, "7c8581")
                B(x0 + t0, -0.04, 3.05, 0.094, 2.62, 0.10, "224f41")
                F(x0 + t0, 0.86, 0.47, 0.063, 0.266, 2.46, "468673")
            for t0 in (-2.5, 2.5):
                B(x0 + t0, 0.383, 0.234, 0.114, 0.41, 0.427, steel)
            for t0 in range(4):
                B(x0, 0.21 + t0 * 0.125, 0.664, 5.53, 0.106, 0.069, metal)
            for t0 in range(5):
                h = 0.13 * cos((t0 - 2) * 0.623)
                B(x0, -1.17 + t0 * 0.561, 3.104 + h, 6.83, 0.579, 0.057, "86b9ad")
                for u0 in (-3.31, 0, 3.31):
                    F(x0 + u0, -1.17 + t0 * 0.561, 3.056 + h, 0.087, 0.586, 0.059, "256455")
        # The stop name is legible in the Huagong photo. Other platform names are from the map.
        B(-7.67, 0.19, 0.23, 0.102, 0.11, 2.81, "255f53")
        B(-7.67, 0.18, 1.38, 0.131, 1.21, 1.55, "c8d8ce")
        B(-7.67, 0.18, 2.65, 0.155, 1.25, 0.34, "486b57")
        if k == 0:
            print("华工站", round(X, 3), round(Y, 3), round(a, 5))


def bicycle(m, centre, a, c):
    # Spoked wheels with two triangles of tubing, crank, curved bars and a rear rack.
    def pt(x, y, z):
        dx, dy = xy(x, y, a)
        return centre[0] + dx, centre[1] + dy, z + 0.233

    for s in (-1, 1):
        X = s * 0.504
        rim = [pt(X + 0.324 * cos(t), 0, 0.347 + 0.324 * sin(t)) for t in np.linspace(0, tau, 21)]
        hub = pt(X, 0, 0.347)
        m.pipe(rim, 0.026, "2c2e30", 5)
        for r in rim[::2]:
            m.beam(hub, r, 0.004, 0.003, metal, 3)
        m.beam(pt(X, -0.073, 0.347), pt(X, 0.073, 0.347), 0.037, 0.037, metal, 6)
    q = pt(-0.17, 0, 0.837)
    base = pt(-0.038, 0, 0.313)
    head = pt(0.37, 0, 0.809)
    m.pipe([pt(-0.504, 0, 0.347), q, head, base, pt(-0.504, 0, 0.347)], 0.024, c, 6)
    m.pipe([base, q, pt(-0.192, 0, 0.947)], 0.021, steel, 6)
    m.pipe([pt(0.504, 0, 0.347), head, pt(0.343, 0, 1.061)], 0.022, c, 6)
    m.pipe(
        [
            pt(0.266, -0.237, 1.075),
            pt(0.343, -0.125, 1.036),
            pt(0.343, 0.125, 1.036),
            pt(0.266, 0.237, 1.075),
        ],
        0.019,
        steel,
        6,
    )
    m.cuboid(*pt(-0.181, 0, 0.928), 0.247, 0.162, 0.052, "353535", a)
    m.cuboid(*pt(-0.537, 0, 0.72), 0.383, 0.163, 0.031, metal, a)
    m.beam(pt(-0.504, 0, 0.347), pt(-0.63, 0, 0.72), 0.012, 0.012, metal, 5)
    m.beam(pt(-0.018, -0.09, 0.31), pt(-0.018, -0.128, 0.31), 0.104, 0.104, steel, 9)
    m.beam(base, pt(0.05, 0.16, 0.02), 0.011, 0.011, steel, 4)
    for s in (-1, 1):
        pedal = pt(0.108 * s - 0.02, s * 0.133, 0.312 + 0.115 * s)
        m.beam(pt(-0.02, 0.119 * s, 0.312), pedal, 0.014, 0.013, metal, 5)
        m.cuboid(*pedal, 0.083, 0.13, 0.022, steel, a)
    if c in ("99443b", "bb8140", "c5cbcb"):
        m.cuboid(*pt(0.583, 0, 0.756), 0.269, 0.326, 0.024, steel, a)
        for z in (0.824, 0.947):
            m.pipe(
                [
                    pt(0.583 + j * 0.148, k * 0.186, z)
                    for j, k in [(1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1)]
                ],
                0.009,
                steel,
                4,
            )
        for j in (-1, 1):
            for k in (-1, 0, 1):
                m.beam(
                    pt(0.583 + j * 0.133, k * 0.161, 0.76),
                    pt(0.583 + j * 0.148, k * 0.186, 0.95),
                    0.008,
                    0.008,
                    steel,
                    4,
                )


def storage(number, m, cx, cy, a, w, d):
    # Only some single-storey links have a broad enough end bay.
    if number not in (1, 3, 4, 5, 6, 7, 10, 11, 16) or d < 4.35:
        return
    fine = Mesh("fine/C%d自行车棚" % number)
    F = fine.frame(cx, cy, a)
    B = m.frame(cx, cy, a)
    B(0, 0, 0.112, w, d, 0.119, "d8d3c5")
    for v in (-d * 0.29, 0, d * 0.29):
        for z in (2.95, 3.16):
            B(0, v, z, w, 0.082, 0.083, "804033" if not v else "8c938f")
        for u in np.arange(-w * 0.48, w * 0.47, 2.36):
            F(u, v, 2.912, 0.065, 0.185, 0.42, steel)
    for side in (-1, 1):
        v = side * (d * 0.5 - 0.43)
        for j in range(2):
            B(0, v - side * j * 0.16, 3.031, w, 0.1, 0.104, "686964")
        for u in (-0.34 * w, 0.34 * w):
            F(u, v, 2.846, 1.14, 0.147, 0.051, "fff1ce")
            for j in (-0.34, 0.34):
                F(u + j, v, 2.895, 0.022, 0.026, 0.43, metal)
        for u in (-0.265 * w, 0.265 * w):
            F(u, v, 0.239, 0.095, 0.112, 2.85, "a5aaa6")
            F(u, v, 1.45, 0.33, 0.207, 0.28, "c5c3bd")
        for u in np.arange(-w * 0.45, w * 0.45, 0.316):
            F(u, v + side * 0.27, 0.232, 0.012, 0.548, 0.009, "9a9b95")
    for s in (-1, 1):
        for j in range(4 if w > 21 else 3):
            u = s * (0.314 * w + 0.706 * j)
            v = -d * 0.5 + 1.57 + 0.144 * sin(17 * j + number)
            dx, dy = xy(u, v, a)
            if drive.distance(Point(cx + dx, cy + dy)) < 1.12:
                continue
            bicycle(
                fine,
                (cx + dx, cy + dy),
                a + pi * 0.5 + 0.24 * sin(number * 3 + j * 2 + s),
                ["99443b", "33566c", "bb8140", "636e66", "c5cbcb", "485366"][(number * 2 + 2 * s + j) % 6],
            )
            if j and j < 4:
                dx, dy = xy(u + 0.106 * s, d * 0.5 - 1.75 + 0.21 * sin(15 * j + number), a)
                if drive.distance(Point(cx + dx, cy + dy)) > 1.12:
                    bicycle(
                        fine,
                        (cx + dx, cy + dy),
                        a - pi * 0.5 + 0.18 * cos(7 * j + s + number),
                        ["63564b", "64757a", "bb8140", "a5452c"][(j + number) % 4],
                    )
    # Full-height doors behind the gates with transoms, closers and pull bars.
    v = -d * 0.5 + 0.137
    for s in (-1, 1):
        t = s * 2.09
        B(t, v, 0.211, 1.99, 0.254, 2.93, "253f43")
        for dz in (0.24, 0.443, 2.53, 3.07):
            B(t, v - 0.151, dz, 1.98, 0.069, 0.064, metal)
        for dx in (-0.974, 0, 0.974):
            B(t + dx, v - 0.149, 0.24, 0.068, 0.093, 2.88, metal)
        for j in (-1, 1):
            F(t + j * 0.12, v - 0.257, 1.04, 0.036, 0.045, 0.72, "bec9c4")
            for z in (1.075, 1.733):
                F(t + j * 0.12, v - 0.2, z, 0.031, 0.144, 0.038, metal)
            F(t + j * 0.76, v - 0.224, 2.41, 0.29, 0.112, 0.089, metal)
    # Gate casings sit in front of the glazed porter room, not on the roadway.
    for u in (-2.58, -1.65, 1.65, 2.58):
        B(u, -d * 0.5 - 0.33, 0.219, 0.23, 1.08, 0.98, "989d9d")
        F(u, -d * 0.5 - 0.33, 1.199, 0.234, 1.1, 0.072, steel)
        F(u, -d * 0.5 - 0.58, 1.274, 0.14, 0.21, 0.024, "527564")
    for u in (-2.12, 2.12):
        B(u, -d * 0.5 - 0.29, 0.38, 0.68, 0.034, 0.61, "729391")


def approach():
    # Looking toward the hotel from the E site, with slim white one-arm streetlights.
    m = Mesh("street/甲工路西侧")
    f = Mesh("fine/甲工路")
    g, w = roads[8]
    for side, lo, hi in [(-1, 702, 746), (1, 682, 772)]:
        path = L([(105.2 + side * 6.15, lo), (105.13 + side * 6.15, hi)])
        bed = line(path, 2.23).difference(drive.buffer(0.33))
        m.skin(bed, 0.184, "7ca760", 0.106)
        ground_keep.append(bed)
        for i in range(int((hi - lo) / 9)):
            y = lo + 4.1 + i * 9.08
            x = 105.16 + side * 6.17 + 0.18 * sin(i)
            if drive.distance(Point(x, y)) < 1.7:
                continue
            from wings import court_plants

            court_plants.append((x, y, 0.18, 2.14 + 0.32 * sin(i * 3.9), [0, 2, 3][i % 3]))
            m.skin(disk(x, y, 0.58), 0.192, "79654d")
            for j in range(3):
                a = j * tau / 3 + i
                m.beam(
                    (x + 0.86 * cos(a), y + 0.86 * sin(a), 0.19),
                    (x + 0.06 * cos(a), y + 0.06 * sin(a), 1.84),
                    0.043,
                    0.031,
                    "7d6d54",
                    6,
                )
            for z in (1.62, 1.766):
                m.beam((x, y, z), (x, y, z + 0.056), 0.178, 0.177, "464e47", 9)
        for y in np.arange(lo + 0.2, hi - 0.5, 1.12):
            m.cuboid(105.12 + side * 4.754, y, 0.083, 0.23, 1.108, 0.144, "abaea7")
    for y in (696.1, 726.8, 759.8):
        x = 110.33
        m.beam((x, y, 0.13), (x, y, 8.94), 0.117, 0.066, "b6babb", 9)
        m.beam((x, y, 0.14), (x, y, 0.602), 0.19, 0.16, metal, 8)
        m.pipe([(x + 0.36, y, 8.03), (x - 2.36, y, 8.03), (x - 0.053, y, 8.824)], 0.048, "a7b3b2")
        m.cuboid(x - 2.76, y, 7.933, 1.035, 0.37, 0.146, steel)
        f.cuboid(x - 2.76, y, 7.918, 0.955, 0.302, 0.022, "fff1ce")
        for z in (7.84, 8.113, 8.8):
            m.beam((x, y, z), (x, y, z + 0.06), 0.111, 0.11, metal, 8)
    # Hotel service side facing the approach. The corner has dark mullions across two faces.
    h = layers3["block/交流中心 · 大学城中心酒店"]
    for j in range(8):
        z = 0.22 + 3.8 * j
        for x, y, a in [(79.57, 769.37, pi / 2), (75.74, 764.98, 0)]:
            B = h.frame(x, y, a)
            B(0, -0.445, z, 7.49, 0.44, 3.63, "37616a")
            B(0, -0.71, z + 0.02, 7.56, 0.267, 0.42, "a75d3e")
            for u in np.linspace(-3.66, 3.66, 7):
                B(u, -0.714, z, 0.062, 0.138, 3.73, steel)
            for dz in (0.52, 1.88, 3.36):
                B(0, -0.719, z + dz, 7.46, 0.124, 0.076, "5c7377")


def south_gardens(number, m, court, path, bed):
    # In micro-1 the paving forms a clear rectangle between two palm clusters.
    if number not in (1, 3, 4, 5, 6, 7, 11, 16, 17) or court.area < 110:
        return None
    u, v = court.representative_point().coords[0]
    r = random.Random(910 + number)
    q = None
    for dx in (0, 4, -4, 8, -8, 12, -12):
        candidate = rect(u + dx, v, 9.53, 6.12)
        if not court.buffer(0.42).contains(candidate) or (bed and candidate.distance(bed) < 2.48):
            continue
        u += dx
        q = candidate
        break
    if q is None:
        return None
    plaza = rect(u, v, 6.73, 5.98)
    m.skin(plaza, 0.179, "906b5e", 0.07)
    for j in range(15):
        m.cuboid(u - 3.19 + j * 0.45, v, 0.18, 0.016, 5.96, 0.008, "b5937e")
    for j in range(13):
        m.cuboid(u, v - 2.81 + j * 0.46, 0.181, 6.72, 0.016, 0.008, "b5937e")
    ground_keep.append(q)
    for side in (-1, 1):
        x = u + 4.13 * side
        for s in (-1, 1):
            Y = v + 1.88 * s
            p = rect(x, Y, 1.48, 1.91)
            m.skin(p, 0.297, "a89e90", 0.073)
            m.skin(p.buffer(-0.1), 0.305, "54683e")
            for i in range(2):
                X = x + side * (i - 0.5) * 0.47
                y = Y + s * (i - 0.5) * 0.91
                h = r.uniform(1.51, 2.8)
                m.beam((X, y, 0.28), (X, y, h), 0.086, 0.056, "6c5d4a", 6)
                for k in range(14):
                    a = k * 2.4
                    L = r.uniform(0.83, 1.42)

                    def at(t, b=0, z=0):
                        dx, dy = xy(L * t, b, a)
                        return X + dx, y + dy, h + L * ((0.62 + 0.043 * k) * t - 0.927 * t * t) + z

                    tone = r.choice(["38582d", "53772e", "5d7b33", "30572c"])
                    for j in range(6):
                        t = j / 6
                        m.quad(at(t, -0.023), at(t, 0.023), at(t + 0.167, 0.023), at(t + 0.167, -0.023), tone)
                        for flip in (-1, 1):
                            d = 0.237 * flip * sin((t + 0.071) * pi)
                            m.quad(
                                at(t), at(t + 0.12), at(t + 0.281, d, -0.16), at(t + 0.148, d, -0.097), tone
                            )
            from wings import court_plants

            court_plants.append((x - 0.54 * side, Y, 0.29, 1.25, 1))
    return q


def towers():
    # D group. Separated open balconies flank the orange stair shafts in the old field photo.
    for i, idx in enumerate((63745, 63748, 63747, 63746, 63749), 1):
        m = layers3["block/D%d 教师宿舍" % i]
        f = Mesh("fine/D%d阳台" % i)
        x, y, X, Y = shape(idx).bounds
        mid = (x + X) / 2
        for dx in (-6.52, 6.52):
            B = m.frame(mid + dx, y, 0)
            F = f.frame(mid + dx, y, 0)
            B(0, -0.72, 0.16, 5.84, 1.65, 34.45, "b5aea0")
            for j in range(11):
                z = 0.18 + j * 3.14
                B(0, -1.57, z + 0.52, 5.19, 0.14, 2.37, "284550")
                B(0, -1.8, z + 0.05, 5.79, 1.16, 0.36, "d5cfc3")
                for s in (-1, 1):
                    B(2.62 * s, -1.84, z, 0.3, 1.09, 3.12, white)
                    B(1.43 * s, -1.68, z + 0.62, 0.114, 0.166, 2.22, metal)
                B(0, -1.81, z + 0.31, 0.219, 0.51, 2.81, white)
                if j:
                    B(0, -2.29, z + 0.37, 5.28, 0.14, 0.396, "dddcd4")
                    for dz in (0.89, 1.14, 1.36):
                        F(0, -2.31, z + dz, 5.27, 0.049, 0.048, steel)
                    for u in np.linspace(-2.32, 2.32, 8):
                        F(u, -2.31, z + 0.71, 0.04, 0.039, 0.68, steel)
                if j and (j + i) % 3:
                    B(1.88, -1.87, z + 0.62, 0.86, 0.55, 0.64, "b8b5a7")
                    F(1.88, -2.171, z + 0.69, 0.657, 0.078, 0.489, "666864")
            B(0, -1.69, 34.78, 6.08, 1.84, 0.36, white)
        B = m.frame(mid, y, 0)
        B(0, -0.93, 0.16, 6.64, 1.95, 35.33, "b66f4c")
        for j in range(11):
            for dx in (-1.34, 1.34):
                B(dx, -1.93, 0.97 + 3.14 * j, 1.03, 0.2, 1.73, "345969")
                B(dx, -2.046, 2.21 + 3.14 * j, 1.12, 0.085, 0.089, metal)
        # Vertical return windows wrap the pale service core on the east elevation.
        B = m.frame(X + 1.9, Y - 9.24, pi / 2)
        for u in (-5.33, 5.33):
            B(u, -0.058, 0.26, 1.48, 0.13, 34.01, "304957")
            for j in range(11):
                B(u, -0.172, 0.21 + 3.14 * j, 1.56, 0.18, 0.35, "b9c0c2")
                B(u, -0.195, 2.57 + 3.14 * j, 1.55, 0.105, 0.062, metal)
            B(u, -0.188, 0.23, 0.061, 0.115, 34.08, metal)
        for u in (-6.45, -4.27, 4.27, 6.45):
            B(u, -0.066, 0.17, 0.26, 0.271, 34.71, "d0cfc4")


def public_blocks():
    # White lintels, window shading and a darker entrance under A4's outer frame.
    m = layers3["block/A4 教学主楼"]
    f = Mesh("fine/A4立面")
    for i in range(-6, 7):
        x = i * 4.68
        m.cuboid(x, 409.16, 0.18, 0.901, 1.35, 18.18, tile)
        for j in range(6):
            f.cuboid(x, 408.476, 1.44 + j * 2.86, 0.908, 0.056, 0.041, "87513c")
    for x in np.arange(-28.08, 28.08, 4.68):
        for z in (13.83, 14.4, 14.97, 15.54, 16.11, 16.68):
            f.cuboid(x + 2.34, 409.31, z, 3.86, 0.42, 0.112, "7e7970")
    for x in (-29.12, 29.12):
        m.cuboid(x, 409.24, 0.19, 1.77, 2.26, 24.74, "b76b4e")
    for z in np.arange(2.2, 24.33, 2.86):
        m.cuboid(31.06, 410.27, z, 3.57, 0.19, 0.037, "a06648")
    m.cuboid(31.06, 410.44, 0.16, 3.49, 0.61, 24.82, "b76b4e")
    m.cuboid(0, 406.67, 1.07, 13.13, 0.33, 3.12, glass)
    for k in range(-6, 7):
        f.cuboid(k * 1.07, 406.449, 1.08, 0.082, 0.105, 3.08, metal)
        if k % 2:
            f.cuboid(k * 1.07 + 0.139, 406.35, 1.69, 0.063, 0.114, 1.05, "d7d7d0")
    for x in (-7.61, 7.61):
        m.cuboid(x, 406.46, 1.07, 0.34, 0.38, 3.09, white)
    # A4 landing and lateral stair rails.
    for x in (-11.26, 11.26):
        for z in (0.68, 1.06):
            m.pipe([(x, 402.31, z + 0.253), (x, 404.57, z + 1.125), (x, 406.51, z + 1.125)], 0.04, metal)
        for i in (0, 3, 6):
            m.cuboid(x, 402.44 + i * 0.34, 0.25 + 0.14 * i, 0.069, 0.069, 1.16, metal)
    # Stadium canopy has a flared cap, louvres and a diagonal roof light.
    m = layers3["block/体育馆"]
    m.beam((-193.55, 243.46, 30.93), (-193.55, 243.46, 33.16), 4.18, 7.13, "a0a7a5", 40)
    for j in range(32):
        a = tau * j / 32
        m.beam(
            (-193.55 + 4.31 * cos(a), 243.46 + 4.31 * sin(a), 30.94),
            (-193.55 + 7.23 * cos(a), 243.46 + 7.23 * sin(a), 33.236),
            0.081,
            0.081,
            steel,
            6,
        )
    m.beam((-193.55, 243.46, 33.197), (-193.55, 243.46, 33.51), 7.57, 7.57, "c8c8c2", 42)

    # Follow the four curved roof patches with tapered, ribbed skylights.
    for k in range(4):

        def roof(u, v):
            return gym_roof(k, u, v, 0.22)

        for j in range(12):
            a = 0.13 + j * 0.048
            b = a + 0.048
            w = 0.123 if k % 2 == 0 else 0.086
            for t in (-w, 0):
                m.quad(roof(t, a), roof(t + w, a), roof(t + w, b), roof(t, b), "768588")
            m.beam(roof(-w, a), roof(w, a), 0.08, 0.08, steel, 6)
            for t in (-w, 0, w):
                m.beam(roof(t, a), roof(t, b), 0.081, 0.081, steel, 6)
    for x in (-221, -215, -209, -203, -185, -179, -173, -167):
        y = 193.18 + 0.103 * abs(x + 195)
        m.cuboid(x, y, 1.21, 4.58, 0.44, 9.91, "345969")
        for j in range(4):
            m.cuboid(x - 1.98 + j * 1.32, y - 0.29, 1.22, 0.085, 0.14, 9.97, metal)
        for z in (2.8, 4.39, 5.84, 7.28, 9.26):
            m.cuboid(x, y - 0.316, z, 4.69, 0.13, 0.083, metal)


def b11():
    # The lab feature identifies B11. Fit the visible corner to the east end of the south wing.
    m = layers3["block/B11"]
    f = Mesh("fine/B11百叶与窗框")
    B = m.frame(233.77, 411.17, 0)
    F = f.frame(233.77, 411.17, 0)
    clay = "bf7457"
    edge = "455a61"
    B(-4.42, 1.14, 0.14, 8.87, 2.28, 28.02, clay)
    B(-0.61, 7.28, 0.16, 1.26, 14.56, 28.01, clay)
    B(-4.42, 1.02, 28.117, 9.03, 2.12, 0.17, "ac644c")
    for j in range(7):
        z = 0.18 + 3.975 * j
        F(-4.39, -0.035, z + 0.121, 8.804, 0.071, 0.044, "9e614d")
        B(0.115, 4.49, z + 0.553, 0.232, 8.88, 2.914, "3e6a76")
        for t in range(10):
            F(0.249, 0.125 + 0.971 * t, z + 0.529, 0.083, 0.082, 2.971, edge)
        for h in (0.558, 2.228, 3.419):
            B(0.232, 4.48, z + h, 0.13, 8.96, 0.083, edge)
        B(0.123, 10.797, z + 0.378, 0.297, 3.416, 3.066, "344851")
        if j < 6:
            B(0.451, 10.81, z + 0.126, 0.978, 3.45, 0.934, "e1e0da")
            for y in (9.27, 10.8, 12.3):
                F(0.86, y, z + 1.025, 0.049, 0.053, 0.684, metal)
            for h in (1.23, 1.486, 1.701):
                F(0.86, 10.808, z + h, 0.046, 3.383, 0.043, metal)
        else:
            for l in range(17):
                F(0.356, 10.785, z + 0.577 + l * 0.163, 0.247, 3.38, 0.071, steel)
        if j == 6:
            continue
        # Recessed return next to the five full-height louvre modules.
        B(-14.31, -0.31, z + 0.122, 15.34, 1.67, 3.965, "384f56")
        B(-14.51, -1.34, z + 0.05, 15.83, 1.68, 0.681, "e0ded5")
        B(-21.51, -1.197, z + 0.688, 2.628, 0.272, 3.26, "42818a")
        for h in (0.84, 1.61, 2.38, 3.15):
            B(-21.51, -1.421, z + h, 2.68, 0.113, 0.079, edge)
        for n in range(5):
            x = -19.364 + 1.612 * n
            B(x, -1.41, z + 0.64, 1.58, 0.505, 3.35, "52626a")
            for l in range(18):
                F(x, -1.737, z + 0.752 + l * 0.178, 1.507, 0.217, 0.064, "82959c")
        for k in range(6):
            B(-20.17 + k * 1.612, -1.764, z + 0.64, 0.108, 0.178, 3.38, white)
        for k in (-11.81, -10.16, -8.76):
            B(k, -1.18, z + 0.671, 0.076, 0.124, 3.31, edge)
        for h in (1.13, 1.56, 2.43, 3.32):
            F(-10.34, -1.201, z + h, 3.36, 0.112, 0.067, metal)
        for h in (1.19, 1.44, 1.692):
            F(-10.3, -1.943, z + h, 3.47, 0.052, 0.046, metal)
        for k in (-11.91, -10.21, -8.79):
            F(k, -1.927, z + 0.63, 0.068, 0.064, 1.1, metal)
    B(-14.51, -1.33, 24.03, 15.83, 1.68, 0.738, "dddcd4")
    for x, y, h in [(-4.63, 2.02, 2.31), (-1.67, 2.81, 2.69), (-1.58, 10.18, 1.43)]:
        B(x, y, 28.09, 0.924, 0.881, h, clay)
        B(x, y, 28.09 + h, 1.064, 1.01, 0.131, "a45a41")
        for j in range(5):
            F(x, y - 0.467, 27.62 + h + j * 0.077, 0.5, 0.095, 0.04, edge)
    for z, r, h in [(28.05, 0.28, 1.25), (29.3, 0.152, 1.11), (30.41, 0.315, 1.61)]:
        m.beam((230.67, 414.52, z), (230.67, 414.52, z + h), r, r, "d2d1c8", 10)


def gym_roof(k, u, v, lift=0):
    """Shared curved metal roof and skylight reference surface."""
    a, b = [(u, -1), (1, u), (-u, 1), (-1, -u)][k]
    return (
        -193.55 + a * (39.81 - 4.17 * u * u) * v,
        243.46 + b * (55.8 - 6.4 * u * u) * v,
        30.21 - 17.42 * v**0.73 + 3.24 * v * u * u + lift,
    )
