"""Qin Lake and the Jiagong/Wenyong fork. See study/references.md for controls."""

from terrain import *

stone = "cdc6b5"
cream = "e6e4da"
bridge = L([(197, 584), (197, 565), (202, 565), (202, 561), (206, 561), (206, 546)])
pavilion = (157.9, 545.5)
east_crossing = L([(265, 481), (269.8, 502)])


def yifang():
    """Open four-post pavilion with a concave swept roof and raised hips."""
    x, y = pavilion
    angle = -0.43
    m = Mesh("shore/一方亭")

    def pt(u, v, z):
        dx, dy = xy(u, v, angle)
        return x + dx, y + dy, z

    platform = rect(x, y, 8.3, 7.9, angle)
    Mesh("deck/一方亭").skin(platform, 0.45, stone)
    m.skin(platform, 0.44, "908877", -0.28)
    ground_keep.append(platform.buffer(1))
    for i in range(4):
        side = angle + i * pi / 2
        B = m.frame(x, y, side)
        B(2, 2, 0.45, 0.49, 0.49, 3.77, cream)
        B(2, 2, 0.45, 0.76, 0.76, 0.31, "9b978c")
        B(2, 2, 3.86, 0.78, 0.78, 0.56, cream)
        B(2, 0, 4.11, 0.53, 4.79, 0.4, cream)
        if i != 2:
            r = 3.72 if i == 0 else 3.52
            B(r, 0, 0.76, 0.51, 6.91, 0.15, stone)
            B(r + 0.17, 0, 1.36, 0.2, 6.96, 0.16, cream)
            for j in range(-10, 11):
                B(r + 0.14, j * 0.331, 0.88, 0.1, 0.09, 0.51, cream)
            for j in range(-3, 4):
                B(r, j * 1.08, 0.45, 0.34, 0.26, 0.34, cream)

        def roof(u, t):
            v = 3.7 * t
            h = 4.48 + 2.65 * max(0, 1 - t) ** 2.8 + 0.99 * (abs(u) * t) ** 4
            return pt(*xy(v, v * u, i * pi / 2), h)

        for j in range(32):
            lo, hi = j / 16 - 1, (j + 1) / 16 - 1
            for t in range(10):
                a, c = t / 10, (t + 1) / 10
                m.quad(roof(lo, a), roof(hi, a), roof(hi, c), roof(lo, c), "bc6949" if j % 2 else "d88a60")
            m.beam(roof(lo, 1), roof(hi, 1), 0.11, 0.11, cream)
        m.pipe([roof(1, t / 12) for t in range(14)], 0.118, cream)
    m.beam(pt(0, 0, 7), pt(0, 0, 7.68), 0.31, 0.19, cream, 12)
    tags["一方亭"] = [x, y, 7.68]


def waterside_walks():
    slab = Mesh("deck/湖心岛折桥")
    rail = Mesh("shore/琴湖桥栏")
    deck = bridge.buffer(1.05, cap_style="flat", join_style="mitre")
    slab.skin(deck, 0.62, stone)
    rail.skin(deck, 0.61, "9ca19c", 0.27)
    for s in (-1, 1):
        edge = bridge.offset_curve(s * 0.98, join_style="mitre")
        for z, r in [(0.83, 0.036), (1.21, 0.029), (1.58, 0.057)]:
            rail.pipe([(x, y, z) for x, y in edge.coords], r, cream)
        for a, b in zip(edge.coords, list(edge.coords)[1:]):
            n = ceil(dist(a, b) / 1.48)
            for j in range(n):
                rail.cuboid(*mix(a, b, j / n), 0.62, 0.079, 0.079, 0.96, cream)
    for a, b in zip(bridge.coords, list(bridge.coords)[1:]):
        for j in range(ceil(dist(a, b) / 4)):
            rail.cuboid(*mix(a, b, j / ceil(dist(a, b) / 4)), -0.24, 0.62, 0.62, 0.74, "898a80")

    # Stepped weirs run down towards both pools. The horizontal divisions
    # are from the drainage drawing, vertical rise estimated from the photo.
    for flight in [range(35640, 35654), [*range(35654, 35665), 35564, 35565, 35566]]:
        edges = sorted((L(points(i)) for i in flight), key=lambda g: g.centroid.y)
        for i, (a, b) in enumerate(zip(edges, edges[1:])):
            y, end = a.centroid.y, b.centroid.y
            x, _, X, _ = a.bounds
            for j in range(2):
                k = i * 2 + j
                rise = k if y < 430 else 2 * (len(edges) - 1) - 1 - k
                z = -0.094 + 0.124 * rise
                rail.cuboid(
                    (x + X) / 2,
                    y + (j + 0.5) * (end - y) / 2,
                    -0.24,
                    X - x,
                    (end - y) / 2,
                    z + 0.24,
                    "536360",
                )
                rail.cuboid(
                    (x + X) / 2, y + (j + 0.5) * (end - y) / 2, z, X - x, (end - y) / 2, 0.021, "7c9391"
                )
    rail.skin(box(73.5, 419.3, 91.1, 436.4), 3.055, "536360", -0.21)
    tags["阶梯瀑布"] = [83.1, 425, 3.1]
    tags["湖心岛"] = [208, 524, 4]
    tags["湖心岛折桥"] = [202, 563, 1.58]
    # Lines 40423–31 give the width and bearing of the passage between the two basins.
    strip = line(east_crossing, 6.52)
    rail.skin(strip, 0.31, stone, -0.32)
    for i in range(40425, 40432):
        rail.skin(line(L(points(i)), 0.086), 0.324, "928e82")
    for s in (-3.16, 3.16):
        rail.skin(line(east_crossing.offset_curve(s), 0.19), 0.49, cream, 0.28)
    ground_keep.extend([deck.buffer(1), strip])

    # The aerial view shows narrow ochre paths below the large banyan.
    paths = [
        [(109, 574), (122, 567), (130, 559), (138, 550), (147, 547), (156, 545)],
        [(134, 541), (137, 551), (144, 558), (136, 567)],
        [(206, 546), (210, 537), (207, 524), (204, 516), (212, 508), (210, 503)],
        [(204, 516), (200, 513), (199, 510)],
        [(210, 537), (217, 539), (226, 536)],
        [(212, 508), (216, 509)],
    ]
    walks = join(line(curve(q), 1.47) for q in paths).difference(water)
    rail.skin(walks, 0.233, "bba999", 0.009)
    rail.skin(isle.buffer(-0.56).difference(walks), 0.068, "7ca760", -0.11)
    rail.skin(reed_islet, 0.1, "699455", -0.22)
    ground_keep.append(walks)
    # The western path between the concert hall slope and Moon Lake.
    path_area = line(moon_walk, 9).difference(border).difference(disk(0, 0, 65))
    rail.skin(path_area, 0.193, stone, -0.12)
    ground_keep.append(path_area)


def fork(plant):
    m = Mesh("street/甲工路分流岛")
    island = next(p for p in parts(box(85, 560, 155, 650).difference(drive)) if p.contains(Point(115, 604)))
    m.skin(island.buffer(-0.36), 0.26, "7ca760", 0.13)
    ground_keep.append(island)
    plant(115, 603, 0.26, 4.22, 1)
    m.skin(line(substring(slip, 5, slip.length - 7), 0.12), 0.027, "e5be70")
    for index, point in [(8, (105, 642)), (6, (151, 590)), (6, (89, 565))]:
        l, w = roads[index]
        d = l.project(Point(point))
        p, q = l.interpolate(d), l.interpolate(d + 1)
        B = m.frame(p.x, p.y, atan2(q.y - p.y, q.x - p.x))
        for j in range(-4, 5):
            B(0, j * 0.94, 0.037, 3.77, 0.42, 0.017, "f8f4e7")


def lake_details(plant):
    yifang()
    waterside_walks()
    fork(plant)
    for x, y in [(285, 506), (289, 508), (293, 506), (298, 508)]:
        plant(x, y, 0.1, 2.01, 3)
