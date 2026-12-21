"""Continuous campus in metres, XY east/north, Z up. No scenery outside the data layers."""

from terrain import *
from shapely.affinity import scale

r = random.Random(933)
chalk = "ebe8dc"
glass = "345969"
oxide = "ae5337"
steel = "779299"
sand = "ddd6c9"
tile = "b96341"


def mark(label, x, y, h):
    tags[label] = [round(x, 2), round(y, 2), round(h, 2)]


def source_road():
    from bridges import south, northXY

    bridgeAxes = sh.union_all([L(south), L([northXY(0, 0), northXY(122, 0)])])
    m = Mesh("street")
    # Surface layering at the city boundary. No vertical skirt or slab.
    m.skin(rim.difference(water), -0.058, "cbc8b8")
    m.skin(landscape, 0.012, "7ca760")
    m.skin(water, -0.181, "318697")
    m.skin(water.buffer(0.44).difference(water), 0.17, "c6bbb0", -0.23, "9b9485")
    m.skin(border.difference(drive), 0.13, "c4c0af", -0.11)
    m.skin(drive.buffer(0.22).difference(drive), 0.153, chalk, 0.116)
    m.skin(drive, -0.012, "646e73")
    m.skin(line(promenade, 5.27), 0.134, "b3886b", -0.09)
    for side in (-2.4, 2.4):
        m.skin(line(promenade.offset_curve(side), 0.19), 0.161, sand)
    for i, (g, w) in enumerate(roads):
        if i == 33:
            m.skin(line(substring(g, 7, g.length), w), 0.003, "c6c1b3")
            continue
        if w < 7.4 or w == 35:
            continue
        avoid = join(
            [
                s.buffer(t / 2 + 4)
                for j, (s, t) in enumerate(roads)
                if i != j and g.distance(s) < (w + t) * 0.5 + 10
            ]
        )
        if w >= 14:
            d = 2.11 if i == 5 else 1.15
            p = line(g.difference(avoid), 2 * d)
            if i == 3:
                p = p.difference(axial(box(418, -62, 467, 62)))
            m.skin(p, 0.185, sand, -0.04)
            m.skin(p.buffer(-0.23), 0.46, "507633", 0.17)
        for side in (-1, 1):
            m.skin(line(g.offset_curve(side * (w * 0.5 - 0.39)).difference(avoid), 0.134), 0.015, "edead7")
        for q in np.arange(0, g.length - 3, 8):
            a = substring(g, q, min(q + (5.91 if i == 14 else 3.68), g.length))
            if a.intersects(avoid) or (i == 3 and abs(q - 476) < 61):
                continue
            for off in [-w * 0.294, w * 0.294] if w >= 14 else [0]:
                m.skin(line(a.offset_curve(off) if off else a, 0.126), 0.022, "f3ebd9" if off else "edcb78")
        for s in np.arange(10, g.length - 2, 35):
            x, y = g.interpolate(s).coords[0]
            u, v = g.interpolate(s + 1).coords[0]
            B = m.frame(x, y, atan2(v - y, u - x))
            a = w / 2 + 1.36
            lamp = Point(x + (y - v) * a, y + (u - x) * a)
            if drive.contains(lamp) or lamp.distance(bridgeAxes) < 6.8:
                continue
            if i == 14:
                continue
            tone = "d1d5d0" if i >= 6 else "78888f"
            B(0, a, 0.12, 0.19, 0.19, 0.61, "696f6c")
            B(0, a, 0.68, 0.118, 0.118, 5.69, tone)
            for j in range(5):
                t = j * pi / 10
                B(0, a - 0.52 + 0.52 * cos(t), 6.31 + 0.52 * sin(t), 0.123, 0.139, 0.174, tone)
            B(0, a - 0.91, 6.81, 0.102, 1.04, 0.102, tone)
            B(0, a - 1.59, 6.75, 0.35, 0.83, 0.122, "7a8788")
            B(0, a - 1.59, 6.71, 0.27, 0.71, 0.047, "fff4ce")
    for idx, p in [
        (6, (-105, 208)),
        (6, (-105, 298)),
        (6, (-105, 382)),
        (6, (324, -96)),
        (6, (282, -165)),
        (6, (255, -207)),
        (6, (223, 110)),
        (7, (-421, 409)),
        (7, (-406, 287)),
        (9, (-122, 117)),
        (9, (-186, 120)),
    ]:
        g, w = roads[idx]
        t = g.project(Point(p))
        x, y = g.interpolate(t).coords[0]
        u, v = g.interpolate(t + 1).coords[0]
        B = m.frame(x, y, atan2(v - y, u - x))
        for j in range(-4, 5):
            B(0, j * (w - 0.95) / 8, 0.035, 4.3, 0.43, 0.018, "f8f4e7")
        for s in (-1, 1):
            B(s * 3.22, s * 2.24, 0.037, 0.26, 4.35, 0.023, "f8f4e7")


def building(key, g, h, n, kind="faculty", base=0.12, c=None):
    if g.is_empty:
        return
    m = Mesh("block/" + key)
    blocks.append(g)
    x, y = g.centroid.coords[0]
    mark(key, x, y, h)
    c = c or r.choice(["b56641", "aa5339", "b15735", "be6744", "b7603c"])
    dorm = kind == "dorm"
    step = (h - base) / n
    m.skin(g, h, "b6b4ab", base - 0.24, c)
    m.skin(g.buffer(0.32, join_style=2, mitre_limit=2), h + 0.29, "bfbbae", h - 0.12, chalk)
    rim0 = g.difference(g.buffer(-0.31))
    m.skin(rim0, h + 0.86, sand, h + 0.26, "e5e1d5")
    for X, Y, a, w, inside in sides(g):
        if w < 3:
            continue
        if key.startswith("A4 ") and abs(Y - 412.2) < 0.3 and w > 60:
            continue
        if kind == "class" and key in ("A1", "A2", "A3") and X > -24 and abs(sin(a)) > 0.96:
            continue
        B = m.frame(X, Y, a)
        bays = max(1, round(w / (3.36 if dorm else 3.1)))
        d = w / bays
        if w < 6:
            B(0, -0.08, base, 0.91, 0.23, h - base, glass)
            continue
        court = (
            kind == "class"
            and key in ("A1", "A2", "A3")
            and 10 < abs(Y - (167.54 + 88 * (int(key[1]) - 1))) < 13
        )
        gallery = dorm or inside or court
        face = "e2e4df" if inside else "b76b4e" if kind == "class" else c
        for j in range(n):
            z = base + j * step
            B(0, -0.07, z + 0.74, w - 0.54, 0.18, step - 1.52, "3a5863" if j % 3 else glass)
            if not gallery:
                B(0, -0.21, z + 0.66, w - 0.51, 0.49, 0.13, "d7b094" if kind != "class" else chalk)
                B(0, -0.226, z + step - 1.39, w - 0.58, 0.086, 0.081, "7e898a")
            B(0, -0.18, z + 0.06, w + 0.04, 0.41, 0.33, face)
            B(0, -0.23, z + step - 0.56, w + 0.12, 0.53, 0.21, "e4ddca" if gallery else "d38a66")
            if gallery:
                B(0, -0.7, z, w + 0.16, 1.47, 0.218, chalk)
                if j:
                    B(0, -1.34, z + 0.22, w, 0.16, 0.47 if dorm else 0.71, "eee8d8" if dorm else "e8e9df")
                    if dorm:
                        B(0, -1.35, z + 0.914, w, 0.079, 0.065, "515f66")
                    B(0, -1.35, z + 1.17, w, 0.1, 0.089, "6b777b")
            else:
                B(0, -0.167, z + step * 0.68, w - 0.58, 0.16, 0.098, "94a4a2")
        for k in range(bays + 1):
            u = k * d - w / 2
            B(u, -0.18, base, 0.38 if k not in (0, bays) else 0.65, 0.54, h - base, face)
            if gallery:
                B(u, -1.27, base, 0.36 if dorm else 0.46, 0.45, h - base, chalk if not dorm or k % 3 else c)
                if dorm and k % 2 == 1:
                    for j in range(1, n):
                        B(u + 0.61, -0.52, base + 0.51 + j * step, 0.84, 0.63, 0.64, "e5e1cf")
                        B(u + 0.61, -0.846, base + 0.62 + j * step, 0.65, 0.033, 0.38, "789092")
            if k < bays:
                B(u + d / 2, -0.182, base + 0.32, 0.095, 0.145, h - base - 0.61, "9caaa7")
                if not gallery:
                    for f in (0.27, 0.73):
                        B(u + d * f, -0.173, base + 0.7, 0.048, 0.092, h - base - 1.46, "747e80")
                if kind == "class" and not gallery and k % 2 == 0:
                    B(u, -0.51, 0.19, 0.62, 1.16, h - 0.2, "b76b4e")
        if not gallery and w > 18:
            B(0, -1.49, base + step - 0.32, min(9, w * 0.38), 3, 0.33, "ede4d0")
            for s in [-1, 1]:
                B(s * min(3.29, w * 0.15), -2.44, base, 0.22, 0.26, step - 0.33, "cdc8b9")
    if kind == "class":
        from architecture import teaching_roof

        teaching_roof(m, key, h)
        return
    inner = g.buffer(-1.55)
    if not inner.is_empty:
        sh.prepare(inner)
        x0, y0, x1, y1 = g.bounds
        for i, X in enumerate(np.arange(x0 + 3, x1 - 2, 4.1)):
            for j, Y in enumerate(np.arange(y0 + 3, y1 - 1, 3.4)):
                if not inner.contains(box(X - 1.9, Y - 1.4, X + 1.9, Y + 1.4)):
                    continue
                if (i + j * 3) % 17 == 5:
                    m.cuboid(X, Y, h + 0.27, 2.41, 2.25, 1.15, "d3d0c5")
                    for s in (-0.58, 0.58):
                        m.cuboid(X + s, Y, h + 1.42, 0.86, 1.46, 0.08, "616e74")
                elif (
                    not dorm
                    and i % 7 != 0
                    and not (key in ["B" + str(n) for n in range(3, 9)] and j % 4 != 1)
                ):
                    m.cuboid(X, Y, h + 0.44, 4.02, 2.89, 0.17, "435b70")
                    for f in (-1, 0, 1):
                        m.cuboid(X + f, Y, h + 0.61, 0.042, 2.89, 0.042, "99a8b1")
        q = inner.representative_point()
        if inner.contains(box(q.x - 3, q.y - 3, q.x + 3, q.y + 3)):
            m.cuboid(q.x, q.y, h + 0.29, 6.3, 6.23, 2.69, c)
            m.cuboid(q.x, q.y, h + 2.98, 6.8, 6.8, 0.22, chalk)


def precincts():
    for k, j in enumerate((63932, 63933, 63934)):
        building("A" + str(k + 1), shape(j), 24, 6, "class")
    tower = rect(57.47, 448.4, 30.6, 35.22)
    building(
        "A4 教学主楼",
        shape(63831).union(shape(63830)).difference(tower.union(box(-13.7, 429.5, 13.9, 440.5))),
        24.5,
        6,
        "class",
    )
    from architecture import academic, laboratories, dining

    academic()
    from wings import faculties, connectors, housing

    faculties()
    for i, j in enumerate([63797, 63838, 63798, 63839, 63799, 63840], 3):
        sign = 1 if i % 2 else -1
        a, b = (81.3, 98.8) if sign == 1 else (-107.1, -81.5)
        u = [266.74, 266.49, 186.4, 186.2, 106.4, 106.2][i - 3]
        bridge = axial(box(u - 1.93, a, u + 1.93, b))
        if i >= 5:
            u = 210 if i < 7 else 130
            bridge = bridge.union(
                axial(box(u, min(36 * sign, 71 * sign), u + 13.7, max(36 * sign, 71 * sign)))
            )
        g = shape(j)
        key = "B" + str(i)
        building(key, g.difference(bridge), 21.28, 5, c=["b7603c", "ae5339", "b56b45"][i % 3])
        connectors(layers3["block/" + key], g.intersection(bridge))
    laboratories()
    from south import medical, add_frames

    medical(building)
    add_frames()
    for k, (j, t) in enumerate(
        [
            (63895, 63897),
            (63898, 0),
            (63891, 63894),
            (63890, 0),
            (63886, 63889),
            (63880, 63882),
            (63883, 63885),
            (63879, 0),
            (63924, 0),
            (63876, 63878),
            (63875, 0),
            (63869, 0),
            (63868, 0),
            (63867, 0),
            (63866, 0),
            (63870, 63872),
            (63873, 0),
        ]
    ):
        housing(k + 1, chain(j, t) if t else shape(j))
    for k, j in enumerate([63745, 63748, 63747, 63746, 63749]):
        key = "D" + str(k + 1) + " 教师宿舍"
        g = shape(j)
        building(key, g, 34.7, 11, "dorm")
        m = layers3["block/" + key]
        X, Y, U, V = g.bounds
        m.cuboid(U - 1.91, V - 9.24, 0.19, 7.15, 14.48, 35.01, "dadcd5")
        for i in [-1, 1]:
            m.cuboid(U + 1.74, V - 9.24 + i * 5.31, 0.2, 0.18, 1.46, 34.41, "345969")
            for j in range(11):
                m.cuboid(U + 1.86, V - 9.24 + i * 5.31, 0.21 + j * 3.14, 0.16, 1.54, 0.39, "c1c9c8")
                m.cuboid(U + 1.87, V - 9.24 + i * 5.31, 2.31 + j * 3.14, 0.14, 1.49, 0.067, "8e9da0")
            m.cuboid(U + 1.72, V - 9.24 + i * 6.73, 0.14, 0.34, 0.83, 34.91, "c9ceca")
            m.cuboid(U + 1.76, V - 9.24 + i * 0.51, 0.2, 0.16, 0.078, 34.63, "9b9d94")
        # Red stair overrun beside the pale spine, visible behind the gym in the school photograph.
        m.cuboid(U - 7.41, V - 6.89, 34.91, 5.39, 7.42, 3.18, "b8623d")
        m.cuboid(U - 7.41, V - 6.89, 38.09, 5.62, 7.62, 0.22, chalk)
        for side in (-1, 1):
            m.cuboid(U - 7.5, V - 6.89 + 3.73 * side, 35.77, 1.32, 0.13, 1.51, glass)
        m.cuboid(U - 2.18, V - 9.24, 35.18, 7.65, 14.77, 0.36, chalk)
        for j in range(1, 11):
            m.cuboid(U + 1.678, V - 9.24, 0.21 + 3.14 * j, 0.035, 9.04, 0.033, "afb6b5")
    for k, j, n in [
        ("交流中心 · 大学城中心酒店", 63751, 8),
        ("医保中心", 63943, 7),
        ("第二冷站", 63925, 6),
        ("学生服务中心", 63864, 2),
        ("生活区商铺", 63865, 2),
        ("生活区配楼", 63929, 4),
        ("西门服务楼", 63750, 2),
    ]:
        if j == 63751:
            from streetphotos import hotel

            hotel(k, shape(j))
        else:
            building(k, shape(j), 25.2 if j == 63943 else n * 3.91, n)
    dining()
    from streetphotos import canteen

    canteen()
    from frontages import graduate, classrooms, labs

    labs()
    # Align the change of level with each courtyard, including the mirrored east wing.
    for j, (site, side) in enumerate([(22335, "西"), (22337, "中"), (22336, "东")]):
        edge = [
            [(120, 766.6), (182, 766.6), (237, 805)],
            [(230, 753), (308, 808), (334, 808)],
            [(334, 808), (360, 808), (438, 753)],
        ][j]
        below = P(edge + [(455, 690), (110, 690)])
        graduate(
            f"E{j + 1} 研究生宿舍{side}栋", shape(site), below, 40 if j == 0 else 44.4, 11 if j == 0 else 12
        )
    classrooms()
    from districts import works, public_fronts, locations

    public_fronts()
    works()
    locations()
    from village import renhouli

    renhouli()
    building("游泳场配楼", chain(63752, 63757), 8, 2)


def core():
    m = Mesh("block/图书馆")
    blocks.append(chain(63843, 63847))
    mark("图书馆", -70, 39, 41)
    for a, b, d, D, h, n in [(108.9, 194.6, 67.3, 92.4, 28.4, 5), (124.9, 164.1, 101.6, 125.6, 38.9, 9)]:

        def ring(x, y):
            return arc(0, 0, x, y, radians(a), radians(b), 132)

        back = n == 9
        if back:
            from field_details import library_back

            library_back(m, a, b, D, h)
        z = 1 if back else 5.88
        m.skin(ring(d + 0.54, D - 0.41), h, "948c84", z, "233d49")
        H = (h - z) / n
        for j in range(n):
            e = z + j * H
            for X, Y in [(d, d + 0.94), (D - 0.93, D)]:
                m.skin(ring(X, Y), e + 1.12, "a76040", e)
                m.skin(ring(X, Y), e + H, "b57452", e + H - 0.54)
        for angle in np.linspace(a, b, 1 + round((b - a) * pi / 180 * d / (2.06 if back else 1.77))):
            B = m.frame(0, 0, radians(angle))
            B(d + 0.31, 0, z, 0.76, 0.84 if not back else 0.4, h - z, "b97050")
            B(D - 0.34, 0, z, 0.83, 0.32, h - z, tile)
            B(d + 0.31, 0.91, z, 0.34, 0.116, h - z, "bd977b")
            if not back:
                for j in range(n):
                    B(d + 0.23, 0.89, z + 1.91 + j * H, 0.24, 1.08, 0.093, "9ea7a4")
                    B(d + 0.23, 0.89, z + 3.34 + j * H, 0.24, 1.08, 0.081, "8b908c")
            if int(round(angle * 10)) % 5 < 2 and not back:
                x, y = xy(d + 1, 0, radians(angle))
                m.beam((x, y, 0), (x, y, 6.04), 0.48, 0.48, chalk, 14)
        for t in [a, b]:
            B = m.frame(0, 0, radians(t))
            B((d + D) * 0.5, 0, z, D - d, 1.25, h - z, oxide)
            for j in range(n):
                B((d + D) * 0.5, 0, z + j * H + 1.07, D - d - 3, 1.34, H - 1.72, glass)
        m.skin(ring(d - 0.6, D + 0.9), h + 0.52, chalk, h)
        m.skin(ring(d + 4, D - 1), h + 0.85, "3e5769", h + 0.54)
        for angle in np.arange(a, b, 1.4):
            m.frame(0, 0, radians(angle))((d + D + 3) / 2, 0, h + 0.84, D - d - 5, 0.051, 0.04, steel)
        if not back:
            for ang in np.linspace(a, b, 18):
                B = m.frame(0, 0, radians(ang))
                x, y = xy(d + 1, 0, radians(ang))
                m.beam((x, y, h), (x, y, h + 5.51), 0.36, 0.36, chalk, 14)
                B(d + 4.2, 0, h + 4.93, 10, 0.29, 0.46, chalk)
            m.skin(ring(d - 1, d + 9.8), h + 5.87, "dbcfc1", h + 5.32, tile)
            # Large, deeply framed opening on the upper right of the concave wall.
            F = m.frame(0, 0, radians(117.45))
            F(66.57, 0, 21.94, 0.61, 5.69, 5.91, "1f353d")
            for s in (-1, 1):
                F(66.33, s * 3.11, 21.53, 1.26, 0.62, 6.98, "b97050")
                F(66.42, 0, 24.78 + s * 3.18, 1.22, 6.62, 0.66, "b97050")
                F(66.18, s * 1.01, 22.07, 0.15, 0.085, 5.57, steel)
            F(66.16, 0, 23.13, 0.17, 5.83, 0.12, steel)
            for t in [111, 183]:
                m.frame(0, 0, radians(t))(70, 0, 1.68, 7.9, 6.1, 32, "a86645")
    B = m.frame(0, 0, A)
    B(-68.04, 0, 4.86, 4.32, 24.6, 9.37, "294659")
    for t in np.arange(-11.6, 12, 1.32):
        B(-65.82, t, 5, 0.18, 0.14, 9.23, steel)
    B(-64.4, 0, 14.1, 11.61, 26, 0.96, "99553c")
    for t in [-9, -3, 3, 9]:
        x, y = xy(-61, t, A)
        m.beam((x, y, 3.72), (x, y, 14.22), 0.53, 0.53, chalk, 20)
        m.beam((x, y, 3.7), (x, y, 4.08), 0.67, 0.64, "b2aba1", 16)
    for sign in [-1, 1]:

        def stair(u, z):
            return (*xy(-u, sign * 10.95, A), z)

        for a, b, h in [(53.95, 58.99, 1.99), (60.68, 65.72, 4.13)]:
            for q in np.linspace(0, 1, 8):
                t = a + (b - a) * q
                m.beam(stair(t, h + 2.13 * q), stair(t, h + 2.13 * q + 0.98), 0.046, 0.046, "959b9a")
            for z in (0.38, 0.72, 1.0):
                m.pipe([stair(a, h + z), stair(b, h + 2.13 + z)], 0.048, "949998")
        B(-59.84, sign * 10.95, 5.1, 1.86, 0.084, 0.081, "949998")
        B(-64.8, sign * 12.25, 2, 2.96, 0.86, 12.31, "ad6447")
    for k in range(28):
        s = 54.1 + k * 0.36 + (1.69 if k >= 14 else 0)
        B(-s, 0, 0.9, 0.365, 22, 1.01 + 0.154 * k, "d9d4c4")
        B(-s + 0.164, 0, 1.88 + 0.154 * k, 0.076, 22, 0.045, "9c9181")
    B(-59.84, 0, 0.8, 1.82, 22, 3.12, "d5d2c8")
    B(-68.47, 0, 1.2, 5.77, 22, 4.88, sand)
    for t in (-8.9, 8.9):
        B(-97, t, 0, 16, 10, 35.79, tile)
    m = Mesh("block/音乐厅")
    mark("音乐厅", -120, -6, 16)

    def oval(z, q=0):
        return translate(
            rotate(scale(disk(0, 0, 1, 45), 23 + 0.167 * z + q, 15 + 0.167 * z + q), 27), -120, -6
        )

    blocks.append(oval(0))
    from field_details import concert, auditorium

    concert(m)
    m = Mesh("block/学术大讲堂")
    g = chain(63801, 63807)
    blocks.append(g)
    mark("学术大讲堂", 77, 70, 22)
    m.skin(g.buffer(3.2), 0.29, "d3ccc2", -0.32)
    m.skin(g, 16.65, "b96a48", 0.24)
    m.skin(g.buffer(0.22), 7.6, "274651", 2.33)
    for k in range(6):
        m.skin(g.buffer(0.37), 2.6 + k * 0.91, steel, 2.53 + k * 0.91)
    for k in range(9):
        m.skin(g.buffer(0.062), 8.22 + k * 0.94, "98543c", 8.19 + k * 0.94)
    q = g.intersection(box(24, 40, 83, 99))
    m.skin(q, 20.4, "455d6b", 16.54, oxide)
    for k in range(16):
        m.skin(q.intersection(box(25 + 3.55 * k, 40, 25.1 + 3.55 * k, 99)), 20.5, steel)
    m.cuboid(94, 75, 16.6, 21, 31, 3, "945039")
    auditorium(m)


def recreation():
    m = Mesh("block/体育馆")
    g = shape(63789)
    blocks.append(g)
    mark("体育馆", -194, 243, 31)
    m.skin(g.buffer(3), 0.3, sand, -0.02)
    m.skin(g.buffer(-2), 13.64, "7b7974", 0.24, "314c52")
    for x, y, a, w, _ in sides(g):
        if w < 5:
            continue
        B = m.frame(x, y, a)
        for j in range(round(w / 4.32) + 1):
            B(j * w / round(w / 4.32) - w / 2, 0.21, 0, 0.73, 1.85, 14.17, chalk)
        for z in (5.99, 12):
            B(0, 0.3, z, w, 2.91, 0.64, chalk)
    for k in range(4):

        def ray(u, v):
            a, b = [(u, -1), (1, u), (-u, 1), (-1, -u)][k]
            return (
                -193.55 + a * (39.81 - 4.17 * u * u) * v,
                243.46 + b * (55.8 - 6.4 * u * u) * v,
                30.21 - 17.42 * v**0.73 + 3.24 * v * u * u,
            )

        for i in range(32):
            u = i / 16 - 1
            for j in range(12):
                v = j / 12
                m.quad(
                    ray(u, v),
                    ray(u + 1 / 16, v),
                    ray(u + 1 / 16, v + 1 / 12),
                    ray(u, v + 1 / 12),
                    "ebeee8" if i % 2 else "e3e4e1",
                )
            m.pipe([ray(u, j / 12) for j in range(13)], 0.44 if i == 0 else 0.056, steel)
            m.beam(ray(u, 1), ray(u + 1 / 16, 1), 0.51, 0.51, chalk)
        a, b, h = ray(-1, 1)
        m.beam((a + (a + 193) * 0.15, b + (b - 243) * 0.12, 0.3), (a, b, h), 1, 0.69, chalk)
    m.skin(disk(-193.55, 243.46, 5.6), 31, chalk, 28.63, glass)
    for x, y, a, key in [(-218.6, -91.7, 0.21, "南区田径场"), (-348.1, 401.26, -0.132, "生活区田径场")]:
        m = Mesh("sport/" + key)
        B = m.frame(x, y, a)
        mark(key, x, y, 1)

        def oval(d):
            return translate(
                rotate(L([(0, -42.2), (0, 42.2)]).buffer(d, quad_segs=35), a, use_radians=True), x, y
            )

        ground_keep.append(oval(51))
        m.skin(oval(50.52), 0.15, "4f9787")
        m.skin(oval(48), 0.19, "b45643", -0.04)
        m.skin(oval(36.5), 0.213, "659556")
        for i in range(9):
            d = 36.5 + i * 1.22
            m.skin(oval(d + 0.089).difference(oval(d)), 0.218, "fcf0d5")
        for i in range(14):
            B(0, 7.5 * i - 48.75, 0.218, 68, 7.5, 0.014, "6c9a58" if i % 2 else "76a35d")
        m.skin(disk(x, y, 9.22).difference(disk(x, y, 9.06)), 0.27, chalk)
        B(0, 0, 0.249, 68, 0.16, 0.02, chalk)
        for s in [-1, 1]:
            B(34 * s, 0, 0.25, 0.16, 105, 0.02, chalk)
            B(0, s * 52.5, 0.25, 68, 0.16, 0.02, chalk)
            for w, h in [(40.32, 16.5), (18.32, 5.5)]:
                B(0, s * (52.5 - h), 0.25, w, 0.16, 0.02, chalk)
                for t in [-1, 1]:
                    B(t * w / 2, s * (52.5 - h / 2), 0.25, 0.16, h, 0.02, chalk)
            for t in (-1, 1):
                B(t * 3.68, s * 52.5, 0.25, 0.12, 0.12, 2.45, chalk)
            B(0, s * 52.5, 2.67, 7.5, 0.12, 0.12, chalk)
        if y < 0:
            blocks.append(shape(63790))
            for j in range(17):
                B(-50 - j * 0.84, 0, 0.1, 0.86, 88, 3.2 + j * 0.51, "949da3")
                for k in range(8):
                    B(-50 - j * 0.84, -38.5 + 11 * k, 3.3 + j * 0.51, 0.5, 10, 0.3, "547f9d")

            def point(u, v, z):
                dx, dy = xy(u, v, a)
                return (x + dx, y + dy, z)

            B(-60.5, 0, 18.7, 24, 88, 0.55, chalk)
            for i in range(12):
                v = -43.5 + i * 87 / 11
                B(-66, v, 0, 0.4, 0.44, 25.53, "b9c2bf")
                for j in (-72, -49):
                    m.beam(point(-66, v, 25.5), point(j, v, 19.1), 0.145, 0.145, chalk, 6)
                B(-60.5, v, 18.3, 24, 0.21, 0.41, steel)
            for sign in [-1, 1]:
                for j in range(11):
                    B(-50 - j * 0.85, sign * 54, 0.14, 0.87, 18.6, 2.7 + j * 0.48, "b26c53")
                    B(-50 - j * 0.85, sign * 54, 2.84 + j * 0.48, 0.62, 17.7, 0.18, "ddd9cc")
    from field_details import sports_edges, east_crossing

    sports_edges()
    east_crossing()
    from field_details import north_approach

    north_approach()
    from streetphotos import gym_front

    gym_front()
    from sports import courts

    courts()


def walks():
    m = Mesh("paths")
    B = m.frame(0, 0, A)
    mark("中心广场", 0, 0, 2)
    mark("月湖", -36, -112, 0.3)
    mark("南门", *xy(357, 0, A), 4)
    mark("韵湖", 37, 209, 0.3)
    m.skin(disk(0, 0, 55.85, 96), 1.94, "ccc8be", -0.28)
    m.skin(arc(0, 0, 55.6, 67, radians(97), radians(223), 147), 1.93, "d6cec1", -0.08)
    for i, (a, b, c) in enumerate(
        [
            (0, 12, "7a9b4d"),
            (12, 14.1, "cc9276"),
            (14.1, 25.65, "ddd7c9"),
            (25.65, 27.74, "c7896b"),
            (27.74, 37.3, "8d9592"),
            (37.3, 39.18, "c4896a"),
            (39.18, 46.4, "a2a49b"),
        ]
    ):
        m.skin(disk(0, 0, b, 80).difference(disk(0, 0, a, 80)), 1.962, c)
    for i in range(40):
        C = m.frame(0, 0, A + i * tau / 40)
        C(30, 0, 1.965, 32, 0.46 if i % 2 == 0 else 0.13, 0.008, "cfbeaa")
    for j in range(3):
        B(22.7, j * 3.4 - 3.4, 1.94, 0.158, 0.158, 20 + 2 * (j == 1), "d3d9d6")
    B(22.7, 0, 1.97, 3.5, 11, 0.36, chalk)
    from square import plaza

    plaza(m, plant)
    for i in range(6):
        s = 55.72 + i * 0.68
        h = 1.977 - i * 0.157
        m.skin(arc(0, 0, s, s + 0.691, A - 0.458, A + 0.458, 125), h, "d9d3c6", 0.86, "978c7c")
        m.skin(arc(0, 0, s + 0.62, s + 0.65, A - 0.458, A + 0.458, 125), h + 0.012, "897e74")
        for j in range(34):
            m.frame(0, 0, A - 0.458 + j * 0.0279)(s + 0.34, 0, h, 0.66, 0.017, 0.008, "9f9687")
    m.skin(arc(0, 0, 59.7, 75.1, A - 0.458, A + 0.458, 125), 1.03, "c8baa7", -0.08)
    for i in range(6):
        B(75.1 + 0.65 * i, 0, 0.02, 0.66, 24, 1.01 - 0.146 * i, "d7cdbd")
        B(75.39 + 0.65 * i, 0, 1.036 - 0.146 * i, 0.055, 24, 0.011, "918d87")
    B(198, 0, -0.09, 239, 62, 0.258, "d8d3c5")
    for i in range(80, 318, 3):
        B(i, 0, 0.173, 0.076, 62, 0.011, "a29e95")
    for bed, curb in [(38209, 38210), (39260, 39261), (38780, 38781)]:
        g = shape(bed)
        m.skin(shape(curb), 0.326, "b9b6ab", 0.164)
        m.skin(g, 0.38, "7ea65a", 0.32)
        m.skin(g.difference(g.buffer(-1.02, join_style=2)), 0.92, "597935", 0.376)
    for lo, hi in [(139, 166), (222, 247)]:
        B((lo + hi) / 2, 0, 0.17, hi - lo, 34, 0.21, "7ea65a")
        for s in (-1, 1):
            B((lo + hi) / 2, 16.44 * s, 0.374, hi - lo, 1.13, 0.62, "597935")
    for s in (-1, 1):
        B(201.5, s * 24, 0.197, 229, 0.25, 0.007, "af9479")
        for k in range(92, 315, 12):
            B(k, s * 27, 0.18, 2.8, 2.8, 0.34, "c9c2b0")
            B(k, s * 27, 0.52, 2.54, 2.54, 0.24, "567a40")
            plant(*xy(k, s * 27, A), 0.72, 4.32 + (k % 5) * 0.34, (k // 12) % 4)
    for i in range(8):
        B(316.7 + 0.59 * i, 0, 0.04, 0.6, 62, 0.13 + 0.113 * (7 - i), "d1caba")
        B(316.96 + 0.59 * i, 0, 0.17 + 0.113 * (7 - i), 0.05, 62, 0.013, "989790")
    for side in (-1, 1):
        m.quad(
            *[
                (*xy(u, side * v, A), z)
                for u, v, z in [(293, 16, 0.19), (293, 31, 0.19), (316.46, 31, 0.961), (316.46, 16, 0.961)]
            ],
            "d7d1c5",
        )
    m.quad(
        *[
            (*xy(u, v, A), z)
            for u, v, z in [(310, -16, 0.38), (310, 16, 0.38), (316.46, 16, 0.961), (316.46, -16, 0.961)]
        ],
        "d7d1c5",
    )
    from entry import entry

    entry(plant)
    from avenue import gateway, plaza_edge, gutters

    gateway(m)
    gutters(m)
    m.skin(box(-15.5, 110, 16.9, 380), 0.22, "ccc8be", -0.24)
    m.skin(box(-104, 109, 212, 125), 0.188, "c6c1b9", -0.06)
    m.skin(box(-13, 53, 14, 111), 0.226, "d1cbbe", -0.15)
    m.skin(box(-14, 370, 15, 411), 0.205, "cec6b3", -0.06)
    plaza_edge(m, plant)
    for y in range(129, 367, 3):
        m.cuboid(0.49, y, 0.224, 32, 0.034, 0.012, "a79e94")
    for x in (-14, -10, -6, 2, 6, 14):
        m.cuboid(x, 246, 0.224, 0.051, 236, 0.011, "aba699")
    for a, b in [(143, 192), (202, 240), (274, 321), (331, 350)]:
        g = box(6.4, a, 13.36, b).buffer(-0.47).buffer(0.47)
        m.skin(g, 0.319, "a59f8c", 0.228)
        m.skin(g.buffer(-0.22), 0.343, "70934a", 0.319)
        for y in np.arange(a + 4, b - 1, 11):
            if min(abs(y - q) for q in (155, 181, 211, 235, 283, 310, 338)) > 4.41:
                plant(10.6, y, 0.34, 4.18, 0)
    for y in range(135, 367, 19):
        if 239 < y < 262:
            continue
        m.pipe(
            [(5.88, y, 0.22), (5.88, y, 4.73), (5.77, y, 5.14), (5.38, y, 5.31), (4.46, y, 5.31)],
            0.058,
            "efefea",
        )
        m.cuboid(4.44, y, 5.21, 0.83, 0.31, 0.114, "d1d2ca")
    for y in range(130, 365, 9):
        x = -13.92
        if any(abs(y - c) < 3 for c in [210, 296]):
            continue
        m.cuboid(x, y, 0.226, 3.66, 4.19, 0.26, "b7b2a1")
        m.cuboid(x, y, 0.48, 3.35, 3.97, 0.51, "537634")
        plant(x, y, 0.99, 5.21 + 0.53 * sin(y), 2 if y % 3 else 3)
        if y % 2 == 0:
            for j in range(4):
                m.cuboid(x + 2.26 + j * 0.158, y, 0.661, 0.14, 2, 0.09, "856248")
            for s in (-1, 1):
                m.cuboid(x + 2.51, y + s * 0.62, 0.21, 0.46, 0.24, 0.47, "586369")
    for g in [L([(14, 255), (37, 255), (37, 244), (71, 244)]), L([(36, 25), (68, 46)])]:
        m.skin(line(g, 6), 0.39, "d9ccb9", -0.39, "988572")
        for s in (-1, 1):
            v = g.offset_curve(s * 2.74)
            m.skin(line(v, 0.46), 1.13, sand, 0.38)
            m.skin(line(v, 0.33), 1.38, "67834c", 1.13)
    from bridges import bridges

    bridges()
    from streetscape import street_detail

    street_detail()


trees = []
cells = defaultdict(list)


def plant(x, y, z, w, k):
    if drive.contains(Point(x, y)) or water.contains(Point(x, y)) or promenade.distance(Point(x, y)) < 3.16:
        return
    i = floor(x / 10)
    j = floor(y / 10)
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            if any(hypot(x - u, y - v) < (0.55 if k == 10 else 0.692) * (w + s) for u, v, s in cells[a, b]):
                return
    cells[i, j].append((x, y, w))
    trees.append([x, y, z, w, k])
    return True


from tree import outer_groups
from canopy import canopy


def forest():
    from planting import plantings, palms, shrubbery

    palms()
    plantings(plant, trees)
    fixed = join(
        [
            *blocks,
            *ground_keep,
            border,
            water,
            axial(box(65, -32, 365, 32)),
            disk(0, 0, 66),
            line(promenade, 7.3),
            box(-18, 111, 18, 415),
            box(-106, 107, 213, 127),
        ]
    )
    # Green slopes visible beyond either railing and belts of trees along the middle ring.
    verge = line(mid, 87).difference(fixed.buffer(0.45))
    m = Mesh("street/林带")
    m.skin(verge, 0.048, "699455")
    grow = landscape.union(verge).difference(fixed.buffer(2))
    for d in (-30, -20, 20, 30):
        v = mid.offset_curve(d)
        for t in np.arange(0, v.length, 6.8):
            q = v.interpolate(t)
            if grow.contains(q):
                plant(q.x, q.y, 0.04, r.uniform(2.91, 5.81), r.randrange(5))
    sh.prepare(grow)
    for i in range(25000):
        x = r.uniform(-690, 520)
        y = r.uniform(-570, 880)
        if sh.contains_xy(grow, x, y):
            plant(x, y, 0.01, r.uniform(2.42, 5.71), r.randrange(5))
    for t in np.arange(0, promenade.length, 6.9):
        p = promenade.interpolate(t)
        if 239 < p.y < 250:
            continue
        if not fixed.contains(Point(p.x + 6, p.y)):
            plant(p.x + 6, p.y, 0, 3.47, 3)
    for i in range(15):
        canopy(i, True)
        m = canopy(i, False)
        for X, Y, Z, w, K in trees:
            variant = (10, 13, 14)[floor(13.51 * X + 27.19 * Y) % 3] if K == 10 else K
            if variant == i:
                m.inst(X, Y, Z, w, r.uniform(-pi, pi), w * r.uniform(0.85, 1.15))
    shrubbery()
    print("Trees", len(trees))
    outer_groups()


if __name__ == "__main__":
    source_road()
    precincts()
    core()
    recreation()
    walks()
    from groundstudy import b11, b2, transit, approach, towers, public_blocks

    b11()
    b2()
    transit()
    approach()
    towers()
    public_blocks()
    from lakeside import lake_details
    lake_details(plant)
    forest()
    from relief import build_relief
    build_relief()
    from closeup import garden, verge

    garden()
    verge()
    print(
        "Intersections",
        [
            (round(g.centroid.x), round(g.centroid.y), round(g.intersection(drive).area))
            for g in blocks
            if g.intersection(drive).area > 1
        ],
    )
    save()
