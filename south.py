from terrain import *

white = "ebece7"
glass = "294659"
brick = "ad553c"


def medical(building):
    # 63837 is a below-grade outline. Close the 0.1 m hatch slit in the above-grade polygon.
    g = chain(22263, 22265).buffer(0.13, join_style=2).buffer(-0.13, join_style=2)
    g = g.difference(box(55, -429, 60, -414.45))
    key = "B13 医学院楼"
    blocks.append(g)
    tags[key] = [*g.centroid.coords[0], 48.2]
    m = Mesh("block/" + key)
    m.skin(g, 47.72, "978f85", 0.12, brick)
    m.skin(g.difference(g.buffer(-0.34)), 48.2, "b87a5e", 47.7)
    m.skin(g.buffer(3.3).difference(drive), 0.185, "c7c2b7", -0.02)
    for x, y, a, w, _ in sides(g):
        if w < 4:
            continue
        B = m.frame(x, y, a)
        n = max(1, round((w - 2) / 2.27))
        gap = (w - 2) / n
        for i in range(6):
            z = 13.95 + i * 3.85
            for j in range(n):
                u = 1 + (j + 0.5) * gap - w / 2
                B(u, -0.096, z, gap * 0.73, 0.24, 1.94, glass)
                B(u, -0.226, z + 0.94, gap * 0.72, 0.042, 0.079, "87999d")
                B(u, -0.229, z - 0.102, gap * 0.78, 0.37, 0.11, "ba876d")
        for z, h in [(1.4, 9.28), (37.34, 3.29), (41.62, 3.14)]:
            B(0, -0.144, z, w - 2.5, 0.34, h, glass)
            for t in np.linspace(-w * 0.5 + 1.19, w * 0.5 - 1.19, n + 1):
                B(t, -0.41, z, 0.14, 0.21, h, "8e9ba1")
            B(0, -0.4, z + h, w - 0.74, 0.87, 0.28, white)
            if z < 3:
                for t in np.linspace(-w * 0.5 + 1.19, w * 0.5 - 1.19, 1 + ceil(w / 6.7)):
                    B(t, -0.58, 0.22, 0.77, 1.35, 11.66, brick)
                B(0, -0.38, 5.72, w - 0.65, 0.91, 0.48, white)
    for i in range(3):
        z = 36.2 + i * 4.48
        m.cuboid(42, -354.16, z, 49, 2.25, 0.35, white)
    m.cuboid(19, -354.47, 10.96, 19, 1.34, 12.41, glass)
    for i in range(4):
        m.cuboid(10.11 + i * 5.94, -353.56, 11.04, 0.44, 0.67, 12.5, white)
    for j in range(4):
        m.cuboid(19, -353.46, 11.11 + 4.12 * j, 19, 0.69, 0.44, white)
    m.cuboid(70.66, -392, 0.29, 5.51, 19.61, 8.56, glass)
    m.cuboid(73, -392, 8.82, 10.62, 20.49, 0.68, white)
    for t in [-8, -3, 3, 8]:
        m.cuboid(76.43, -392 + t, 0.19, 0.66, 0.66, 8.72, white)
    for j in range(7):
        m.cuboid(78.2 + j * 0.386, -392, 0.12, 0.39, 19.5, 1.12 - 0.15 * j, "c2bdb3")
    for j in range(8):
        m.cuboid(5 + j * 8.35, -365, 47.75, 6.74, 8, 0.39, "425d71")
        m.cuboid(5 + j * 8.35, -406, 47.75, 6.74, 6, 0.39, "425d71")
        m.cuboid(6 + j * 8.35, -363, 48.2, 0.26, 11.33, 0.47, white)
    from field_details import medicine

    medicine(m)
    # Southern edge of B12 steps up from two floors to five. Retain both courtyards.
    g = chain(22268, 22270)
    building("B12", g.difference(box(50, -510, 131, -491.6)), 22.2, 5, c="b06042")
    m = layers3["block/B12"]
    for x, X, n in [(75.5, 84, 2), (84, 108, 3), (108, 131, 4)]:
        wing = g.intersection(box(x, -510, X, -491.6))
        m.skin(wing, 4.44 * n, "aaa799", 0.1, brick)
        for u, v, a, w, _ in sides(wing):
            if w < 5:
                continue
            B = m.frame(u, v, a)
            for j in range(n):
                B(0, -0.14, 4.44 * j + 0.95, w - 1.1, 0.36, 2.59, glass)
                B(0, -0.19, 4.44 * j + 3.65, w, 0.65, 0.21, white)
            for t in np.linspace(-w / 2 + 0.46, w / 2 - 0.46, ceil(w / 2.9) + 1):
                B(t, -0.23, 0.31, 0.35, 0.52, 4.44 * n - 0.32, brick)
        blocks.append(wing)
    for x, y in [(84, -451), (128, -463)]:
        g1 = disk(x, y, 5)
        m.skin(g1.buffer(1.65), 0.25, "d0cbbd", -0.03)
        m.skin(g1, 0.38, "739357", 0.25)
    for x in [71, 133]:
        m.cuboid(x, -428, 22.4, 11, 7, 2.93, brick)
        m.cuboid(x, -428, 25.34, 11.52, 7.57, 0.21, white)


def add_frames():
    for key, u, v, V in [("B1", 399.4, 104, 158), ("B2", 393.04, -188, -91)]:
        m = layers3["block/" + key]
        B = m.frame(0, 0, A)
        for t in np.arange(v, V, 3.64):
            if key == "B2" and (t - v) % 14.55 > 10.8:
                continue
            B(u, t, 5.11, 1.39, 0.46, 16.17, "b56442")
            B(u + 0.26, t, 21.33, 1.78, 0.49, 0.26, "dfccb6")
        B(u - 7, (v + V) / 2, 21.92, 13.7, V - v, 0.17, "d6d9d7")
        for j in np.arange(v, V, 2.28):
            B(u - 7, j, 22.07, 13.77, 0.051, 0.05, "adb4af")
