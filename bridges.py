"""Bridge stations in the engineering sheet's local metre grid.
LUNKUO 61947–50, 58462–83 and QIAO 58460–58744. Z profiles estimated.
Only top surfaces are sent to deck/ for the two-level walk map.
"""

from terrain import *

white = "e2e5df"
post = "b4b5b0"
blue = "246399"
steel = "566776"
south = [
    (-231.45, 120.79),
    (-247.48, 127.64),
    (-263.36, 134.92),
    (-279.07, 142.66),
    (-294.61, 150.69),
    (-309.83, 159.2),
    (-324.94, 168.06),
    (-339.77, 177.26),
    (-354.36, 186.87),
]


def southXY(s, t):
    # Circular alignment following the nine paired edge midpoints.
    u = 8 * s / 139.78
    i = min(7, int(u))
    f = u - i
    a, b, c, d = [np.array(south[max(0, min(8, j))]) for j in range(i - 1, i + 3)]
    da = c - b if i == 0 else (c - a) * 0.5
    db = c - b if i == 7 else (d - b) * 0.5
    e = 3 * (c - b) - 2 * da - db
    g = 2 * (b - c) + da + db
    x, y = b + f * (da + f * (e + f * g))
    dx, dy = da + f * (2 * e + 3 * f * g)
    return x + t * dy / hypot(dx, dy), y - t * dx / hypot(dx, dy)


def northXY(s, t):
    return -166.5 - 0.94095 * s + 0.33854 * t, 504.5 + 0.33854 * s + 0.94095 * t


def southZ(s):
    return 0.22 + 5.88 * min(1, max(0, min(s, 139.78 - s) / 46)) ** 0.92


def northZ(s):
    return 0.24 + 4.64 * min(1, max(0, s / 23)) + 1.02 * min(1, max(0, (s - 7.9) / 2.5))


def rail(m, a, b, metal=white):
    n = ceil(dist(a, b) / 1.7)

    def pt(t, z):
        x, y, h = mix(a, b, t)
        return x, y, h + z

    for z, r in [(1.21, 0.062), (0.85, 0.028), (0.18, 0.034)]:
        m.beam(pt(0, z), pt(1, z), r, r, metal, 7)
    for i in range(n * 9 + 1):
        r = 0.049 if i % 9 == 0 else 0.014
        m.beam(
            pt(i / (9 * n), 0 if i % 9 == 0 else 0.18),
            pt(i / (9 * n), 1.2 if i % 9 == 0 else 0.85),
            r,
            r,
            metal,
            4,
        )


def build(southern):
    name = "南天桥" if southern else "北天桥"
    m = Mesh("viaduct/" + name)
    deck = Mesh("deck/" + name)
    xy0, z0, d, w = (southXY, southZ, 139.78, 4) if southern else (northXY, northZ, 121.9, 3.6)
    tags[name] = [*xy0(67, 0), 10.1 if southern else 6.2]
    offset = 0 if southern else -0.2

    def p(s, t=0, h=0):
        return (*xy0(s, t + offset), z0(s) + h)

    def bar(a, b, i, j, z, h, c, obj=m):
        obj.quad(p(a, i, z), p(a, j, z), p(b, j, h), p(b, i, h), c)

    def wall(a, b, t, z, h, c, obj=m):
        obj.quad(p(a, t, z), p(a, t, h), p(b, t, h), p(b, t, z), c)

    def cross(s, i, j, z, h, c):
        m.quad(p(s, i, z), p(s, j, z), p(s, j, h), p(s, i, h), c)

    def openRail(s, t):
        return not southern and ((t < 0 and (24.1 < s < 32.5 or s > 113.5)) or (t > 0 and s > 113.5))

    if southern:
        wire = Mesh("net/防护网")
    stations = sorted(
        set(
            list(np.linspace(0, d, 34 if southern else 25))
            + ([] if southern else [7.9, 10.4, 24.1, 32.5, 113.5])
        )
    )
    ground_keep.append(line(L([xy0(s, 0) for s in stations]), w * 2 + 4))
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        bar(a, b, -w, w, 0, 0, "c1bfb5" if southern else "be7770", deck)
        bar(a, b, -w, w, -0.59, -0.59, "858786")
        cross(a, -w, w, -0.59, 0, post)
        for u in np.arange(a, b, 0.46):
            bar(u, min(b, u + 0.013), -w, w, 0.008, 0.008, "9b9b95" if southern else "b16c64")
        for j in range(-9, 10):
            bar(a, b, j * 0.39, j * 0.39 + 0.012, 0.005, 0.005, "93948e" if southern else "b57066")
        for t in [-1, 1]:
            wall(a, b, t * w, -0.59, 0, "d2d2cb")
            wall(a, b, t * (w - 1.13), -1, -0.55, post)
            bar(a, b, t * (w - 1.13), t * (w - 1.47), -1, -1, post)
            wall(a, b, t * (w - 1.47), -1, -0.56, post)
            if not openRail((a + b) / 2, t):
                bar(a, b, t * (w - 0.25), t * w, 0.15, 0.15, white)
                wall(a, b, t * (w - 0.25), 0, 0.15, post)
                rail(m, p(a, t * (w - 0.16)), p(b, t * (w - 0.16)))
            if not southern:
                continue
            u = t * 3.61
            # Fine rectangular mesh on the road span, and cranked uprights.
            if a >= 29 and b < 112:
                wall(a, b, u, 0.12, 2.78, "7194ad", wire)
                wire.quad(
                    p(a, u, 2.78), p(b, u, 2.78), p(b, u - 0.31 * t, 3.18), p(a, u - 0.31 * t, 3.18), "7194ad"
                )
                for s in (a, (a + b) / 2, b):
                    m.pipe([p(s, u), p(s, u, 2.78), p(s, u - 0.31 * t, 3.18)], 0.038, blue)
                m.pipe([p(a, u - 0.31 * t, 3.18), p(b, u - 0.31 * t, 3.18)], 0.031, blue)
            m.beam(p(a, t * 3.31), p(a, t * 3.31, 3.58), 0.223, 0.223, post, 4)
            m.beam(p(a, t * 3.31, 2.8), p(a, t * 2.46, 3.69), 0.071, 0.071, steel, 5)
            wall(a, b, t * 3.33, 3.3, 3.56, steel)
            wall(a, b, t * 4.43, 3.23, 3.39, "476179")
            for j in range(5):
                u = t * 0.886 * j
                v = t * 0.886 * (j + 1)

                def top(x):
                    return 3.984 - 0.031 * x * x

                m.quad(
                    p(a, u, top(u) - 0.124),
                    p(b, u, top(u) - 0.124),
                    p(b, v, top(v) - 0.124),
                    p(a, v, top(v) - 0.124),
                    "989d9d",
                )
                m.beam(p(a, u, top(u) - 0.17), p(a, v, top(v) - 0.17), 0.084, 0.084, "485868", 5)
                m.beam(p(a, u, top(u) - 0.07), p(b, u, top(u) - 0.07), 0.071, 0.071, steel, 5)
                for k in range(3):
                    x = a + (b - a) * k / 3
                    y = x + (b - a) / 3
                    m.quad(
                        p(x, u, top(u)),
                        p(y, u, top(u)),
                        p(y, v, top(v)),
                        p(x, v, top(v)),
                        "315984" if (i + j + k) % 3 else "345e8d",
                    )
                    m.beam(p(x, u, top(u)), p(x, v, top(v)), 0.027, 0.027, "a1b9ca", 4)
                m.beam(p(a, u, top(u)), p(b, u, top(u)), 0.029, 0.029, "98acb8", 4)
    cross(d, -w, w, -0.59, 0, post)
    for s in [13, 30, 48, 85, 103, 121] if southern else [3.6, 11.3, 28.3, 49.5, 83.5, 102.5, 117.7]:
        x, y, z = p(s)
        if z < 1.34:
            continue
        assert drive.distance(Point(x, y)) > 1
        m.beam((x, y, -0.14), (x, y, z - 0.99), 0.796, 0.782, "c2c0b8", 12)
        m.beam((x, y, z - 1.47), (x, y, z - 0.75), 0.82, 1.4, post, 10)
        m.beam(p(s, -3, -1), p(s, 3, -1), 0.39, 0.39, "abaeab", 4)
    if not southern:
        for j in range(6):
            s = 7.9 + 2.5 * j / 6
            x, y = xy0(s + 0.208, -0.2)
            for side in [-1, 1]:
                X, Y = xy0(s + 0.208, -0.2 + side * 1.948)
                deck.cuboid(
                    X, Y, z0(s + 2.5 / 6) - 0.18, 0.42, 3.14, 0.18, "c4b9aa", atan2(0.33854, -0.94095)
                )
    if southern:
        for s in (0, d):
            for t in (-3.31, 3.31):
                if s:
                    m.beam(p(s, t), p(s, t, 3.58), 0.22, 0.22, post, 4)
            for t in [-1, 1]:
                m.quad(p(s, 0, 3.98), p(s, t * 4.43, 3.37), p(s, t * 4.43, 3.17), p(s, 0, 3.78), steel)
        return
    # Later aerial imagery shows the dark straight roof over the centre span only.
    for i in range(16):
        a = 37.4 + i * 4.4375
        b = a + 4.4375
        for t in [-1, 1]:
            for s in [a, b] if i == 15 else [a]:
                m.beam(p(s, t * 3.18), p(s, t * 3.18, 3.76), 0.13, 0.13, "b1b9b9", 6)
                m.beam(p(s, t * 3.18, 2.76), p(s, t * 1.82, 3.84), 0.072, 0.072, steel, 6)
                m.beam(p(s, t * 4.67, 3.52), p(s, 0, 3.93), 0.109, 0.109, white, 5)
            for j in range(4):
                u = t * 1.166 * j
                v = u + t * 1.166
                z = 4.03 - 0.102 * j
                m.quad(p(a, u, z), p(a, v, z - 0.102), p(b, v, z - 0.102), p(b, u, z), "3a5266")
                m.beam(p(a, u, z), p(b, u, z), 0.025, 0.025, "718294", 4)
            wall(a, b, t * 4.66, 3.44, 3.65, white)
            bar(a, b, t * 3.99, t * 4.66, 3.7, 3.7, white)
            wall(a, b, t * 3.21, 3.47, 3.73, steel)
    stairs(m, deck)


def stairs(m, deck):
    def pt(s, t, h):
        return (*northXY(s, t), h)

    def platform(v, h):
        g = P([northXY(*p) for p in v])
        deck.skin(g, h, "bb796e")
        m.skin(g, h - 0.018, "b4aaa2", h - 0.53)
        ground_keep.append(g.buffer(1))

    def flight(a, b, H, h, n=16):
        x, y = northXY(*a)
        X, Y = northXY(*b)
        d = hypot(X - x, Y - y)
        angle = atan2(Y - y, X - x)
        B = m.frame(x, y, angle)
        D = deck.frame(x, y, angle)

        def p(s, t, z):
            u, v = xy(s, t, angle)
            return (u + x, v + y, z)

        ground_keep.append(line(L([(x, y), (X, Y)]), 10))
        for j in range(n):
            z = H + (h - H) * j / n
            for k in [-1, 1]:
                B(d * (j + 0.5) / n, k * 2.285, z - 0.48, d / n + 0.004, 3.83, 0.47, "bab5ab")
                D(d * (j + 0.5) / n, k * 2.285, z - 0.011, d / n + 0.004, 3.83, 0.011, "c5beb3")
                B(d * (j + 0.92) / n, k * 2.285, z, 0.048, 3.83, 0.014, "918982")
        deck.quad(p(0, -0.375, H), p(0, 0.375, H), p(d, 0.375, h), p(d, -0.375, h), "aca99d")
        for t in (-4.14, 4.14, -0.4, 0.4):
            rail(m, p(0, t, H), p(d, t, h))
            m.beam(p(0, t, H - 0.38), p(d, t, h - 0.38), 0.176, 0.176, post, 4)

    for s in (28.3, 117.7):
        flight((s, -3.8), (s, -10.6), 5.9, 3.07)
        m.beam(pt(s, -14, 0), pt(s, -14, 2.71), 0.67, 0.67, post, 10)
    platform([(24.1, -10.6), (32.5, -10.6), (32.5, -15), (24.1, -18.04)], 3.07)
    for s, t in [(24.1, -18.04), (32.5, -15)]:
        rail(m, pt(s, -10.6, 3.07), pt(s, t, 3.07))
    flight((28.3, -16.52), (25.9, -23), 3.07, 0.24)
    platform([(113.5, -10.6), (126, -10.6), (126, -19), (113.5, -19)], 3.07)
    for a, b in [((113.5, -10.6), (113.5, -19)), ((113.5, -19), (126, -19)), ((121.9, -10.6), (126, -10.6))]:
        rail(m, pt(*a, 3.07), pt(*b, 3.07))
    flight((126, -14.8), (132.6, -14.8), 3.07, 0.24)
    platform([(113.5, 3.4), (121.9, 3.4), (121.9, 5.2), (113.5, 5.2)], 5.9)
    flight((117.7, 5.2), (117.7, 7.3), 5.9, 4.88, 6)
    platform([(113.5, 7.3), (121.9, 7.3), (121.9, 12.7), (113.5, 12.7)], 4.88)
    rail(m, pt(121.9, -3.8, 5.9), pt(121.9, 5.2, 5.9))
    rail(m, pt(113.5, 3.4, 5.9), pt(113.5, 5.2, 5.9))
    for s in (113.5, 121.9):
        rail(m, pt(s, 7.3, 4.88), pt(s, 12.7, 4.88))
    # end landing joins the elevated service-building entrance
    m.beam(pt(117.7, 10, 0.06), pt(117.7, 10, 4.52), 0.55, 0.55, post, 10)


def bridges():
    for southSide in (True, False):
        build(southSide)
    for pts in [
        [(-231.45, 120.79), (-212.8, 116.9), (-191.5, 112.7), (-175, 119.8), (-112, 112.1)],
        [(-354.36, 186.87), (-375, 201), (-403, 237)],
        [(-166.5, 504.5), (-149, 487), (-98, 464)],
        [(-198.3, 492.1), (-168, 483), (-112, 475)],
        [(-296, 535), (-316, 542), (-350, 557)],
    ]:
        g = line(curve(pts), 6.7).difference(drive)
        ground_keep.append(g)
        layers3["paths"].skin(g, 0.176, "d1c7b7", -0.04)
