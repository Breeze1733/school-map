"""Visible elevations estimated from exterior photographs."""

from terrain import *

cream = "e5e4df"
brick = "b76b4e"
pane = "37636a"
trim = "7b8786"


def graduate(key, g, south, h, n):
    # Two roof levels, following the bend through each courtyard. Only draw
    # balconies on original perimeter edges, never on the internal height cut.
    m = Mesh("block/" + key)
    blocks.append(g)
    tags[key] = [*g.centroid.coords[0], h + 3.6]
    from closeup import balconies, corridor

    fine = Mesh("fine/" + key)
    wall = "a18278"
    belt = "c3c3bf"
    shadow = "4a5154"
    for high, foot in enumerate((g.difference(south), g.intersection(south))):
        H = h + 3.6 * high
        m.skin(foot, H - 0.35, "aaa89e", 0.09, wall)
        m.skin(foot.difference(foot.buffer(-0.29, join_style=2)), H, belt, H - 0.36)
        roof = foot.buffer(-2.1)
        for x in np.arange(foot.bounds[0] + 3, foot.bounds[2], 9):
            for y in np.arange(foot.bounds[1] + 3, foot.bounds[3], 8):
                if roof.contains(rect(x, y, 4, 2.4)):
                    m.cuboid(x, y, H - 0.34, 4, 2.4, 0.63, "939797")
                    for u in (-1, 1):
                        m.cuboid(x + u, y, H + 0.29, 1.75, 2, 0.12, "4c6068")
    # Each end of the atrium has a return wall. The south lobby is two storeys high.
    for x, y, a, w, inner in sides(g):
        if w < 1.8:
            continue
        high = int(south.contains(Point(x, y)))
        H = h + high * 3.6
        N = n + high
        B = m.frame(x, y, a)
        entrance = abs(a) < 0.01 and 21 < w < 24 and not inner
        # The paired wings at E1 are open around a short, recessed central gallery.
        if key.startswith("E1") and x < 150 and abs(y - 766.57) < 1 and w > 8:
            B(0, -0.065, 0.13, w, 0.19, H - 0.21, "3b3f44")
            for j in range(N):
                z = j * H / N
                B(0, -0.62, z + 0.22, w + 0.32, 1.38, 1.12, "bcc0c2")
                for t in (-0.32, 0, 0.32):
                    B(t * w, -0.73, z + 1.26, 0.18, 1.16, H / N - 1.03, "85878a")
            continue
        if inner and 8 < w < 10:
            B(0, -0.06, 0.11, w, 0.18, H - 0.17, "59636b")
            for j in range(N):
                z = j * H / N
                B(0, -0.18, z + 0.08, w, 0.41, 0.91, "d7dbdc")
                for t in (-2.01, 2.01):
                    B(t, -0.19, z + 1.22, 0.98, 0.13, 1.79, "c3c9c8")
                    B(t, -0.28, z + 1.29, 0.85, 0.09, 1.62, "304957")
                    B(t, -0.35, z + 1.31, 0.055, 0.07, 1.62, "aeb9ba")
                    B(t, -0.34, z + 2.48, 0.85, 0.074, 0.06, "acb5b7")
            continue
        if w < 10 or (w < 12 and not inner) or (abs(sin(a)) > 0.99 and w > 30):
            B(0, -0.044, 0.14, w, 0.116, 0.98, "777875")
            for j in range(1, N):
                B(0, -0.052, j * H / N, w, 0.054, 0.042, "7f6259")
            B(0.5 * w - 0.26, -0.106, 0.14, 0.155, 0.16, H - 0.17, cream)
            if w > 30:
                for u in (-5.2, 5.2):
                    B(u, -0.114, 0.14, 4.7, 0.26, H - 0.33, shadow)
                    for j in range(N):
                        B(u, -0.38, j * H / N + 0.2, 4.81, 0.72, 0.94, belt)
            elif w > 10 and abs(sin(a)) > 0.79 and not (key.startswith("E1") and y < 762 and x < 150):
                for j in (1, 2, 3, N - 4, N - 3, N - 2):
                    B(0, -0.089, j * H / N, w, 0.185, 1.21, "ced1d2")
            continue
        if inner or (
            key.startswith("E1") and 761 < y < 781 and abs(cos(a)) > 0.7 and (a > 2 or abs(a) < 0.15)
        ):
            corridor(B, fine.frame(x, y, a), w, H, N)
            continue
        if entrance:
            balconies(B, fine.frame(x, y, a), w, H, N)
            continue
        if not inner and w > 18 and cos(a) < -0.68 and (y > 790 or (key.startswith("E1") and y > 781)):
            # The outer north galleries have horizontal spandrels spanning several rooms.
            bays = round((w - 1.17) / 3.77)
            pitch = (w - 1.17) / bays
            B(0, -0.13, 0.2, w - 1.02, 0.25, H - 0.42, "373c43")
            for j in range(N):
                z = j * H / N
                step = H / N
                pale = (
                    j in (2, 3, 4)
                    if key.startswith("E1") and w > 35
                    else j in (1, 2, 3, N - 4, N - 3, N - 2)
                    if w < 35
                    else j in (2, 3, 4, 7)
                )
                B(0, -0.74, z + 0.11, w - 0.48, 1.57, 0.18, "88878a")
                B(0, -1.42, z + 0.25, w - 0.51, 0.23, 1.06, "cdd1d3" if pale else "9d7e75")
                B(0, -1.41, z + 1.31, w - 0.49, 0.21, 0.068, "a6a6a6")
                for k in range(bays):
                    u = (k + 0.5 - bays * 0.5) * pitch
                    B(u, -0.29, z + 1.31, pitch - 0.36, 0.23, 1.87, "395261")
                    for t in (-0.37, 0.03, 0.34):
                        B(u + t * pitch, -0.44, z + 1.32, 0.069, 0.09, 1.79, "959391")
                    B(u, -0.43, z + 2.76, pitch - 0.33, 0.11, 0.069, trim)
                    B(u - 0.5 * pitch, -0.81, z + 1.36, 0.16, 1.47, step - 1.19, "a38d86")
                    if j > 0 and (k + 2 * j) % 4:
                        B(u + 0.91, -0.84, z + 1.31, 0.79, 0.71, 0.59, "c9c4be")
                        B(u + 0.91, -1.21, z + 1.39, 0.55, 0.068, 0.41, "666b6d")
                    if j > 0:
                        B(u - 0.67, -1.4, z + 1.34, 0.055, 0.061, 0.54, trim)
                for h0 in (1.58, 1.84):
                    B(0, -1.39, z + h0, w - 0.63, 0.055, 0.063, "777774")
            B(0, -0.71, H - 0.57, w + 0.03, 1.91, 0.64, wall)
            for t in (-1, 1):
                B(t * (w / 2 - 0.33), -0.71, 0.13, 0.71, 1.78, H - 0.14, wall)
            for u in np.linspace(-w * 0.45, w * 0.45, bays + 1):
                B(u, -0.52, H, 0.25, 0.68, 0.86, "997c6e")
            B(0, -0.58, H + 0.8, w - 0.28, 1.14, 0.146, wall)
            continue
        bays = max(2, round((w - 1.2) / 5.14))
        d = (w - 1.2) / bays
        base = 0
        B(0, -0.071, 0.25, w - 1.14, 0.19, H - 0.69, "393e40")
        for j in range(base, N):
            z = j * H / N
            step = H / N
            # Some floors have pale bands crossing the recessed balcony openings.
            tone = "cfd0cd" if j in (1, 2, 3, N - 4, N - 3, N - 2) else wall
            B(0, -0.59, z + 0.06, w - 0.46, 1.28, 0.22, "c1bfba")
            B(0, -1.18, z + 0.26, w - 0.46, 0.175, 0.83, tone)
            for k in range(bays):
                u = (k + 0.5) * d - w * 0.5 + 0.6
                B(u, -0.24, z + 1.19, 0.49 * d, 0.19, 1.55, "435764")
                B(u, -0.38, z + 1.2, 0.065, 0.115, 1.58, "bcbbb6")
                B(u, -0.74, z + 1.06, 0.52 * d, 1.08, 0.14, "a5a39d")
                B(u, -1.02, z + 2.62, 0.54 * d, 0.48, 0.18, "bfbdb9")
                for s in (-1, 1):
                    B(u + s * d * 0.26, -0.85, z + 1.08, 0.138, 1.02, 1.69, "aaa8a4")
                if (j + k) % 4:
                    B(u - 0.378 * d, -0.53, z + 1.17, 0.86, 0.65, 0.66, "c2c1b8")
                    B(u - 0.378 * d, -0.877, z + 1.24, 0.61, 0.073, 0.48, "5c6261")
                B(u, -0.35, z + 2.85, 0.47 * d, 0.28, 0.51, "444b4e")
                for t in range(3):
                    B(u, -0.53, z + 2.93 + t * 0.157, 0.46 * d, 0.091, 0.043, "808789")
                B(u - d * 0.5, -0.63, z + 0.11, 0.22, 1.34, step - 0.13, "ac9a90")
            B(0, -1.26, z + 1.13, w - 0.32, 0.097, 0.065, trim)
        B(0, -0.64, H - 0.55, w + 0.18, 1.53, 0.56, wall)
        for u in (-w / 2 + 0.28, w / 2 - 0.28):
            B(u, -0.54, 0.12, 0.6, 1.2, H - 0.15, wall)

    apron = g.buffer(4.4, join_style=2).difference(g).difference(border).difference(water)
    m.skin(apron, 0.164, "c9c7c2", 0.03)
    ground_keep.append(apron)


def railings():
    # On-sheet railing lines on the south ground-floor perimeter of E1.
    m = layers3["block/E1 研究生宿舍西栋"]
    for i, g in chains("栏杆"):
        for z in (0.46, 0.84, 1.23):
            m.pipe([(x, y, z) for x, y in g.coords], 0.044, trim)
        for q in np.linspace(0, g.length, ceil(g.length / 1.23) + 1):
            p = g.interpolate(q)
            m.cuboid(p.x, p.y, 0.16, 0.078, 0.078, 1.07, trim)


def classrooms():
    railings()
    for i in range(3):
        m = layers3["block/A" + str(i + 1)]
        y = 167.54 + 88 * i
        if i == 0:
            # Southwest end facing the gym. Top floor sits behind a three-bay loggia.
            for j in range(6):
                z = 4 * j
                m.cuboid(-81.48, 135.01, z + 0.22, 15.95, 0.31, 3.83, "3e4040")
                m.cuboid(-81.48, 134.68, z + 0.17, 16.07, 0.85, 0.91, cream if j != 5 else brick)
                for k in range(3):
                    x = -86.43 + 4.96 * k
                    m.cuboid(x, 134.79, z + 1.13, 3.87, 0.22, 2.33, "283a43")
                    for t in (-1.22, 0, 1.22):
                        m.cuboid(x + t, 134.65, z + 1.16, 0.068, 0.104, 2.31, trim)
                    if j:
                        for dz in (1.17, 1.39):
                            m.cuboid(x, 133.8, z + dz, 4.63, 0.081, 0.064, trim)
                        for t in np.arange(-1.98, 2.2, 0.23):
                            m.cuboid(x + t, 133.8, z + 0.58, 0.049, 0.056, 0.83, trim)
                m.cuboid(-81.48, 134.32, z + 0.15, 16.12, 1.95, 0.33, cream)
            for x in (-88.92, -83.96, -79, -74.04):
                m.cuboid(x, 134.46, 0.13, 1.04, 2.26, 24.25, brick)
            m.cuboid(-81.48, 134.34, 24.24, 16.87, 3.95, 0.54, cream)
            for x in (-89.35, -85.53, -81.43, -77.32, -73.6):
                m.cuboid(x, 133.28, 23.88, 0.25, 0.29, 1.1, cream)
            for y0 in (137.41, 140.77, 146.64):
                m.cuboid(-88.45, y0, 24.16, 1.18, 1.13, 2.8, "cecab8")
                m.cuboid(-88.45, y0, 26.96, 1.29, 1.29, 0.18, cream)
            m.cuboid(-89.62, 146.34, 0.21, 2.17, 18.92, 23.94, brick)
            for j in range(6):
                for yp in (141.76, 146.66, 151.56):
                    m.cuboid(-90.76, yp, 4 * j + 1.01, 0.21, 3.42, 2.14, "344550")
                    for t in (-0.75, 0.75):
                        m.cuboid(-90.92, yp + t, 4 * j + 1.01, 0.106, 0.085, 2.14, trim)
        # North end projects above the white roof frame. The glass turns into the court.
        m.cuboid(-24.5, y + 26.65, 4.9, 7.32, 5.56, 22.31, brick)
        m.cuboid(-24.5, y + 26.65, 27.21, 7.43, 5.65, 0.21, "c19275")
        for s in (-1, 1):
            Y = y + s * 19.6
            m.cuboid(-19.54, Y, 19.88, 0.39, 15.42, 4.95, pane)
            for j in range(11):
                m.cuboid(-19.31, Y + (j - 5) * 1.51, 19.91, 0.073, 0.086, 4.94, trim)
            for z in (20.08, 21.2, 23.88, 24.81):
                m.cuboid(-19.3, Y, z, 0.11, 15.36, 0.082, trim)
            for j in range(7):
                t = Y + (j - 3) * 1.82
                m.cuboid(-19.78, t, 6.55, 0.14, 0.58, 0.69, "485f64")
                for z in (10.32, 14.11, 17.68):
                    m.cuboid(-19.69, t, z, 0.15, 0.71, 0.12, cream)
            for z in (5.95, 8.16, 18.91):
                m.cuboid(-19.936, Y, z, 0.09, 15.58, 0.066, "884734")
            # Brick piers on the interior elevation, white ribbon spandrels.
            for j in range(7):
                x = -25.4 - j * 6.92
                m.cuboid(x, y + 10.42 * s, 0.16, 0.81, 1.94, 24.37, brick)
            for j in range(1, 6):
                m.cuboid(-45.3, y + 10.44 * s, 4 * j + 0.19, 44.3, 0.29, 0.62, cream)
        for u in range(5):
            m.cuboid(-19.91 + 0.41 * u, y, 0.163, 0.42, 20, 0.73 - 0.14 * u, "c4c1b9")
        for t in (-8.9, 8.9):
            m.pipe([(-20.1, y + t, 1.88), (-17.98, y + t, 1.18)], 0.048, trim)
        for j in range(6):
            m.cuboid(-23 + j * 0.69, y + 11.7, 18.61, 0.087, 0.16, 6.14, trim)
        m.cuboid(-21.48, y + 11.81, 18.65, 4.46, 0.18, 6.06, pane)
    # The south front of A4 has side bays around a tall recessed central hall.
    m = layers3["block/A4 教学主楼"]
    for left, right in [(-48.7, -13.25), (13.25, 32.71)]:
        w = right - left
        n = round(w / 4.6)
        d = w / n
        m.cuboid((right + left) / 2, 411.5, 0.13, w, 1.43, 24.76, brick)
        for i in range(n):
            x = left + (i + 0.5) * d
            for j in range(6):
                z = j * 4.05 + 1.05
                m.cuboid(x, 410.72, z, d - 0.74, 0.27, 2.33, "355562")
                for k in (-1, 0, 1):
                    m.cuboid(x + k * (d - 0.74) / 4, 410.56, z, 0.066, 0.091, 2.32, trim)
                m.cuboid(x, 410.52, z + 1.66, d - 0.74, 0.11, 0.093, trim)
                m.cuboid(x, 410.54, z - 0.12, d - 0.53, 0.49, 0.134, "cf9778")
            m.cuboid(x - d / 2, 410.48, 0.19, 0.73, 0.81, 19.63, brick)
    m.cuboid(0, 410.63, 17.62, 27, 1.51, 7.39, brick)
    for j in range(2):
        for i in range(-4, 5):
            x = i * 2.94
            z = 18.26 + j * 3.61
            m.cuboid(x, 409.78, z, 2.56, 0.28, 2.14, pane)
            m.cuboid(x, 409.6, z, 0.071, 0.13, 2.16, trim)
            m.cuboid(x, 409.6, z + 1.49, 2.61, 0.13, 0.094, trim)
    m.cuboid(-8, 410.38, 24.78, 81.6, 2.33, 0.53, brick)
    for j in range(5):
        z = 4.18 + j * 4.04
        m.cuboid(37.5, 441.72, z, 10.88, 5.52, 0.42, brick)
        for side in (-1, 1):
            for r in (0.51, 0.9, 1.37):
                m.cuboid(37.5, 441.72 + side * 2.67, z + r, 10.88, 0.1, 0.088, trim)
            for x in range(33, 43, 2):
                m.cuboid(x, 441.72 + side * 2.67, z, 0.084, 0.1, 1.37, trim)


def labs():
    # Break up the repeated flat roofs on the two banks of the entrance axis.
    for i, (u, v) in enumerate(
        [(298.1, 37.67), (298.1, -38.59), (189.6, 37.57), (189.5, -38.19), (109.6, 37.67), (109.5, -38.07)]
    ):
        m = layers3["block/B" + str(i + 3)]
        B = m.frame(0, 0, A)
        s = 1 if v > 0 else -1
        if i >= 2:
            B(u + 4, s * 56, 21.52, 8, 7.25, 3.54, brick)
            B(u + 4, s * 56, 25.06, 8.32, 7.54, 0.23, cream)
            for j in range(5):
                B(u + 8.04, s * 56, 22.82 + j * 0.226, 0.18, 4.21, 0.137, trim)
        for k in range(3):
            a = u - 6 + k * 4.23
            b = abs(v) + 4.43
            B(a, s * b, 21.72, 2.9, 2.04, 1.27, "afbab9")
            for t in (-0.7, 0.7):
                B(a + t, s * b, 22.99, 1.17, 1.55, 0.12, "586870")
            for t in (-0.65, 0, 0.65):
                B(a, s * (b + t), 23.11, 2.76, 0.068, 0.077, cream)
        for k in range(2):
            x = u - 5 + k * 2.05
            m.pipe(
                [
                    (*xy(x, s * (abs(v) + 6.1), A), 21.54),
                    (*xy(x, s * (abs(v) + 6.1), A), 23.68),
                    (*xy(x, s * (abs(v) + 8), A), 23.68),
                    (*xy(x, s * (abs(v) + 8), A), 25.19),
                ],
                0.34,
                "b8c1bf",
                8,
            )
        for j in range(4):
            for k in (-1, 1):
                B(u + 4.88 * k, v - s * 2.07, 6.6 + j * 1.93, 0.28, 0.25, 1.83, "627574")
