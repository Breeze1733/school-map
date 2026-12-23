"""Street-level details in metres."""

from terrain import *

chalk = "ebe7d8"
brick = "b8623d"
metal = "acb2ae"
glass = "365461"
palms = []


def hotel(key, g):
    m = Mesh("block/" + key)
    tags[key] = [31, 788, 32]
    # 1-25. The standard contour encloses two unhatched courts. Recover
    # the inside edges of their triangulated ink strokes (建筑轮廓线).
    for ref in (40463, 40464):
        stroke = sh.union_all([P(triangle) for triangle in routes[ref]])
        g = g.difference(P(stroke.interiors[0]))
    # 35752, 36135/38, 36073/95 and 36148 mark the changes of volume.
    high = g.intersection(P([(-20, 760), (82, 760), (82, 786.181),
                             *points(36135)[::-1], (-20, 777.466)]))
    podium = g.difference(high)
    west = podium.intersection(P([(-20, 775), (22, 775), (22, 804.071),
                                  *points(36073)[::-1], (55, 827), (-20, 827)]))
    east = podium.difference(west)
    lobby = east.intersection(P([(50.745, 786.181), (83, 786.181), (83, 818)]))
    low = east.difference(lobby)
    whole = g
    blocks.append(whole)

    def screen(B, u, v, z, w, h):
        B(u, v, z, w, 0.26, h, glass)
        for j in np.arange(0.18, h, 0.245):
            B(u, v - 0.19, z + j, w, 0.134, 0.074, "c7b9a8")
        for t in np.linspace(-w / 2, w / 2, 5):
            B(u + t, v - 0.24, z, 0.09, 0.19, h, metal)

    # The entrance photograph shows eight screen divisions at the high
    # end, three opposite. These are facade modules, not measured levels.
    volumes = [(high, 31.5, 8), (west, 15.3, 3), (low, 10.6, 2), (lobby, 7.68, 1)]
    for footprint, h, steps in volumes:
        m.skin(footprint, h, "a29e93", 0.08, brick if footprint != lobby else chalk)
        m.skin(footprint.buffer(0.07).difference(footprint.buffer(-0.28)), h + 0.71, brick, h - 0.34)
        for x, y, a, w, inside in sides(sh.orient_polygons(footprint)):
            if w < 3.2:
                continue
            B = m.frame(x, y, a)
            probe = Point(x + 0.45 * sin(a), y - 0.45 * cos(a))
            adjacent = max((height for part, height, _ in volumes if part.contains(probe)), default=0)
            if footprint == lobby:
                continue
            step = (h - 1.26) / steps
            count = max(1, round((w - 0.98) / 2.52))
            pitch = (w - 0.98) / count
            for j in range(steps):
                z = 0.08 + j * step
                if z + 0.55 < adjacent:
                    continue
                B(0, -0.06, z + step - 0.18, w, 0.29, 0.16, "94482f")
                for i in range(count):
                    u = (i + 0.5) * pitch - w * 0.5 + 0.49
                    if footprint == high and y > 786 and x + u * cos(a) > 71.7:
                        continue
                    B(u, -0.092, z + 0.64, 1.25, 0.24, step - 0.99, "e2d7c0")
                    B(u, -0.231, z + 0.75, 1.059, 0.078, step - 1.24, glass)
                    B(u, -0.284, z + 0.73, 0.062, 0.07, step - 1.2, "c4c6bc")
                    B(u, -0.291, z + step * 0.59, 1.13, 0.051, 0.085, "c4c6bc")
                    B(u, -0.207, z + 0.55, 1.43, 0.5, 0.126, "d19f78")
    # The two projecting volumes have different heights, silver slats and terracotta spandrels.
    for X, Y, n, step in [(75.4, 789.24, 8, 3.78), (44.5, 817.7, 3, 4.76)]:
        h = n * step
        m.cuboid(X, Y, 0.12, 7.43, 7.52, h + 0.14, brick)
        for t in (pi, pi / 2):
            B = m.frame(X, Y, t)
            for j in range(n):
                screen(B, 0, -3.79, 0.38 + j * step, 7.04, step - 0.33)
    # Central vertical glass bay, high brick cap and recessed white lobby.
    m.cuboid(44.3, 788.55, 6.1, 5.09, 5.53, 25.7, glass)
    for a in (pi, pi / 2, -pi / 2):
        B = m.frame(44.3, 788.55, a)
        for t in (-2.42, 0, 2.42):
            B(t, -2.79, 6.1, 0.24, 0.23, 25.73, metal)
        for j in range(7):
            B(0, -2.8, 6.21 + 3.69 * j, 5.01, 0.21, 0.13, metal)
    m.cuboid(44.3, 788.55, 31.74, 5.28, 5.78, 3.39, brick)
    a = 2.346
    X, Y = 57.85, 803.84
    B = m.frame(X, Y, a)
    B(0, -0.22, 0.16, 26.67, 0.71, 7.63, chalk)
    B(0, -0.58, 0.27, 24.62, 0.32, 5.99, "384d53")
    for t in range(-12, 13, 2):
        B(t, -0.76, 0.21, 0.13, 0.21, 6.1, metal)
        if t % 4 == 0:
            B(t, -0.91, 0.18, 0.54, 0.54, 6.08, chalk)
    B(0, -4.06, 5.36, 17.32, 7.66, 0.29, "6c9094")
    for u in np.linspace(-8.68, 8.68, 12):
        B(u, -4.06, 5.17, 0.093, 7.79, 0.32, "b3c4bf")
    for i in range(4):
        B(0, -1.08 - i * 2.25, 5.11, 17.39, 0.14, 0.37, "c3c7bf")
    for s in (-1, 1):
        B(s * 7.36, -6.58, 0.26, 0.41, 0.41, 5.13, metal)
        B(s * 10.54, -3.85, 0.24, 1.95, 1.65, 0.62, "ac7853")
        B(s * 10.54, -3.85, 0.85, 1.72, 1.42, 0.61, "577439")

    def loc(u, v):
        dx, dy = xy(u, v, a)
        return X + dx, Y + dy

    plaza = P(path("46,824 47,814 68,793 82,793 98,800 98,825")).difference(whole).difference(drive)
    m.skin(plaza, 0.202, "b4b6ad", 0.03)
    for i in range(-14, 15):
        m.skin(line(L([loc(i * 1.84, -1), loc(i * 1.84, -34)]), 0.051).intersection(plaza), 0.213, "868c83")
    for i in range(1, 17):
        m.skin(line(L([loc(-26, -i * 1.84), loc(26, -i * 1.84)]), 0.051).intersection(plaza), 0.213, "868c83")
    loop = curve(
        [snap(roads[12][0], (50, 829)), loc(12, -12), loc(-9, -12), (88, 803), snap(roads[8][0], (105, 803))],
        2,
    )
    pavement = line(loop, 6.3).difference(drive).difference(whole)
    m.skin(pavement, 0.224, "565d61", 0.02)
    for side in (-1, 1):
        m.skin(line(loop.offset_curve(side * 2.93), 0.107).intersection(pavement), 0.24, chalk)
    for t in np.arange(2, loop.length - 3, 5.87):
        m.skin(line(substring(loop, t, t + 3.1), 0.128).intersection(pavement), 0.24, chalk)
    ground_keep.extend([plaza, pavement, whole.buffer(0.68), box(47, 794, 97, 827)])
    for t in [-6.3, 6.3]:
        B(t, -4.38, 0.25, 1.86, 1.86, 0.57, "905b3f")
        B(t, -4.38, 0.82, 1.72, 1.72, 0.56, "58752e")
    for j in range(6):
        B(0, -1.61 - j, 5.62, 17.27, 0.071, 0.08, metal)
    for j in range(3):
        B(0, -2.17 - 0.53 * j, 0.215, 11.92, 0.53, 0.12 * (3 - j), "bfc1b9")
    # Recessed lintel on the upper guest floor.
    m.cuboid(59.22, 786.41, 30.66, 24.2, 0.69, 1.72, "cc7750")
    for x in (71.2, 75.3, 79.4, 83.5, 87.6):
        m.skin(disk(x, 796.7, 1.26), 0.36, "698044", 0.08)
        palms.append((x, 796.7))
    for x in (54.3, 58.6, 62.9):
        m.skin(disk(x, 822.7, 1.25), 0.37, "718347", 0.08)
        palms.append((x, 822.7))


def canteen():
    # 2021 view from south bridge. Height raster comes from the same deck triangles.
    x, y, a = -345.418, 231.973, -0.4428

    def loc(u, v):
        dx, dy = xy(u, v, a)
        return x + dx, y + dy

    def panel(u, v, w, d):
        return rect(*loc(u, v), w, d, a)

    m = Mesh("deck/一饭前阶")
    top = panel(0.5, -8.86, 27, 12.74)
    m.skin(top, 0.734, "d3c6af", 0.05, "ac9e8b")
    for j in range(5):
        v = -15.49 - 0.41 * j
        m.skin(panel(0.5, v, 26, 0.43), 0.718 - 0.113 * j, "999994", 0.03, "5f5e59")
        m.skin(panel(0.5, v - 0.16, 26, 0.044), 0.721 - 0.113 * j, "c1bfb6")
    ground_keep.append(panel(0.5, -10, 27, 15.6))
    ground_keep.append(panel(0, -24, 15.3, 17))
    ground_keep.append(panel(0, -36, 11.5, 12))
    # Break the verge at the steps, keeping the side trees and hedge.
    m.skin(panel(1, -18.01, 19, 1.49).difference(drive), 0.172, "bdad98", 0.012)
    m = Mesh("street/一饭前坪")
    B = m.frame(x, y, a)
    for i in range(-6, 7):
        B(0.5 + i * 2.16, -8.86, 0.738, 0.113, 12.72, 0.016, "978e7f")
    for j in range(7):
        B(0.5, -2.61 - j * 2.077, 0.737, 26.98, 0.112, 0.019, "978e7f")
    for u in (-4.2, 5.2):
        for j in range(5):
            z = 0.718 - 0.113 * j
            B(u, -15.49 - 0.41 * j, z, 1.86, 0.42, 0.34, "bea987")
            B(u, -15.49 - 0.41 * j, z + 0.34, 1.58, 0.41, 0.13, "934e3d")
            for k in range(-2, 3):
                B(
                    u + 0.28 * k,
                    -15.49 - 0.41 * j,
                    z + 0.43,
                    0.29,
                    0.32,
                    0.125 + 0.1 * cos(k * 7 + j),
                    "844039" if j % 2 else "767232",
                )
    for s in (-1, 1):
        B(0.5 + s * 12.29, -10, 0.74, 1.23, 8.45, 0.29, "b5a891")
        B(0.5 + s * 12.29, -10, 1.03, 1.11, 8.25, 0.41, "647838")


def gym_front():
    m = Mesh("street/体育馆南坪与商铺过街")
    # South end of the plaza. The corner lawn edges are from the plan.
    apron = box(-231, 159.5, -130, 199).difference(join([landscape, drive, shape(63789)]))
    from gymnasium import PAVING

    ground_keep.append(apron)
    apron = apron.difference(PAVING)
    m.skin(apron, 0.176, "cdc6b5", 0.021)
    for x in np.arange(-229, -130, 4.36):
        m.skin(rect(x, 182, 0.179, 27).intersection(apron), 0.186, "ac9b89")
    for y in [169.1, 175.87, 185.6, 191.1]:
        m.skin(rect(-178, y, 98, 0.19).intersection(apron), 0.189, "ac9986")
    # Street furniture at the corner visible in the 2026 shop photo.
    g, w = roads[7]
    t = g.project(Point(-381, 519))

    def frame_at(t):
        p = g.interpolate(t)
        q = g.interpolate(t + 0.39)
        return m.frame(p.x, p.y, atan2(q.y - p.y, q.x - p.x))

    B = frame_at(t)
    for j in range(-4, 5):
        B(0, j * 0.93, 0.045, 3.77, 0.45, 0.024, chalk)
    for j in range(9):
        B = frame_at(t - 3.25 - j * 2.9)
        B(0, -4.94, 0.155, 0.38, 0.38, 0.086, "343a37")
        for k in range(5):
            B(
                0,
                -4.94,
                0.239 + 0.102 * k,
                0.23 - 0.028 * k,
                0.23 - 0.028 * k,
                0.105,
                "c3754e" if k % 2 == 0 else chalk,
            )
