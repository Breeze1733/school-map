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
                    m.beam(roof(x, 0), roof(x, y0), 0.061, 0.065, "747672", 5)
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
