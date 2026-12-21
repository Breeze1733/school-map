"""South threshold, pavement, verge and crossing details in plan coordinates."""

from terrain import *

ivory = "e9e6dc"
iron = "526265"


def gateway(m):
    B = m.frame(0, 0, A)
    # Two inner pairs, flanked by outer posts. The large dark recesses are open.
    for s in (-1, 1):
        for v in (8.08, 10.86, 19.65):
            B(394, s * v, 0.085, 3.25, 2.26, 0.38, "9f9c93")
            B(394, s * v, 0.465, 2.62, 1.79, 5.22, "cdc8b9")
            for k in (-1, 1):
                B(394, s * v + k * 0.713, 5.66, 2.61, 0.39, 1.54, ivory)
                B(395.33, s * v + k * 0.69, 0.57, 0.16, 0.31, 5.34, ivory)
            B(395.32, s * v, 1.54, 0.13, 0.89, 3.77, "887967")
            for j in range(6):
                B(395.4, s * v, 1.67 + j * 0.63, 0.044, 0.93, 0.033, "b8b09e")
            B(394, s * v, 7.19, 2.85, 2.09, 0.24, ivory)
        B(394, 9.47 * s, 5.62, 2.81, 4.87, 0.31, ivory)
        B(393, 9.47 * s, 0.34, 4.32, 1.43, 2.68, "455958")
        B(393, 9.47 * s, 3.05, 4.94, 2.13, 0.31, iron)
        B(395.97, 10.93 * s, 0.15, 0.41, 0.41, 1.13, "e2b141")
        B(396.02, 13.41 * s, 1.06, 0.092, 4.94, 0.145, "eeeae2")
        for k in range(6):
            B(396.08, s * (11.49 + 0.71 * k), 1.07, 0.05, 0.23, 0.145, "bd4436")
        for k in range(16):
            B(381.1, (k + 0.5) * s, 0.125, 4.11, 0.42, 0.021, ivory)
    for k in range(33):
        y = -6.87 + k * 0.43
        B(394, y, 0.16, 0.108, 0.076, 1.31, "9b9f9d")
        for a in (-1, 1):
            m.beam((*xy(394, y, A), 0.35), (*xy(394, y + 0.42 * a, A), 1.34), 0.025, 0.025, "949d99", 4)
        if k % 4 == 0:
            B(394, y, 0.094, 0.33, 0.29, 0.23, iron)
    B(394, 0, 1.47, 0.15, 14.16, 0.09, "bcc4bc")
    # Ground plane runs out to the street and flares to the angled parking pockets.
    apron = axial(P([(385, -21.7), (422, -29.5), (432, -26), (432, 26), (385, 21.7)]))
    apron = apron.difference(roads[3][0].buffer(roads[3][1] / 2)).difference(water)
    m.skin(apron, 0.081, "c5c3b9", -0.045)
    ground_keep.append(apron)
    for i in range(6):
        u = 401 + i * 3.03
        B(u, -19.2 - i * 0.47, 0.114, 5.38, 0.094, 0.014, ivory, -0.995)
        if i < 5:
            B(u + 2.57, -20.78 - i * 0.47, 0.114, 0.155, 1.66, 0.105, iron, 0.55)
    # Extend the two crossings across the outer boulevard, clear of the median.
    g, w = roads[3]
    t = g.project(Point(roads[26][0].coords[-1]))
    for side in (-1, 1):
        k = t + side * 47
        p = g.interpolate(k)
        q = g.interpolate(k + 1)
        C = m.frame(p.x, p.y, atan2(q.y - p.y, q.x - p.x))
        for s in (-1, 1):
            for j in range(11):
                C(0, s * (1.94 + 0.91 * j), 0.071, 4.32, 0.42, 0.018, ivory)
            C(3.46 * s, 6.6 * s, 0.07, 0.31, 10.4, 0.018, ivory)


def plaza_edge(m, plant):
    # Paving breaks across the main axis, shore lawn returns, grove inside A courts.
    for x, w, tone in [
        (-12.5, 6, "b3b2af"),
        (-6.5, 6, "bdbcb7"),
        (-2.55, 1.9, "a2a4a1"),
        (2.5, 8.2, "ceccc4"),
        (11.68, 10.15, "b9b9b4"),
    ]:
        m.cuboid(x, 245, 0.222, w, 266, 0.009, tone)
    for y in (127, 158, 181, 201, 219, 242, 265, 288, 311, 332, 355, 374):
        m.cuboid(0.64, y, 0.237, 31.68, 1.02, 0.014, "e1dfd6")
    for y in (146, 166, 176, 192, 206, 221, 230, 276, 292, 302, 319, 328, 346, 358):
        if plant(11.47, y, 0.34, 4.1 + 0.44 * sin(y), 3):
            m.cuboid(11.47, y, 0.244, 4.52, 5.44, 0.106, "729151")
    for i in range(3):
        y = 167.54 + 88 * i
        for x, t, w, k in [
            (-54, 3.6, 4.1, 2),
            (-48, -3.5, 4.25, 0),
            (-39, -3.6, 4.1, 3),
            (-31, 4.4, 3.23, 4),
            (-33, -3.7, 3.36, 1),
        ]:
            if i == 2 and x in (-39, -48):
                continue
            m.cuboid(x, y + t, 0.171, 5.6, 4.41, 0.18, "c1baac")
            m.cuboid(x, y + t, 0.352, 5.22, 4, 0.43, "527635")
            plant(x, y + t, 0.76, w, k)
        for t in (-23.7, 23.7):
            m.cuboid(-16.1, y + t, 0.241, 3.81, 7.96, 0.22, "c1bcad")
            m.cuboid(-16.1, y + t, 0.462, 3.46, 7.66, 0.55, "557a31")
            plant(-16.1, y + t, 0.97, 4.91, 3)
    for s in (-1, 1):
        for lo, hi in [(104, 129), (139, 166), (176, 212), (222, 247), (257, 311)]:
            for u in range(lo + 3, hi - 1, 9):
                plant(*xy(u, 16.87 * s - 0.27, A), 0.85, 4.07 + 0.49 * sin(u), 6 if u % 4 == 0 else 0)
        for u in range(329, 359, 7):
            plant(*xy(u, 23 * s, A), 0.26, 4.32, 4)
    # B9 and B10's waterfront courts, screened from the path by mixed trees.
    for x, y, w, d in [(94, 181, 31, 28), (94, 302, 31, 40)]:
        g = rect(x, y, w, d).difference(join(blocks)).difference(water).difference(line(promenade, 5.6))
        edge = g.difference(g.buffer(-2.07))
        m.skin(g, 0.105, "7ca760")
        m.skin(edge, 0.175, "b3b2af", 0.11)
        for u, v in ((-0.31, -0.29), (0.27, -0.25), (-0.23, 0.29), (0.27, 0.24)):
            a = x + w * u
            b = y + d * v
            if (y == 181 and b > 180) or not g.contains(Point(a, b)):
                continue
            plant(a, b, 0.14, 3.71 if u > 0 else 4.21, 8 if y == 302 else 2)
    for t in range(9, 348, 16):
        if 112 < t < 134:
            continue
        p = promenade.interpolate(t)
        q = promenade.interpolate(t + 1)
        a = atan2(q.y - p.y, q.x - p.x)
        u, v = xy(0, -2.21, a)
        x = p.x + u
        y = p.y + v
        if not any(g.distance(Point(x, y)) < 0.65 for g in blocks):
            m.pipe([(x, y, 0.13), (x, y, 4.17), (x - 0.11, y, 4.44), (x - 0.94, y, 4.71)], 0.056, "e2e6e3")
            m.cuboid(x - 0.91, y, 4.66, 0.51, 0.27, 0.108, "afb7b4")
    # Library arc, with a gap for the stair up the main axis.
    for a in [104, 114, 122, 128, 163, 169, 174, 181, 190, 201]:
        x, y = xy(52.5, 0, radians(a))
        plant(x, y, 1.97, 5.42 if a % 2 else 4.89, 2)
    for s in (-1, 1):
        for u in range(367, 427, 7):
            for d in (32.8, 39.1, 46.8):
                x, y = xy(u, s * d, A)
                if any(g.distance(Point(x, y)) < 2.2 for g in blocks):
                    continue
                plant(x, y, 0.09, 5.12 + sin(u) * 0.79, 2 if u % 2 else 0)
    for x, y in [(-33, 393), (-26, 388), (25, 392), (36, 396), (44, 403)]:
        m.cuboid(x, y, 0.15, 4, 4, 0.32, "b7b4a8")
        m.cuboid(x, y, 0.47, 3.72, 3.72, 0.39, "557a31")
        plant(x, y, 0.83, 5.36, 2)


def gutters(m):
    # Local tangents keep gratings and kerb seams clear of junction mouths.
    for i, (g, w) in enumerate(roads):
        if i == 26:
            continue
        for t in np.arange(12.8, g.length - 3, 27.4 if w >= 7 else 36.8):
            p = g.interpolate(t)
            q = g.interpolate(t + 0.8)
            a = atan2(q.y - p.y, q.x - p.x)
            B = m.frame(p.x, p.y, a)
            for s in (-1, 1):
                u, v = xy(0, s * (w / 2 + 0.3), a)
                if drive.contains(Point(p.x + u, p.y + v)):
                    continue
                v = s * (w / 2 - 0.19)
                B(0, v, 0.009, 0.72, 0.332, 0.008, "394044")
                for j in range(7):
                    B(0.091 * (j - 3), v, 0.017, 0.033, 0.313, 0.009, "777d7c")
                B(0, s * (w / 2 + 0.117), 0.154, 0.76, 0.15, 0.01, "9c9b93")
        if i in (5, 6, 7, 8, 9, 11, 13, 14, 15, 21, 23):
            for t in np.arange(22.15, g.length - 6, 63.28):
                p = g.interpolate(t)
                q = g.interpolate(t + 1)
                a = atan2(q.y - p.y, q.x - p.x)
                dx, dy = xy(0, -w * 0.294, a)
                x = p.x + dx
                y = p.y + dy
                if not drive.contains(disk(x, y, 0.52)):
                    continue
                m.skin(disk(x, y, 0.384, 6), 0.014, "3a4244")
                m.skin(disk(x, y, 0.327, 6), 0.019, "575e60")
                for j in range(-2, 3):
                    m.frame(x, y, a)(0, 0.096 * j, 0.02, 0.52 - 0.05 * abs(j), 0.021, 0.005, "727973")
