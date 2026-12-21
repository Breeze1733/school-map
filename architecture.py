"""Campus-specific envelopes, bays and arcades, on the metric site sheet."""

from terrain import *

ivory = "eee9de"
brick = "b56b45"
dark = "294659"
ash = "6b7b82"


def academic():
    m = layers3["block/A4 教学主楼"]
    # Deep frames around the centre atrium.
    m.cuboid(0, 410.96, 0.15, 26.4, 1.31, 17.1, dark)
    for x in np.linspace(-13, 13, 19):
        m.cuboid(x, 410.27, 0.15, 0.081, 0.11, 17.13, ash)
    for z in np.arange(1.18, 17, 0.98):
        m.cuboid(0, 410.23, z, 25.6, 0.16, 0.071, ash)
    for j in range(-6, 7):
        m.cuboid(j * 4.68, 409.76, 0.15, 0.73, 2.2, 18.74, brick)
    for i in (0, 1, 2):
        m.cuboid(0, 410.19, 4.33 + i * 4.14, 27, 0.44, 0.45, "4e4e4a")
    m.cuboid(0, 409.53, 17.72, 59, 2.65, 1.1, brick)
    m.cuboid(0, 407.87, 4.16, 16.6, 6.02, 0.41, ivory)
    for k in range(7):
        m.cuboid(0, 402.44 + 0.34 * k, 0.14, 23, 0.35, k * 0.14 + 0.14, "cdc3b6")
    for s in (-1, 1):
        m.cuboid(s * 24, 438, 24.7, 11.7, 13, 5, brick)
        m.cuboid(s * 24, 438, 29.73, 11.85, 13.1, 0.18, ivory)
        for j in range(6):
            m.cuboid(s * 24, 431.43, 26.1 + j * 0.19, 4.4, 0.12, 0.123, ash)
    for k in range(30):
        m.cuboid(0, 465.4 - 0.393 * k, 0.07, 20, 0.399, 0.16 * (k + 1), "c4bfb3")
    for x in (-9.8, 0, 9.8):
        m.pipe([(x, 465.44, 1.18), (x, 453.9, 5.88)], 0.069, ash)
    # A5 has seven window bays above two recessed storeys.
    x, y = 57.47, 448.4
    m = Mesh("block/A5")
    tags["A5"] = [x, y, 53.75]
    blocks.append(rect(x, y, 30.6, 35.22))
    m.cuboid(x, y, 0.15, 24.6, 29.5, 9, dark)
    m.cuboid(x, y, 8.9, 29.4, 34, 40.4, brick)
    m.cuboid(x, y, 49.3, 28.3, 33, 0.16, "b6b2a7")
    # Keep the existing parapet line. The roof headhouse reaches H=53.75.
    m.cuboid(x, y, 49.46, 10.6, 13.4, 4.07, brick)
    m.cuboid(x, y, 53.53, 10.94, 13.7, 0.22, "b6b2a7")
    for k in range(4):
        B = m.frame(x, y, k * pi / 2)
        w, d, n = (30.6, 17.61, 7) if k % 2 == 0 else (35.22, 15.3, 8)
        B(0, -d, 8.74, w, 0.65, 40.7, brick)
        B(0, -d, 49.3, w, 0.94, 2.77, brick)
        B(0, -d, 52.07, w + 0.1, 1.09, 0.17, "c89c7d")
        for j in range(n + 1):
            u = (j / n - 0.5) * (w - 2.32)
            B(u, -d - 0.31, 0.13, 1.85 if j in (0, n) else 0.55, 0.91, 49.2, brick)
            if j == n:
                continue
            gap = (w - 2.32) / n
            v = u + gap / 2
            for i in range(9):
                z = 10.03 + 3.96 * i
                B(v, -d - 0.36, z, gap - 0.53, 0.19, 2.51, dark)
                B(v, -d - 0.49, z + 1.63, gap - 0.54, 0.09, 0.074, ash)
                for t in (-0.86, 0, 0.86):
                    B(v + t, -d - 0.49, z, 0.064, 0.11, 2.5, ash)
                B(v, -d - 0.52, z - 0.1, gap - 0.46, 0.42, 0.14, "d79a72")
            for i in range(5):
                B(v, -d - 0.42, 46.05 + i * 0.41, gap - 0.55, 0.26, 0.25, "755047")
        B(0, -d + 0.69, 4.27, w, 2.67, 0.59, brick)
    m.cuboid(67, 428.3, 4.14, 13, 6, 0.49, brick)
    for i in range(3):
        m = layers3["block/A" + str(i + 1)]
        y = 167.54 + 88 * i
        # East opening of the U court, colonnade and open roof trellis.
        for s in (-1, 1):
            Y = y + s * 19.6
            m.cuboid(-21.43, Y, 5.16, 2.93, 15.6, 14.84, brick)
            for j in range(7):
                t = Y + (j - 3) * 1.82
                m.cuboid(-19.91, t, 9.1, 0.11, 0.66, 8.7, dark)
                m.cuboid(-19.8, t, 14, 0.17, 0.71, 0.19, ivory)
            m.cuboid(-21.4, Y, 20, 3.28, 15.63, 4.86, dark)
            for j in range(10):
                m.cuboid(-19.73, Y - 7 + j * 1.55, 20, 0.11, 0.072, 4.84, ash)
            for X in (-19.02, -28.9):
                m.cuboid(X, y, 25.21, 0.39, 56.4, 0.55, ivory)
                m.cuboid(X, y + s * 27.7, 0.14, 0.46, 0.53, 25.1, ivory)
            for j in range(10):
                m.cuboid(-24.2, y + s * (j + 0.5) * 1.19, 25.31, 9.5, 0.29, 0.35, ivory)
            for j in range(37):
                m.cuboid(-67 + j * 1.18, y + s * 28.8, 24.92, 0.22, 3.78, 0.48, ivory)
            m.cuboid(-45, y + s * 30.7, 24.93, 44.2, 0.31, 0.49, ivory)
            for j in range(5):
                m.cuboid(-20 + j * 0.59, Y, 0.1, 0.601, 13.5, 1.02 - j * 0.17, "c9c6bb")
        m.cuboid(-22, y, 5.1, 5.21, 30, 0.52, ivory)
        for j in range(-2, 3):
            m.cuboid(-19.9, y + j * 5, 0.14, 0.32, 0.37, 5, ivory)
        m.cuboid(-62.6, y, 4, 3, 7.8, 17.6, "b86a44")
        for j in range(8):
            for k in range(5):
                m.cuboid(-61.05, y + (k - 2) * 1.21, 6.4 + j * 1.68, 0.12, 0.51, 0.55, "573a31")
        m.skin(box(-60, y - 9, -24, y + 9), 0.17, "d1cfc2", -0.04)
        ground_keep.append(box(-60, y - 9, -24, y + 9))


def laboratories():
    for i, (u, v) in enumerate(
        [(298.1, 37.67), (298.1, -38.59), (189.6, 37.57), (189.5, -38.19), (109.6, 37.67), (109.5, -38.07)]
    ):
        m = layers3["block/B" + str(i + 3)]
        B = m.frame(0, 0, A)
        s = 1 if v > 0 else -1
        # Turquoise glass meeting rooms projecting over the axis.
        B(u, v - s * 0.72, 6.28, 10.41, 2.44, 8.35, "2c6872")
        for j in range(11):
            B(u + (j - 5) * 1.01, v - s * 1.978, 6.31, 0.104, 0.16, 8.36, "3a4549")
        for z in [6.27, 7.4, 10.52, 11.68, 14.63]:
            B(u, v - s * 2, z, 10.44, 0.19, 0.147, ash)
        for z in [6.08, 10.42, 14.63]:
            B(u, v - s * 0.96, z, 10.9, 2.63, 0.25, "d4d5cb")
        for x in (-5.24, 5.24):
            B(u + x, v - s * 0.95, 6.28, 0.12, 2, 8.32, "2c6872")
            B(u + x, v - s * 2, 6.28, 0.119, 0.17, 8.4, ash)
        B(u, v + s * 0.27, 0.15, 0.79, 1.42, 6.11, brick)
        if i < 2:
            # Brick end wall with narrow strips of small windows.
            t = 47.14 if s == 1 else 48
            B(308.1, s * t, 0.24, 1.58, 15.9, 21.9, brick)
            B(308.97, s * (t - 1), 4.96, 0.18, 2.68, 15.04, dark)
            for j in range(4):
                for k in range(5):
                    B(308.97, s * (t + 1.88 + 1.1 * k), 6 + j * 4.32, 0.18, 0.92, 0.95, "38565e")
            B(300.5, s * t, 21.74, 11, 7, 4.74, brick)
            for j in range(2):
                for k in range(2):
                    B(306.05, s * (t - 2 + k * 1.34), 22.98 + j * 1.34, 0.22, 0.94, 0.93, dark)
            for j in range(4):
                B(282.2, s * 38.1, 4.17 + j * 4.3, 20.6, 1.02, 0.37, "c18b66")


def dining():
    for k, g, h in [("第一饭堂", chain(63848, 63863), 14.6), ("第二饭堂", shape(63947), 15.55)]:
        m = Mesh("block/" + k)
        tags[k] = [*g.centroid.coords[0], h]
        blocks.append(g)
        one = k == "第一饭堂"
        m.skin(g.buffer(3.8), 0.23, "c3beb3", -0.03)
        m.skin(g, 10.13 if one else h - 0.23, dark, 0.21, dark)
        if one:
            m.skin(g.buffer(-3.7), h - 0.23, "989387", 10.11, "58544f")
            m.skin(g.buffer(0.51), 10.14, "928b7c", 9.88, ivory)
        for z in [0.22, 5.03, 9.76]:
            m.skin(g.buffer(0.52), z + 0.55, ivory, z)
        m.skin(g.buffer(1.93), h, ivory, h - 0.42)
        m.skin(g.buffer(-2.42), h + 0.18, "898d89", h)
        roof = g.buffer(-4)
        for x in np.arange(g.bounds[0], g.bounds[2], 13):
            for y in np.arange(g.bounds[1], g.bounds[3], 11):
                if roof.contains(rect(x, y, 6, 4)):
                    m.cuboid(x, y, h + 0.18, 5.4, 3.59, 1.04, "b3afa5")
                    for t in (-1.68, 0, 1.68):
                        m.cuboid(x + t, y, h + 1.22, 1.47, 2.42, 0.08, "576673")
        for x, y, a, w, _ in sides(g.simplify(0.63)):
            if w < 1:
                continue
            B = m.frame(x, y, a)
            n = max(1, round(w / 6.3))
            step = w / n
            for j in range(n):
                u = -w / 2 + j * step
                width = min(step * 0.48, 2.55)
                B(u, -0.16, 0.14, width, 0.93, 9.91 if one else 13.46, brick)
                B(u, -0.21, 10, 0.48, 0.54, h - 10, ivory)
                for z in (1.9, 3.9, 7, 9) if one else (1.9, 3.9, 7, 9, 12.3):
                    B(u + step / 2, -0.124, z, step, 0.29, 0.096, ash)
                for t in (0.33, 0.5, 0.67):
                    B(u + step * t, -0.09, 0.25, 0.094, 0.31, 9.82 if one else h - 0.73, ash)
            B(0, -0.26, 9.31, w + 0.24, 0.96, 0.98, brick)
            if one:
                for j in range(5):
                    B(0, -0.66, 10.47 + j * 0.238, w, 0.079, 0.051, ash)
                B(0, -0.21, 4.09, w + 0.28, 0.98, 1.82, brick)
            else:
                B(0, -0.38, 9.95, w, 0.75, 2.33, brick)
                B(0, -0.38, 13.7, w, 0.79, 1.54, brick)
        if one:
            B = m.frame(-357.078, 239.404, -0.6503)
            B(1, -1.6, 4.1, 14, 4.54, 0.32, "647b7e")
            for j in range(4):
                B(0, -3.94 + 0.54 * j, 0.08, 16, 0.56, 0.135 * (j + 1), "b0aba4")

            # Dining entrance in the close-up, with three hanging lanterns.
            def local(u, v, z):
                X, Y = xy(u, v, -0.6503)
                return (-357.078 + X, 239.404 + Y, z)

            for u in (-3.8, 1, 5.8):
                B(u, -3.66, 3.798, 0.039, 0.041, 0.31, "605b42")
                rings = [
                    (2.97, 0.116),
                    (3.064, 0.286),
                    (3.244, 0.465),
                    (3.47, 0.5),
                    (3.66, 0.395),
                    (3.784, 0.152),
                ]
                for (z, r), (h, R) in zip(rings, rings[1:]):
                    m.beam(local(u, -3.66, z), local(u, -3.66, h), r, R, "b23226", 16)
                for z in (2.916, 3.755):
                    m.beam(local(u, -3.66, z), local(u, -3.66, z + 0.076), 0.154, 0.155, "bc8e44", 12)
                B(u, -3.66, 2.74, 0.064, 0.069, 0.198, "a93126")
                for dx in (-1.62, 1.62):
                    B(u + dx, -1.46, 0.579, 0.324, 0.56, 3.557, ivory)
                for t in range(-2, 3):
                    B(u + 0.73 * t, -1.34, 0.588, 0.065, 0.128, 3.46, ash)
                for z in (0.68, 3.19, 3.89):
                    B(u, -1.34, z, 3.04, 0.158, 0.091, ash)
            # The white freestanding CANTEEN sign follows the next section of the curved entrance.
            x, y, a = -345.418, 231.973, -0.4428
            B = m.frame(x, y, a)
            B(0, -0.91, 0.24, 11.08, 1.69, 9.94, brick)
            B(0, -2.12, 0.24, 9.82, 0.64, 0.21, ivory)
            for u in [-4.5, -3.32, -2.14]:
                for z in (2.56, 6.63):
                    B(u, -1.79, z, 0.51, 0.18, 2.16, dark)
                    B(u, -1.93, z - 0.05, 0.58, 0.32, 0.084, "be8f77")
            for j in range(4):
                B(0, -1.72, 10.24 + j * 0.27, 10.87, 0.09, 0.065, ash)
            for j in range(9):
                B(-5 + j * 1.26, -0.92, 14.17, 0.23, 2.39, 0.23, ivory)
            strokes = {
                "C": [
                    [
                        (0.91, 1.18),
                        (0.71, 1.34),
                        (0.34, 1.34),
                        (0.1, 1.05),
                        (0.1, 0.31),
                        (0.31, 0.055),
                        (0.76, 0.055),
                        (0.95, 0.22),
                    ]
                ],
                "A": [[(0, 0), (0.43, 1.37), (0.64, 1.37), (1.03, 0)], [(0.2, 0.5), (0.83, 0.5)]],
                "N": [[(0.09, 0), (0.09, 1.33), (0.94, 0), (0.94, 1.37)]],
                "T": [[(0.49, 0), (0.49, 1.38)], [(0, 1.29), (1, 1.29)]],
                "E": [[(0.94, 1.31), (0.09, 1.31), (0.09, 0.07), (0.97, 0.07)], [(0.09, 0.7), (0.84, 0.7)]],
            }
            for i, c in enumerate("CANTEEN"):
                outline = sh.union_all([L(p).buffer(0.117, join_style=2, cap_style=2) for p in strokes[c]])
                start = len(m.v)
                m.skin(outline, 0.17, ivory, -0.14)

                def pt(u, z, v):
                    X, Y = xy(u - 4.19 + i * 1.21, -2.13 - v, a)
                    return x + X, y + Y, z + 0.745

                m.v[start:] = [pt(*p) for p in m.v[start:]]
        else:
            from field_details import second

            second(m)


def teaching_roof(m, key, h):
    """Rows of tilted collectors seen on the north/south aerial, February 2022."""
    if key.startswith("A4"):
        runs = [(-28, 415, 56, 3), (-11, 447, 26, 2)]
    else:
        y = 167.54 + (int(key[1]) - 1) * 88
        runs = [(-65, y - 23.6, 34, 3), (-65, y + 15.9, 36, 3), (-87, y - 25, 11, 6)]
    for x, y, count, rows in runs:
        for j in range(rows):
            v = y + j * 2.33
            z = h + 0.49
            m.cuboid(x + count / 2, v + 0.85, z - 0.2, count, 0.13, 0.32, ash)
            m.cuboid(x + count / 2, v + 1.64, z - 0.2, count, 0.12, 0.58, ash)
            for k in range(count):
                a = x + k
                color = "435b70" if (j + k) % 3 else "436485"
                m.quad(
                    (a, v, z),
                    (a + 0.956, v, z),
                    (a + 0.956, v + 1.8, z + 0.43),
                    (a, v + 1.8, z + 0.43),
                    color,
                )
