"""Bridge stations in the engineering sheet's local metre grid.
South edges 61947–50. The north approach supersedes the folded stairs in
58462–83. See study/references.md for image dates and estimated levels.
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


# Chainage increases towards the dormitories. Anchor the new centreline
# at the median, the gap north of the tennis fence and the basketball courts.
south_end, south_foot = 119.78, 139.78
north_start, north_end = -16.2, 114.8
north_foot = north_end + 18.0
north_width = 4.2
north_top = 6.08


def northXY(s, t):
    f = min(1, max(0, (34 - s) / (34 - north_start)))
    shift = 7.6 * f * f * (3 - 2 * f)
    slope = -7.6 * 6 * f * (1 - f) / (34 - north_start)
    # True normals through the bend keep both sides the same distance from the axis.
    span = t / hypot(1, slope)
    u, v = s - slope * span, shift - 10.8 + span
    return -166.5 - 0.94095 * u + 0.33854 * v, 504.5 + 0.33854 * u + 0.94095 * v


def bridge_axes():
    return sh.union_all(
        [
            L(south),
            L([northXY(s, 0) for s in np.linspace(north_start, north_foot, 40)]),
            L([northXY(s, t) for s, t in [(110.6, 0), (110.6, 8), (119, 21)]]),
        ]
    )


def southZ(s):
    # Short level thresholds, constant middle grade, eased crest.
    return profile(s, 46, 6.10)


def northZ(s):
    return profile(s - north_start, 54, north_top)


def profile(s, length, top):
    s = max(0, min(length, s))
    a = 6
    rise = (top - 0.20) / (length - a)
    if s < a:
        return 0.20 + rise * s * s / (2 * a)
    if s > length - a:
        return top - rise * (length - s) ** 2 / (2 * a)
    return 0.20 + rise * (s - a / 2)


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


def canopy_z(t):
    # The gym panorama shows an offset clerestory, with the south leaf higher.
    return 4.03 - 0.145 * abs(t) + (0.44 if t < 0 else 0)


def build(southern):
    name = "南天桥" if southern else "北天桥"
    m = Mesh("viaduct/" + name)
    deck = Mesh("deck/" + name)
    xy0, z0, d, w = (southXY, southZ, south_end, 4) if southern else (northXY, northZ, north_end, north_width)
    tags[name] = [*xy0(67, 0), 10.1]
    start = 0 if southern else north_start

    def p(s, t=0, h=0):
        return (*xy0(s, t), z0(s) + h)

    def bar(a, b, i, j, z, h, c, obj=m):
        obj.quad(p(a, i, z), p(a, j, z), p(b, j, h), p(b, i, h), c)

    def wall(a, b, t, z, h, c, obj=m):
        obj.quad(p(a, t, z), p(a, t, h), p(b, t, h), p(b, t, z), c)

    def cross(s, i, j, z, h, c):
        m.quad(p(s, i, z), p(s, j, z), p(s, j, h), p(s, i, h), c)

    def openRail(s, t):
        return not southern and t > 0 and s > north_end - 8.4

    if southern:
        wire = Mesh("net/防护网")
        stations = np.linspace(0, d, 29)
    else:
        stations = sorted([*np.linspace(start, 37.8, 15), *np.linspace(42, 106.4, 16), 110.6, d])
    ground_keep.append(line(L([xy0(s, 0) for s in stations]), w * 2 + 4))
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        bar(a, b, -w, w, 0, 0, "c5c3b9" if southern else "bcb7ae", deck)
        bar(a, b, -w, w, -0.59, -0.59, "858786")
        cross(a, -w, w, -0.59, 0, post)
        # Flush transverse expansion strips and a continuous edge drainage channel.
        if i % 4 == 0 or i == len(stations) - 2:
            bar(a, a + 0.072, -w, w, 0.009, 0.009, "777d7c")
            bar(a + 0.023, a + 0.05, -w, w, 0.013, 0.013, "3e4649")
        for t in [-1, 1]:
            wall(a, b, t * w, -0.59, 0, "d2d2cb")
            outer, inner = (w - 1.13, w - 1.47) if southern else (w - 0.67, w - 1.92)
            depth = 1 if southern else 1.13
            wall(a, b, t * outer, -depth, -0.55, post)
            bar(a, b, t * outer, t * inner, -depth, -depth, "999a95")
            wall(a, b, t * inner, -depth, -0.56, post)
            if not openRail((a + b) / 2, t):
                bar(a, b, t * (w - 0.25), t * w, 0.15, 0.15, white)
                wall(a, b, t * (w - 0.25), 0, 0.15, post)
                wall(a, b, t * w, 0, 0.15, white)
                bar(a, b, t * (w - 0.41), t * (w - 0.25), 0.012, 0.012, "91938f")
                rail(m, p(a, t * (w - 0.16)), p(b, t * (w - 0.16)))
                if i in (0, len(stations) - 2):
                    e = a if not i else b
                    cross(e, t * (w - 0.25), t * w, 0, 0.15, white)
                    for j in range(7):
                        v = e + (0.19 if not i else -0.19) * (j + 1)
                        bar(v, v + 0.036, t * (w - 0.42), t * (w - 0.25), 0.016, 0.016, "535f63")
            if not southern:
                # The white collector runs under the projecting fascia.
                m.beam(p(a, t * 4.06, -0.765), p(b, t * 4.06, -0.765), 0.082, 0.082, white)
                for s in (a, (a + b) / 2):
                    m.beam(p(s, t * 4.06, -0.84), p(s, t * 4.06, -0.56), 0.034, 0.034, steel, 5)
                continue
            if t < 0:
                wall(a, b, 0, 4.01, 4.47, "697c81")
                bar(a, b, -0.12, 0.19, 4.49, 4.49, white)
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
            # Base shoes, cap plates and the dark fascia visible from the road.
            m.beam(p(a, t * 3.31), p(a, t * 3.31, 0.26), 0.225, 0.225, steel, 8)
            m.beam(p(a, t * 3.31, 0.26), p(a, t * 3.31, canopy_z(t * 3.31) - 0.10), 0.148, 0.148, "53636c", 8)
            wall(a, b, t * 4.02, -0.44, -0.25, "465c70")
            wall(a, b, t * 4.04, -0.25, -0.18, "afc0cb")
            m.beam(p(a, t * 3.31, 2.8), p(a, t * 2.46, canopy_z(t * 2.46) - 0.13), 0.071, 0.071, steel, 5)
            wall(a, b, t * 3.33, 3.3, 3.56, steel)
            eave = canopy_z(t * 4.43)
            wall(a, b, t * 4.43, eave - 0.19, eave + 0.016, "c1c9c2")
            for j in range(5):
                u = t * max(0.001, 0.886 * j)
                v = t * 0.886 * (j + 1)

                m.quad(
                    p(a, u, canopy_z(u) - 0.124),
                    p(b, u, canopy_z(u) - 0.124),
                    p(b, v, canopy_z(v) - 0.124),
                    p(a, v, canopy_z(v) - 0.124),
                    "989d9d",
                )
                m.beam(p(a, u, canopy_z(u) - 0.17), p(a, v, canopy_z(v) - 0.17), 0.084, 0.084, "485868", 5)
                m.beam(p(a, u, canopy_z(u) - 0.07), p(b, u, canopy_z(u) - 0.07), 0.071, 0.071, steel, 5)
                for k in range(3):
                    x = a + (b - a) * k / 3
                    y = x + (b - a) / 3
                    m.quad(
                        p(x, u, canopy_z(u)),
                        p(y, u, canopy_z(u)),
                        p(y, v, canopy_z(v)),
                        p(x, v, canopy_z(v)),
                        "315984" if (i + j + k) % 3 else "345e8d",
                    )
                    m.beam(p(x, u, canopy_z(u)), p(x, v, canopy_z(v)), 0.027, 0.027, "a1b9ca", 4)
                m.beam(p(a, u, canopy_z(u)), p(b, u, canopy_z(u)), 0.029, 0.029, "98acb8", 4)
    cross(d, -w, w, -0.59, 0, post)
    # Keep the clearance envelope of the two carriageways free. The crossheads
    # transfer the two longitudinal beams to individual elastomer pads.
    supports = [17, 32, 48, 90, 106, 118.6] if southern else [5, 25, 47.5, 86.5, 104, 113]
    for s in supports:
        x, y, z = p(s)
        a, b = p(s - 0.1), p(s + 0.1)
        angle = atan2(b[1] - a[1], b[0] - a[0])
        B = m.frame(x, y, angle)
        assert drive.distance(Point(x, y)) > 1.6
        if not southern:
            # Two round shafts and a straight crosshead, seen from both carriageways.
            B(0, 0, z - 1.97, 1.42, 8.08, 0.77, "bdbbb2")
            for side in [-1, 1]:
                cx, cy = xy0(s, side * 2.49)
                m.beam((cx, cy, 0), (cx, cy, z - 1.95), 0.56, 0.56, "c0beb3", 14)
                m.beam((cx, cy, 0.01), (cx, cy, 0.23), 0.60, 0.60, "adab9f", 14)
                B(0, side * (w - 1.3), z - 1.21, 0.88, 0.7, 0.11, "45484b")
                # S-bend around the end of the cap and return down the back of the pier.
                if s in (47.5, 86.5):
                    u = s + (0.85 if s > 67 else -0.85)
                    path = [
                        (4.06, -0.765),
                        (4.06, -1.23),
                        (3.1, -1.23),
                        (3.1, -1.91),
                        (2.49, -2.09),
                        (2.49, 0.18 - z),
                    ]
                    m.pipe([p(u, side * t, h) for t, h in path], 0.084, white, 8)
                    for h in (1, 2.55, 3.75):
                        m.beam(p(u, side * 2.49, h - z), p(s, side * 2.49, h - z), 0.045, 0.045, steel, 5)
            continue
        m.skin(rect(x, y, 1.04, 1.52, angle).buffer(0.16), z - 1.45, "b4b3ad", 0.01)
        B(0, 0, 0.01, 1.72, 2.17, 0.36, "9e9f99")
        B(0, 0, z - 1.76, 1.32, 6.65, 0.56, "bdbeb7")
        for side in [-1, 1]:
            B(0, side * (w - 1.3), z - 1.21, 0.82, 0.65, 0.23, "424b50")
            m.beam(p(s, side * 0.65, -2.15), p(s, side * 2.38, -1.55), 0.33, 0.25, "b4b3ad", 6)
    # Close the triangular daylight gaps below the toe of each ramp.
    for e, sign in [(start, 1)]:
        for k in (-1, 1):
            for j in range(4):
                a, b = e + sign * j * 3.5, e + sign * (j + 1) * 3.5
                u, v = p(a, k * (w - 0.27), -0.38), p(b, k * (w - 0.27), -0.38)
                m.quad((*u[:2], 0.01), (*v[:2], 0.01), v, u, "aba9a1")
        cross(e + 14 * sign, -w + 0.27, w - 0.27, -z0(e + 14 * sign), -0.38, "a7a59d")
    if southern:
        for s in (0, d):
            for t in (-3.31, 3.31):
                if s:
                    m.beam(p(s, t), p(s, t, canopy_z(t) - 0.1), 0.148, 0.148, "53636c", 8)
            for t in [-1, 1]:
                for j in range(5):
                    u, v = t * max(0.001, 0.886 * j), t * 0.886 * (j + 1)
                    m.quad(
                        p(s, u, canopy_z(u)),
                        p(s, v, canopy_z(v)),
                        p(s, v, canopy_z(v) - 0.18),
                        p(s, u, canopy_z(u) - 0.18),
                        steel,
                    )
        staircase(m, deck, southXY, south_end, south_foot, 4, 6.1)
        return
    # Later aerial imagery shows the dark straight roof over the centre span only.
    for i in range(16):
        # Keep the last post outside the full width of the canteen turn.
        bay = (106.4 - 37.8) / 16
        a = 37.8 + i * bay
        b = a + bay
        for t in [-1, 1]:
            for s in [a, b] if i == 15 else [a]:
                m.beam(p(s, t * 3.72), p(s, t * 3.72, 3.76), 0.13, 0.13, "b1b9b9", 6)
                m.beam(p(s, t * 3.72, 2.76), p(s, t * 1.82, 3.84), 0.072, 0.072, steel, 6)
                m.beam(p(s, t * 4.67, 3.52), p(s, 0, 3.93), 0.109, 0.109, white, 5)
            for j in range(4):
                u = t * 1.166 * j
                v = u + t * 1.166
                z = 4.03 - 0.102 * j
                m.quad(p(a, u, z), p(a, v, z - 0.102), p(b, v, z - 0.102), p(b, u, z), "3a5266")
                m.beam(p(a, u, z), p(b, u, z), 0.025, 0.025, "718294", 4)
            wall(a, b, t * 4.66, 3.44, 3.65, white)
            bar(a, b, t * 3.99, t * 4.66, 3.7, 3.7, white)
            wall(a, b, t * 3.72, 3.47, 3.73, steel)
    staircase(m, deck, northXY, north_end, north_foot, north_width, north_top)
    canteen_link(m, deck)


def flight(m, deck, at, s0, s1, z0, z1, n, w):
    # Recess the wheel channel between low kerbs. Handrails on its edges
    # used to cut across the turning space at the entrance to the canteen.
    def strip(obj, a, b, l, r, h, k, c):
        obj.quad(at(a, l, h), at(a, r, h), at(b, r, k), at(b, l, k), c)

    rise, step = (z0 - z1) / n, (s1 - s0) / n
    ground_keep.append(line(L([at(s0, 0, 0)[:2], at(s1, 0, 0)[:2]]), 2 * w + 2))
    strip(deck, s0, s1, -0.44, 0.44, z0, z1, "96988f")
    strip(m, s0, s1, -w, w, z0 - 0.49, z1 - 0.49, "9b9890")
    for side in (-1, 1):
        l, r = side * 0.44, side * w
        for j in range(n):
            a, b = s0 + j * step, s0 + (j + 1) * step
            h = z0 - rise * j
            strip(deck, a, b, l, r, h, h, "c7c1b6" if j % 2 else "c2bcb1")
            strip(m, b, b, l, r, h, h - rise, "948c80")
            for q in (0.036, 0.078):
                strip(m, b - q - 0.022, b - q, l, r, h + 0.008, h + 0.008, "80796e")
            for t in (l, r):
                m.quad(at(a, t, h), at(b, t, h), at(b, t, h - rise - 0.49), at(a, t, h - 0.49), "b2aea4")
            # Thin transverse ribs in the sloping concrete wheel track.
            strip(
                m, a, a + 0.035, side * 0.06, side * 0.37, h + 0.01, h + 0.01 - 0.035 * rise / step, "737871"
            )
        for t in (r - side * 0.13, l + side * 0.064):
            m.beam(at(s0, t, z0 + 0.087), at(s1, t, z1 + 0.087), 0.117, 0.117, "dfddd3", 6)
        t = r - side * 0.14
        rail(m, at(s0, t, z0), at(s1, t, z1), post)
        # The outer stringer hides the stepped slab edge in the side view.
        for t in (r, r - side * 0.21):
            m.quad(
                at(s0, t, z0 - 0.49), at(s1, t, z1 - 0.49), at(s1, t, z1 + 0.2), at(s0, t, z0 + 0.2), "cecac2"
            )
        strip(m, s0, s1, r, r - side * 0.21, z0 + 0.2, z1 + 0.2, white)


def landing(m, deck, left, right, z):
    # Both side edges share their endpoints with the neighbouring segments.
    a, b = left
    c, d = right
    g = P([a, b, d, c])
    assert g.is_valid
    ground_keep.append(g.buffer(1.4))
    m.skin(g, z - 0.023, "b3b0a7", z - 0.49)
    deck.skin(g, z, "c5c3b9")
    for i, j in ((a, b), (c, d)):
        rail(m, (*i, z), (*j, z))
        m.beam((*i, z + 0.07), (*j, z + 0.07), 0.104, 0.104, white, 6)


def staircase(m, deck, axis, start, end, w, top):
    def at(s, t, z):
        return (*axis(s, t), z)

    h = (top + 0.2) / 2
    mid = (start + end) / 2
    a, b = mid - 2.2, mid + 2.2
    flight(m, deck, at, start, a, top, h, 17, w)
    landing(m, deck, (axis(a, -w), axis(b, -w)), (axis(a, w), axis(b, w)), h)
    flight(m, deck, at, b, end, h, 0.2, 17, w)
    for side in (-1, 1):
        t = side * (w - 0.14)
        for s, z, d in [(a, h, 1), (b, h, -1), (end, 0.2, 1)]:
            m.pipe(
                [at(s, t, z + 1.21), at(s + 0.36 * d, t, z + 1.21), at(s + 0.36 * d, t, z + 0.84)],
                0.057,
                post,
            )
        m.beam(at(mid, side * 2, 0), at(mid, side * 2, h - 0.47), 0.44, 0.44, post, 10)
        # Marker bands at the two edges of the rest platform.
        for s in (a + 0.28, b - 0.28):
            m.quad(
                *[
                    at(s + u, side * t, h + 0.009)
                    for u, t in [(-0.12, 0.51), (0.12, 0.51), (0.12, w - 0.26), (-0.12, w - 0.26)]
                ],
                "a29b8c"
            )
    # Close both ends of the landing slab and the stair foot.
    for s, z in [(start, top), (end, 0.2)]:
        m.quad(at(s, -w, z), at(s, w, z), at(s, w, z - 0.49), at(s, -w, z - 0.49), post)


def canteen_link(m, deck):
    def pt(s, t, z):
        return (*northXY(s, t), z)

    def side(u, v, z):
        return pt(110.6 + v, u, z)

    level = 5.37
    landing(
        m,
        deck,
        (northXY(106.4, 4.2), northXY(106.4, 5.45)),
        (northXY(114.8, 4.2), northXY(114.8, 5.45)),
        north_top,
    )
    flight(m, deck, side, 5.45, 7.15, north_top, level, 4, 4.2)

    # Turn around the inside corner. End the landing on the actual facade
    # plane instead of extending a square end beyond the corner of the building.
    def facade(u, v):
        x, y = xy(u, v, -0.435)
        return x - 290.02, y + 564.05

    edges = [
        (northXY(106.4, 7.15), northXY(114.8, 7.15)),
        (northXY(106.4, 12.72), northXY(114.8, 9.3)),
        (northXY(116.95, 18.5), northXY(123.1, 14.74)),
        (facade(19.42, -2.4), facade(13.35, -2.4)),
    ]
    for (a, b), (c, d) in zip(edges, edges[1:]):
        landing(m, deck, (a, c), (b, d), level)
        for f in (0.25, 0.5, 0.75):
            u, v = mix(a, c, f), mix(b, d, f)
            m.beam((*u, level), (*v, level), 0.014, 0.014, "969589", 4)
    for a, b in edges[1:3]:
        for f in (0.2, 0.8):
            p = mix(a, b, f)
            m.beam((*p, 0.02), (*p, level - 0.47), 0.4, 0.4, post, 10)
    # The last few metres meet the recessed glazed bay of the dining hall.
    B = m.frame(-290.02, 564.05, -0.435)
    B(16.385, -2.26, level - 0.35, 6.07, 0.32, 0.35, post)
    B(17.04, -2.42, level, 3.26, 0.36, 0.027, "868e89")
    B(17.04, -2.18, level, 3.0, 0.2, 3.26, "2c4449")
    for u in (-1.44, 0, 1.44):
        B(17.04 + u, -2.33, level, 0.09, 0.14, 3.28, post)
    for z in (level + 0.05, level + 2.56, level + 3.24):
        B(17.04, -2.33, z, 2.99, 0.15, 0.09, post)
    for u in (-0.15, 0.15):
        B(17.04 + u, -2.46, level + 0.85, 0.042, 0.08, 0.67, white)
    B(17.04, -2.56, level + 3.29, 3.38, 1.26, 0.115, steel)

    # The canopy bears on the outside of the walkway. No posts through
    # the turn. The centre of the last bay remains clear up to the doors.
    def roof(t):
        return 9.92 - 0.035 * (t - 3.5)

    for t in [4.68, 8.52, 12.35, 15.32]:
        for s in ([104.1, 115.6] if t <= 8.52 else [104.1]):
            m.beam(pt(s, t, 0.02), pt(s, t, roof(t) - 0.13), 0.133, 0.133, steel, 8)
        m.beam(pt(103.4, t, roof(t) - 0.19), pt(115.82, t, roof(t) - 0.19), 0.121, 0.121, steel, 6)
    for s in [104.1, 115.6]:
        m.beam(pt(s, 4.68, roof(4.68) - 0.31), pt(s, 15.45, roof(15.45) - 0.31), 0.125, 0.125, steel, 6)
    m.beam(pt(115.6, 8.52, 7.85), pt(115.6, 11.58, roof(11.58) - 0.31), 0.088, 0.088, steel, 6)
    for j in range(12):
        u = 103.4 + j * 1.035
        v = u + 1.035
        for dz, c in [(0, "394f56"), (-0.117, "9ba59f")]:
            m.quad(*[pt(s, t, roof(t) + dz) for s, t in [(u, 3.5), (v, 3.5), (v, 15.6), (u, 15.6)]], c)
        m.beam(pt(u, 3.5, roof(3.5)), pt(u, 15.6, roof(15.6)), 0.032, 0.032, "6e8487", 5)
    corners = [(103.4, 3.5), (115.82, 3.5), (115.82, 15.6), (103.4, 15.6)]
    for (s, t), (u, v) in zip(corners, corners[1:] + corners[:1]):
        m.quad(
            pt(s, t, roof(t)), pt(s, t, roof(t) - 0.28), pt(u, v, roof(v) - 0.28), pt(u, v, roof(v)), "c3c8c0"
        )


def bridges():
    for southern in (True, False):
        build(southern)
    from bridgeheads import approaches

    approaches()
    for key, xy0, s in [
        ("南天桥体育馆口", southXY, 0),
        ("南天桥生活区口", southXY, 139.78),
        ("北天桥网球场口", northXY, north_start),
        ("北天桥二饭口", northXY, north_foot),
    ]:
        tags[key] = [*xy0(s, 0), 1.8]
    tags["北天桥梯道"] = [*northXY(123.8, 0), 4.55]
    tags["北天桥二饭连廊"] = [*northXY(115, 14), 6.8]
    tags["南天桥桥下"] = [-302, 149, 1]
    tags["北天桥桥下"] = [-224, 514, 1]
