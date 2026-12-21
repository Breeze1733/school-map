"""Renhouli. Seven heritage outlines from the planning sheet, grouped around lanes."""

from terrain import *


def renhouli():
    tags["仁厚里美育基地"] = [290, 554, 7.7]
    tags["琴湖"] = [175, 524, 0.1]
    stone = "9a998e"
    lintel = "dad2be"
    tile = "555959"
    wood = "5e3c2e"
    village = [shape(i) for i in range(36159, 36166)]
    court = Mesh("shore/仁厚里巷道")
    apron = (
        join(village)
        .buffer(4.8, join_style=2)
        .union(line(L([(260, 540), (271, 545), (287, 538), (304, 532), (319, 533), (334, 541)]), 3.67))
        .difference(water.union(drive))
    )
    court.skin(apron, 0.235, "c6c0ae", -0.1)
    ground_keep.append(apron)
    annexes(court, village)
    for n, g in enumerate(village):
        m = Mesh("block/仁厚里" + str(n + 1))
        blocks.append(g)
        r = g.minimum_rotated_rectangle
        cx, cy = r.centroid.coords[0]
        a = next(a for x, y, a, w, _ in sides(r) if abs(sin(a)) < 0.65 and cos(a) > 0)
        X, Y, U, V = rotate(translate(g, -cx, -cy), -a, use_radians=True, origin=(0, 0)).bounds
        w = (U - X) * 0.97
        d = (V - Y) * 0.96
        B = m.frame(cx, cy, a)

        def pt(u, v, z):
            x, y = xy(u, v, a)
            return x + cx, y + cy, z

        # The two southern portals are labelled on the university photograph.
        if n in (0, 1):
            tags[("雅乐黄公祠", "应麟黄公祠")[n]] = [cx, cy, 8.3 if n == 0 else 6.8]
        tall = n in (0, 3)
        h = 5.48 if tall else 4.4
        B(0, 0, 0.18, w + 0.19, d + 0.23, 0.42, stone)
        B(0, 0, 0.6, w, d, h - 0.6, "85857a")
        for s in (-1, 1):
            B(s * (w / 2 - 0.11), 0, 0.47, 0.28, d + 0.32, h - 0.1, stone)
            B(0, s * d / 2, 0.56, w, 0.22, 0.63, "74736b")
            B(0, s * d / 2, h - 0.22, w, 0.31, 0.23, lintel)
            for u in [-0.34 * w, 0.34 * w]:
                B(u, s * (d / 2 + 0.13), 2.13, w * 0.142, 0.12, 1.39, "333934")
                for k in range(-2, 3):
                    B(u + k * w * 0.026, s * (d / 2 + 0.21), 2.13, 0.042, 0.047, 1.39, wood)
                B(u, s * (d / 2 + 0.154), 2, w * 0.17, 0.28, 0.14, lintel)
        if n == 0:
            B(0, -d / 2 - 0.16, 0.61, w - 0.21, 0.24, 1.86, "92513e")
            B(0, -d / 2 - 0.28, 0.58, 3.1, 0.08, 3.71, "38291f")
            for s in (-1, 1):
                for u in (1.87, 4.91):
                    B(s * u, -d / 2 - 0.61, 0.48, 0.27, 0.27, 4.78, "994432")
                    B(s * u, -d / 2 - 0.61, 0.32, 0.42, 0.42, 0.46, stone)
            B(0, -d / 2 - 0.52, 4.92, w, 1.08, 0.18, wood)
        for j in range(3):
            B(0, -d / 2 - 0.87 + 0.32 * j, 0.21, min(w * 0.8, 4.3), 0.34, 0.13 * (j + 1), lintel)
        B(0, -d / 2 - 0.11, 0.59, 2.14, 0.33, 2.91, "38291f")
        for s in [-1, 1]:
            B(1.13 * s, -d / 2 - 0.26, 0.61, 0.23, 0.32, 3.04, lintel)
            for j in range(5):
                B(s * (0.09 + 0.209 * j), -d / 2 - 0.31, 0.87, 0.15, 0.1, 1.99, wood)
        B(0, -d / 2 - 0.25, 3.51, 2.63, 0.41, 0.33, lintel)
        B(0, -d / 2 - 0.48, 3.52, 1.55, 0.064, 0.27, "48483e")
        for j in range(1 + int(tall)):
            length = d / (1 + int(tall))
            v = -d / 2 + length * (j + 0.5)
            lift = length * 0.224

            def roof(x, y):
                return pt(x, v + y, h + lift - abs(y) * 0.448 + 0.19 * (abs(x) / (w * 0.5)) ** 6)

            for s in (-1, 1):
                y0 = s * (length * 0.5 + 0.48)
                for k in range(20):
                    x = w * (k / 20 - 0.5)
                    m.quad(roof(x, 0), roof(x + w / 20, 0), roof(x + w / 20, y0), roof(x, y0), tile)
                for x in np.arange(-w / 2, w / 2, 0.195):
                    colors = ("928473", "ac967a", "887f70", "a5947c") if n else ("736f66", "81776e")
                    m.beam(roof(x, 0), roof(x, y0), 0.061, 0.065, colors[round(x / 0.195) % len(colors)], 5)
                for x in (-w / 2, w / 2):
                    m.add(
                        [pt(x, v, h - 0.19), roof(x, 0), roof(x, y0), pt(x, v + y0, h - 0.19)],
                        [(0, 1, 2, 3)],
                        stone,
                    )
                    m.beam(roof(x, 0), roof(x, y0), 0.123, 0.146, "b9b5a4")
            m.pipe([roof(u * w, 0) for u in (-0.535, -0.42, 0.42, 0.535)], 0.163, "898983")
            for u in [-0.5, 0.5]:
                B(u * w, v, h + lift, 0.23, 0.38, 0.52, stone)


def annexes(court, village):
    """Newer structures shown in the SCUT annotated aerial of Renhouli."""
    grey = "4c5054"
    wood = "5e3c2e"
    pale = "d6d2c7"
    angle = -0.32

    def local(u, v):
        x, y = xy(u, v, angle)
        return x + 299, y + 556

    # Four tiers of eaves over the open octagonal gathering space.
    x, y = local(0, 0.84)
    m = Mesh("shore/仁厚里八角亭")
    tags["八角亭"] = [x, y, 9.4]
    stage = disk(x, y, 6.28, 2)
    court.skin(stage, 0.32, pale, 0.14)
    ground_keep.append(stage)
    for i in range(8):
        t = angle + i * pi / 4
        X, Y = x + 4.71 * cos(t), y + 4.71 * sin(t)
        m.beam((X, Y, 0.31), (X, Y, 5.9), 0.27, 0.24, pale)
        m.beam((X, Y, 0.31), (X, Y, 0.72), 0.36, 0.32, grey)
        for j in range(4):
            r = 6.72 - j * 1.07
            R = r - 1.48 if j < 3 else 0.14
            z = 5.25 + j * 0.94

            def at(k, radius, height):
                a = angle + k * pi / 4
                return (x + radius * cos(a), y + radius * sin(a), height)

            m.quad(at(i, r, z), at(i + 1, r, z), at(i + 1, R, z + 0.73), at(i, R, z + 0.73), "65686b")
            m.beam(at(i, r, z), at(i, R, z + 0.73), 0.068, 0.068, grey)
            m.beam(at(i, r, z), at(i + 1, r, z), 0.11, 0.11, grey)
            if j < 3:
                m.quad(
                    at(i, R, z + 0.71),
                    at(i + 1, R, z + 0.71),
                    at(i + 1, R, z + 1.2),
                    at(i, R, z + 1.2),
                    "343b3e",
                )
    m.beam((x, y, 8.75), (x, y, 9.49), 0.22, 0.06, grey)

    # The projecting glass upper level and recessed doors face the water.
    x, y = local(-23.2, -9.18)
    lobby = rect(x, y, 10.58, 5.39, angle)
    blocks.append(lobby)
    tags["仁厚里休闲空间"] = [x, y, 7.05]
    m = Mesh("block/仁厚里休闲空间")
    B = m.frame(x, y, angle)
    B(0, 0, 0.24, 10.58, 5.39, 3.08, "97978d")
    B(0, -2.72, 0.26, 5.1, 0.17, 2.86, "294659")
    B(0, -0.41, 3.21, 11.35, 6.34, 0.36, grey)
    B(0, -0.14, 3.54, 10.72, 5.72, 3.04, "314c52")
    B(0, -0.41, 6.56, 11.46, 6.47, 0.45, grey)
    B(0, -0.41, 7.02, 11.11, 6.12, 0.08, "b4b6ad")
    for j in range(-6, 7):
        B(j * 0.87, -3.06, 3.54, 0.091, 0.17, 3.06, grey)
        if abs(j) <= 3:
            B(j * 0.82, -2.83, 0.26, 0.075, 0.1, 2.94, grey)
    B(0, -3.53, 4.49, 11.25, 0.081, 0.091, grey)
    for j in range(-30, 31):
        B(j * 0.184, -3.53, 3.52, 0.034, 0.045, 1.0, grey)

    # Hardscape reaches the actual bank on the west and follows the
    # frontage of the halls on the south, including the widening by the tree.
    plaza = P(
        [
            local(*q)
            for q in [
                (-34, 7),
                (-34, -17),
                (-22, -18),
                (-17, -22),
                (3, -25),
                (24, -24),
                (23, 0),
                (8, 0),
                (-8, -8),
            ]
        ]
    )
    for u, v in [(-33, 2), (-14, 16), (19, -4)]:
        pt = local(u, v)
        plaza = plaza.union(line(L([pt, snap(loop, pt)]), 2.35))
    plaza = plaza.difference(join([water, border, lobby, *village]))
    court.skin(plaza, 0.25, "cdc6b5", 0.012)
    ground_keep.append(plaza)

    tags["书韵香咖啡店"] = [x, y, 5.4]
    B(0, -3.69, 6.42, 11.55, 0.27, 0.84, "ece8e0")
    for u in (-6.8, -2.5, 2.6, 7.1):
        X, Y = local(-23.2 + u, -16.32)
        if not plaza.contains(disk(X, Y, 1.61)):
            continue
        m.beam((X, Y, 0.25), (X, Y, 0.97), 0.08, 0.08, wood)
        m.beam((X, Y, 0.97), (X, Y, 1.06), 0.7, 0.7, "d7cdb8", 18)
        for a in range(4):
            dx, dy = xy(1.14, 0, a * pi / 2 + angle)
            m.cuboid(X + dx, Y + dy, 0.25, 0.46, 0.46, 0.46, wood, angle)
        if u in (-6.8, 2.6):
            m.beam((X, Y, 0.25), (X, Y, 2.67), 0.046, 0.046, wood)
            m.beam((X, Y, 2.5), (X, Y, 2.96), 1.75, 0.07, "c49089", 8)
