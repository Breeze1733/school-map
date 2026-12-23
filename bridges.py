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
# South roof length from the two aerial outlines. The tiled stair foot
# is above the roadside walk. Its side steps do not span the through path.
south_end, south_foot = 126.0, 139.78
south_base = 0.65
south_steps = (17, 17)
south_channel = 1.05
# Keep the mapped toe fixed. The exposed stair measures roughly 24 m
# against the four adjacent basketball courts in the BV175V8zaE3W cover.
north_start, north_foot = -16.2, 132.8
north_end = north_foot - 24.0
north_width = 4.2
# Aerial BV175V8zaE3W: the paved court edge follows the stairs and path.
court_fence = -5.6
court_row = (134.4, 139.5, 146.6, 152.0, 158.1, 164.6, 170.3, 176.8)
north_top = 6.08
# Two short level breaks seen looking down in BV1AR4y1W75i (00:40).
# Provisional edge counts from the aerial, in descending order. See
# study/stair_edges.py for the three profiles and ambiguous end edges.
north_steps = (20, 19, 20)
north_tread = 0.36
north_channel = 1.60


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
        ]
    )


def profile(s, length, top, bottom=0.20):
    s = max(0, min(length, s))
    a = 6
    rise = (top - bottom) / (length - a)
    if s < a:
        return bottom + rise * s * s / (2 * a)
    if s > length - a:
        return top - rise * (length - s) ** 2 / (2 * a)
    return bottom + rise * (s - a / 2)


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


SOUTH_DECK = "deck/南天桥"
SOUTH_FRAME = "viaduct/南天桥"
SOUTH_WIRE = "net/防护网"
SOUTH_EXIT = "relief/南天桥生活区梯脚"
SOUTH_TOP = 6.1
SOUTH_STATIONS = np.linspace(0, south_end, 31)
SOUTH_PIERS = (17, 32, 48, 90, 106, south_end - 1.18)


NORTH_DECK = "deck/北天桥"
NORTH_FRAME = "viaduct/北天桥"
NORTH_GLASS = "glazing/北天桥采光带"
# Sample the toe and crest easements more closely than the straight span.
NORTH_STATIONS = np.r_[
    north_start + np.arange(0, 6, 1.5),
    np.linspace(-10.2, 31.8, 13),
    np.arange(33.3, 37.8, 1.5),
    np.linspace(37.8, north_end, 19),
]


def build_spans(grid, meta):
    """Build each bridge in the frame of its stair foot, after grading both ends."""
    from grades import level

    def build_at(axis, station, layers):
        base = round(float(level(grid, np.array([axis(station, 0)]))[0]), 2)
        for name in layers:
            meta["thresholds"][name] = base

        def footing(s, t):
            return float(level(grid, np.array([axis(s, t)]))[0]) - base

        build(axis is southXY, footing)

    build_at(southXY, south_foot, (SOUTH_DECK, SOUTH_FRAME, SOUTH_WIRE, SOUTH_EXIT))
    build_at(northXY, north_foot, (NORTH_DECK, NORTH_FRAME, NORTH_GLASS))


def build(southern, footing):
    name = "南天桥" if southern else "北天桥"
    m = Mesh("viaduct/" + name)
    deck = Mesh("deck/" + name)
    if southern:
        xy0, d, w, start = southXY, south_end, 4, 0
        run, top, stations = 46, SOUTH_TOP, SOUTH_STATIONS
    else:
        xy0, d, w, start = northXY, north_end, north_width, north_start
        run, top, stations = 54, north_top, NORTH_STATIONS
    tags[name] = [*xy0(67, 0), 10.1]
    toe = footing(start, 0) + 0.2

    def z0(s):
        return profile(s - start, run, top, toe)

    def p(s, t=0, h=0):
        return (*xy0(s, t), z0(s) + h)

    def bar(a, b, i, j, z, h, c, obj=m):
        obj.quad(p(a, i, z), p(a, j, z), p(b, j, h), p(b, i, h), c)

    def wall(a, b, t, z, h, c, obj=m):
        obj.quad(p(a, t, z), p(a, t, h), p(b, t, h), p(b, t, z), c)

    def cross(s, i, j, z, h, c):
        m.quad(p(s, i, z), p(s, j, z), p(s, j, h), p(s, i, h), c)

    if southern:
        wire = Mesh(SOUTH_WIRE)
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
                # Pale inset at the foot of the rail, seen in BV1AR4y1W75i.
                wall(a, b, t * (w - 0.253), 0.082, 0.136, "ecebe3")
                # The white collector runs under the projecting fascia.
                m.beam(p(a, t * 4.06, -0.765), p(b, t * 4.06, -0.765), 0.082, 0.082, white)
                for s in (a, (a + b) / 2):
                    m.beam(p(s, t * 4.06, -0.84), p(s, t * 4.06, -0.56), 0.034, 0.034, steel, 5)
                continue
            u = t * 3.61
            # Fine rectangular mesh on the road span, and cranked uprights.
            if a >= 29:
                wall(a, b, u, 0.12, 2.78, "7194ad", wire)
                wire.quad(
                    p(a, u, 2.78), p(b, u, 2.78), p(b, u - 0.31 * t, 3.18), p(a, u - 0.31 * t, 3.18), "7194ad"
                )
                for s in (a, (a + b) / 2, b):
                    m.pipe([p(s, u), p(s, u, 2.78), p(s, u - 0.31 * t, 3.18)], 0.038, blue)
                m.pipe([p(a, u - 0.31 * t, 3.18), p(b, u - 0.31 * t, 3.18)], 0.031, blue)
            wall(a, b, t * 4.02, -0.44, -0.25, "465c70")
            wall(a, b, t * 4.04, -0.25, -0.18, "afc0cb")
    cross(d, -w, w, -0.59, 0, post)
    # Keep the clearance envelope of the two carriageways free. The crossheads
    # transfer the two longitudinal beams to individual elastomer pads.
    supports = SOUTH_PIERS if southern else [5, 25, 47.5, 86.5, 104]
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
                foot = footing(s, side * 2.49)
                m.beam((cx, cy, foot), (cx, cy, z - 1.95), 0.56, 0.56, "c0beb3", 14)
                m.beam((cx, cy, foot - 0.14), (cx, cy, foot + 0.23), 0.60, 0.60, "adab9f", 14)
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
                        (2.49, footing(u, side * 2.49) + 0.18 - z),
                    ]
                    m.pipe([p(u, side * t, h) for t, h in path], 0.084, white, 8)
                    for h in (1, 2.55, 3.75):
                        m.beam(p(u, side * 2.49, h - z), p(s, side * 2.49, h - z), 0.045, 0.045, steel, 5)
            continue
        base = footing(s, 0)
        m.skin(rect(x, y, 1.04, 1.52, angle).buffer(0.16), z - 1.45, "b4b3ad", base)
        B(0, 0, base - 0.22, 1.72, 2.17, 0.59, "9e9f99")
        B(0, 0, z - 1.76, 1.32, 6.65, 0.56, "bdbeb7")
        for side in [-1, 1]:
            B(0, side * (w - 1.3), z - 1.21, 0.82, 0.65, 0.23, "424b50")
            m.beam(p(s, side * 0.65, -2.15), p(s, side * 2.38, -1.55), 0.33, 0.25, "b4b3ad", 6)
    # Bury the toe wall and the end diaphragm beneath the sloping bank.
    for t in (w - 0.27, -w + 0.27):
        for j in range(4):
            a, b = start + j * 3.5, start + (j + 1) * 3.5
            u, v = p(a, t, -0.38), p(b, t, -0.38)
            m.quad((*u[:2], footing(a, t) - 0.24), (*v[:2], footing(b, t) - 0.24), v, u, "aba9a1")
    abutment = start + 14
    low = min(footing(abutment, t) for t in (-w, 0, w)) - 0.2
    cross(abutment, -w + 0.27, w - 0.27, low - z0(abutment), -0.38, "a7a59d")
    if southern:
        south_roof(m, p)
        staircase(
            m,
            deck,
            southXY,
            south_end,
            south_foot,
            4,
            SOUTH_TOP,
            south_base,
            south_steps,
            0.34,
            south_channel,
            footing,
        )
        south_exit(m)
        return
    north_roof(m, p)
    staircase(
        m,
        deck,
        northXY,
        north_end,
        north_foot,
        north_width,
        north_top,
        bottom=0.2,
        counts=north_steps,
        tread=north_tread,
        channel=north_channel,
        footing=footing,
    )


def south_roof(m, p):
    """Two overlapping leaves with an open offset ridge, seen from both ends."""
    frame = "66737b"
    trim = "b7c5cb"

    def roof(s, side, t, h=0):
        # t increases from the centre towards each eave. Both leaves
        # project past the axis, with a daylight gap between their lips.
        z = 4.52 - 0.185 * t if side < 0 else 4.02 - 0.145 * t
        return p(s, side * t, z + h)

    for side in (-1, 1):
        lip, eave = (-0.55 if side < 0 else -0.32), 4.43
        post_t = side * 3.31
        for s in SOUTH_STATIONS:
            # A continuous pitched bottom chord connects the two columns.
            # Give the last frame at the exposed D4 end a full truss too.
            def chord(t):
                return p(s, side * t, 3.44 - 0.126 * t)

            m.beam(p(s, post_t), p(s, post_t, 0.22), 0.185, 0.185, steel, 8)
            m.beam(p(s, post_t, 0.22), roof(s, side, 3.31, -0.12), 0.116, 0.116, "53636c", 8)
            m.beam(p(s, post_t, 2.61), chord(2.62), 0.057, 0.057, frame, 6)
            m.beam(chord(0), chord(3.31), 0.071, 0.071, frame, 6)
            m.beam(roof(s, side, lip, -0.16), roof(s, side, eave, -0.16), 0.074, 0.074, frame, 6)
            for j in range(3):
                t = 3.31 * j / 3
                next_t = 3.31 * (j + 1) / 3
                m.beam(chord(t), roof(s, side, next_t, -0.16), 0.041, 0.041, frame, 5)
                if j or side < 0:
                    m.beam(chord(t), roof(s, side, t, -0.16), 0.041, 0.041, frame, 5)
            if s in (0, south_end):
                m.quad(
                    roof(s, side, lip),
                    roof(s, side, eave),
                    roof(s, side, eave, -0.14),
                    roof(s, side, lip, -0.14),
                    trim,
                )

        for i, (a, b) in enumerate(zip(SOUTH_STATIONS, SOUTH_STATIONS[1:])):
            # Build intermediate standing seams on the same chords as the
            # soffit, including through the curved sections of the bridge.
            def seam(f, t):
                return mix(roof(a, side, t), roof(b, side, t), f)

            for j in range(3):
                x, y = j / 3, (j + 1) / 3
                m.quad(
                    seam(x, lip),
                    seam(x, eave),
                    seam(y, eave),
                    seam(y, lip),
                    "315984" if (i + j) % 3 else "345e8d",
                )
                m.beam(seam(x, lip), seam(x, eave), 0.024, 0.024, "94afc4", 5)
            m.quad(
                roof(a, side, lip, -0.12),
                roof(b, side, lip, -0.12),
                roof(b, side, eave, -0.12),
                roof(a, side, eave, -0.12),
                "b2b3ae",
            )
            for t in (lip, eave):
                m.quad(
                    roof(a, side, t, -0.16),
                    roof(b, side, t, -0.16),
                    roof(b, side, t, 0.016),
                    roof(a, side, t, 0.016),
                    trim,
                )
            for t in (0.12, 1.65, 3.31, 4.23):
                m.beam(roof(a, side, t, -0.145), roof(b, side, t, -0.145), 0.046, 0.046, steel, 5)
            # The midline conduit hangs just beneath the truss.
            if side > 0:
                m.beam(p(a, 0, 3.32), p(b, 0, 3.32), 0.072, 0.072, "d3d3be", 8)


def north_roof(m, p):
    # In the fly-through (BV1A7SoYaE9J) each low foot forks towards
    # the eave and ridge. Narrow rooflights follow both eaves and the ridge.
    glass = Mesh(NORTH_GLASS)
    frame = "edece1"
    stations = np.linspace(37.8, north_end, 19)
    for side in (-1, 1):

        def pt(s, t, z):
            return p(s, side * t, z)

        def roof(s, t):
            return pt(s, t, 4.34 - 0.395 * t)

        for s in stations:
            base = pt(s, 3.39, 0)
            fork = pt(s, 3.39, 0.47)
            m.beam(base, pt(s, 3.39, 0.09), 0.238, 0.238, frame, 12)
            m.beam(base, fork, 0.119, 0.119, frame, 10)
            for t in (1.61, 4.68):
                m.beam(fork, roof(s, t), 0.094, 0.094, frame, 8)
            m.beam(roof(s, 4.68), roof(s, 0), 0.088, 0.088, frame, 6)
        for a, b in zip(stations, stations[1:]):
            for lo, hi, material, color in [
                (0, 0.126, glass, "d8e4e4"),
                (0.126, 3.38, m, "50616b"),
                (3.38, 4.68, glass, "c4d8df"),
            ]:
                material.quad(roof(a, lo), roof(a, hi), roof(b, hi), roof(b, lo), color)
            # Separate soffit, seam battens and glazing mullions.
            m.quad(
                *[pt(s, t, 4.286 - 0.395 * t) for s, t in [(a, 0.126), (b, 0.126), (b, 3.38), (a, 3.38)]],
                "d4d1c4",
            )
            for t in (0.126, 3.38, 4.68):
                m.beam(roof(a, t), roof(b, t), 0.059, 0.059, frame, 6)
            for s in np.linspace(a, b, 6)[1:-1]:
                m.beam(roof(s, 3.38), roof(s, 4.68), 0.032, 0.032, frame, 4)
            for t in (1.2, 2.3):
                m.beam(roof(a, t), roof(b, t), 0.017, 0.017, "728086", 4)


def flight(m, deck, at, s0, s1, z0, z1, n, w, channel, southern):
    half = channel / 2

    def strip(obj, a, b, l, r, h, k, c):
        obj.quad(at(a, l, h), at(a, r, h), at(b, r, k), at(b, l, k), c)

    rise, step = (z0 - z1) / n, (s1 - s0) / n
    strip(deck, s0, s1, -half, half, z0, z1, "808187" if southern else "b7aca4")
    strip(m, s0, s1, -w, w, z0 - 0.49, z1 - 0.49, "9b9890")
    for side in (-1, 1):
        l, r = side * half, side * w
        for j in range(n):
            a, b = s0 + j * step, s0 + (j + 1) * step
            h = z0 - rise * j
            strip(deck, a, b, l, r, h, h, "c7c1b6" if j % 2 else "c2bcb1")
            strip(m, b, b, l, r, h, h - rise, "948c80")
            # Pale exposed noses at D4. At the north stair the shadow
            # of the riser defines the edge, with no paired painted bands.
            if southern:
                strip(m, b - 0.032, b, l, r, h + 0.003, h + 0.003, "e5e2d9")
            for t in (l, r):
                m.quad(at(a, t, h), at(b, t, h), at(b, t, h - rise - 0.49), at(a, t, h - 0.49), "b2aea4")
        # The central strip is smooth on both bridges, including the
        # narrower grey strip visible from the road at the D4 end.
        if southern:
            # The wire screens follow the flights outside the handrails.
            fence = layers3["net/防护网"]
            edge = r - side * 0.04
            for f in np.linspace(0, 1, 5):
                s, z = s0 + (s1 - s0) * f, z0 + (z1 - z0) * f
                m.beam(at(s, edge, z + 0.16), at(s, edge, z + 2.1), 0.031, 0.031, steel, 6)
            fence.quad(
                at(s0, edge, z0 + 0.2),
                at(s1, edge, z1 + 0.2),
                at(s1, edge, z1 + 2.1),
                at(s0, edge, z0 + 2.1),
                "7194ad",
            )
            m.beam(at(s0, edge, z0 + 2.1), at(s1, edge, z1 + 2.1), 0.029, 0.029, steel, 6)
        t = r - side * 0.14
        rail(m, at(s0, t, z0), at(s1, t, z1), post)
        # The outer stringer hides the stepped slab edge in the side view.
        for t in (r, r - side * 0.21):
            m.quad(
                at(s0, t, z0 - 0.49), at(s1, t, z1 - 0.49), at(s1, t, z1 + 0.2), at(s0, t, z0 + 0.2), "cecac2"
            )
        strip(m, s0, s1, r, r - side * 0.21, z0 + 0.2, z1 + 0.2, white)


def staircase(m, deck, axis, start, end, w, top, bottom, counts, tread, channel, footing):
    def at(s, t, z):
        return (*axis(s, t), z)

    southern = axis is southXY
    rise = (top - bottom) / sum(counts)
    rest = (end - start - sum(counts) * tread) / (len(counts) - 1)
    assert rest > 0
    s, z = start, top
    for i, count in enumerate(counts):
        a, h = s + count * tread, z - count * rise
        flight(m, deck, at, s, a, z, h, count, w, channel, southern)
        if i == len(counts) - 1:
            assert abs(a - end) < 1e-6 and abs(h - bottom) < 1e-6
            break
        b = a + rest
        landing = P([axis(u, t) for u, t in [(a, -w), (a, w), (b, w), (b, -w)]])
        m.skin(landing, h - 0.023, "b3b0a7", h - 0.49)
        deck.skin(landing, h, "c5c3b9")
        for side in (-1, 1):
            t = side * (w - 0.14)
            rail(m, at(a, t, h), at(b, t, h), post)
            # Carry the rectangular kerb below the rail across each break.
            outer, inner = side * w, side * (w - 0.21)
            for edge in (outer, inner):
                m.quad(at(a, edge, h), at(b, edge, h), at(b, edge, h + 0.2), at(a, edge, h + 0.2), white)
            m.quad(
                at(a, outer, h + 0.2),
                at(a, inner, h + 0.2),
                at(b, inner, h + 0.2),
                at(b, outer, h + 0.2),
                white,
            )
            if southern:
                edge = side * (w - 0.04)
                layers3["net/防护网"].quad(
                    at(a, edge, h + 0.2),
                    at(b, edge, h + 0.2),
                    at(b, edge, h + 2.1),
                    at(a, edge, h + 2.1),
                    "7194ad",
                )
                m.beam(at(a, edge, h + 2.1), at(b, edge, h + 2.1), 0.029, 0.029, steel, 6)
            mid = (a + b) / 2
            base = footing(mid, side * 2) - 0.12
            m.beam(at(mid, side * 2, base), at(mid, side * 2, h - 0.47), 0.44, 0.44, post, 10)
        s, z = b, h
    for side in (-1, 1):
        t = side * (w - 0.14)
        m.pipe(
            [at(end, t, bottom + 1.21), at(end + 0.36, t, bottom + 1.21), at(end + 0.36, t, bottom + 0.84)],
            0.057,
            post,
        )
    for s, z in [(start, top), (end, bottom)]:
        m.quad(at(s, -w, z), at(s, w, z), at(s, w, z - 0.49), at(s, -w, z - 0.49), post)


D4_APRON = [(0, -4), (0, 4), (0.55, 4), (0.55, 5.29), (4, 5.29), (10, 4), (10, -4), (4, -4)]


def south_exit_xy(u, v):
    # Follow the forecourt past the D4 corner instead of running into the facade.
    return southXY(south_foot + u, v + max(u - 4, 0) * 0.36)


def south_exit(m):
    # 2013 street views 01004800001312221522320895D and 01004800001312221522290945D.
    # The short side steps face the road. Straight ahead the paving falls
    # gradually. Keep this part on the ground layer, not the bridge deck.
    walk = Mesh(SOUTH_EXIT)
    apron = "c8c0b2"
    tile = "c6beb1"
    path_z = 0.188

    def pt(u, v, z):
        return (*south_exit_xy(u, v), z)

    def face(a, b, lo, hi, tone=tile):
        m.quad(pt(*a, lo), pt(*b, lo), pt(*b, hi), pt(*a, hi), tone)

    # Keep all shared edges identical. Only expose the perimeter of the
    # landing, rather than closing every paving strip with internal walls.
    start = 0.55
    for a, b in ((0, start), (start, 4), *[(j, j + 1) for j in range(4, 10)]):
        za = south_base - max(a - 4, 0) * (south_base - path_z) / 6
        zb = south_base - max(b - 4, 0) * (south_base - path_z) / 6
        walk.quad(pt(a, -4, za), pt(a, 4, za), pt(b, 4, zb), pt(b, -4, zb), apron)
        for v in (-4, 4):
            if v == 4 and a == start:
                continue
            m.quad(pt(a, v, za), pt(b, v, zb), pt(b, v, 0.12), pt(a, v, 0.12), tile)

    # Three short tiled risers with the return exposed beside the pipe.
    for j in range(3):
        h = south_base - j * (south_base - path_z) / 3
        k = south_base - (j + 1) * (south_base - path_z) / 3
        v, w = 4 + j * 0.43, 4 + (j + 1) * 0.43
        walk.quad(pt(start, v, h), pt(start, w, h), pt(4, w, h), pt(4, v, h), tile)
        face((start, w), (4, w), k, h)
        for u in (start, 4):
            face((u, v), (u, w), 0.12, h)

    # Street photos show a light elbow outside the stringer, then a
    # darker pipe at the tiled plinth. Approximate the hidden connections.
    def edge(s, z):
        return (*southXY(s, 4.085), z)

    landing = south_end + south_steps[0] * 0.34
    mid = (SOUTH_TOP + south_base) * 0.5
    m.pipe(
        [
            edge(south_end - 0.65, SOUTH_TOP - 0.06),
            edge(south_end, SOUTH_TOP - 0.06),
            edge(south_end + 0.3, SOUTH_TOP - 0.27),
            edge(landing, mid - 0.14),
            edge(south_foot - 0.34 * south_steps[1], mid - 0.14),
            edge(south_foot, south_base - 0.14),
            edge(south_foot + 0.26, south_base - 0.14),
            edge(south_foot + 0.26, 0.18),
        ],
        0.066,
        "8999a4",
    )
    for s, z in ((south_end, SOUTH_TOP), (landing, mid), (south_foot, south_base)):
        m.beam((*southXY(s, 3.96), z - 0.13), edge(s, z - 0.13), 0.082, 0.082, steel, 8)


def bridges():
    # Reserve both corridors before planting. Fit the spans to the finished
    # grades later, when their rigid deck and stair heights are known.
    for axis, stations, end, foot, w in (
        (southXY, SOUTH_STATIONS, south_end, south_foot, 4),
        (northXY, NORTH_STATIONS, north_end, north_foot, north_width),
    ):
        ramp = L([axis(s, 0) for s in stations])
        stairs = L([axis(s, 0) for s in (end, foot)])
        ground_keep.extend([line(ramp, 2 * w + 4), line(stairs, 2 * w + 2.8)])
    ground_keep.append(P([south_exit_xy(u, v) for u, v in D4_APRON]))
    from bridgeheads import approaches

    approaches()
    for key, xy0, s in [
        ("南天桥体育馆口", southXY, 0),
        ("南天桥生活区口", southXY, south_foot),
        ("北天桥网球场口", northXY, north_start),
        ("北天桥二饭口", northXY, north_foot),
    ]:
        tags[key] = [*xy0(s, 0), 1.8]
    tags["北天桥梯道"] = [*northXY((north_end + north_foot) / 2, 0), 4.55]
    tags["二饭门前广场"] = [*northXY(134, 11), 0.25]
    tags["北天桥桥面"] = [*northXY(105, 0), north_top]
    tags["南天桥桥下"] = [-302, 149, 1]
    tags["北天桥桥下"] = [-224, 514, 1]
