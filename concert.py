"""Concert hall. Distances along the facade start at the two stepped returns."""

from terrain import *

steel = "50575a"
frame = "a3a7a5"
soffit = "898685"
stone = "c4c0ba"
white = "d8d8ce"
glass = "25303a"
shadow = "492e29"
clay = ("a86146", "9f6149", "ae6b50", "a6654b")
EAVES = 14.12
FLARE = 0.116
TOP = 17.78


def trace_wall(*ids):
    # Collapse drafting gaps at joins, retaining the intermediate arc samples.
    coords = points(ids[0]).copy()
    for idx in ids[1:]:
        tail = points(idx)
        if dist(coords[-1], tail[0]) < 0.26:
            coords[-1] = mix(coords[-1], tail[0], 0.5)
            tail = tail[1:]
        coords.extend(tail)
    return L(coords)


WEST = trace_wall(63784, 63783, 63782, 63781)
SOUTH = trace_wall(63779, 63778)
SCREEN = trace_wall(63787, 63786)
LINK = trace_wall(36778, 37354, 36518, 37356)
ROOF = trace_wall(*range(36555, 36573))
# Trim the overlap between the two drawing layers at the glass link.
LINK = substring(LINK, LINK.project(Point(SOUTH.coords[-1])), LINK.length)
OUTLINE = P([*WEST.coords, *SOUTH.coords, *LINK.coords, *SCREEN.coords]).buffer(0)
# At the head of the steps the open louvres extend past the roof edge.
DRUM = P([*WEST.coords, *SOUTH.coords, *LINK.coords]).buffer(0)
SOUTH_DOOR = (22.37, 25.19, 3.037, 6.31, "south")
# Stations and heights below are estimates from the two road views and the
# full-resolution campus gallery. The plan fixes the outline, not the rise.
SIDE_DOOR = L(points(63784)).length + L(points(63783)).length + 1.1
MID = 2.05
UPPER = 5.87
SIDE_SILL = 2.17


def station(path, s, z, offset=0):
    """Positive offset faces outwards along a counterclockwise plan curve."""
    s = min(path.length, max(0, s))
    p = path.interpolate(s)
    a = path.interpolate(max(0, s - 0.61))
    b = path.interpolate(min(path.length, s + 0.61))
    k = offset / hypot(b.x - a.x, b.y - a.y)
    return p.x + k * (b.y - a.y), p.y - k * (b.x - a.x), z


def skin(path, s, z, d=0):
    return station(path, s, z, (z - EAVES) * FLARE + d)


def band(m, at, a, b, low, high, color, d=0):
    m.quad(at(a, low, d), at(b, low, d), at(b, high, d), at(a, high, d), color)


def shell(m, path, windows, openings):
    # The tall and short lights have different extents. The first five
    # small vents west of the pier line precede the elevated double door.
    def at(s, z, d=0):
        return skin(path, s, z, d)

    cuts = list(openings)
    for start, end, count in windows:
        for j in range(count):
            mid = start + (end - start) * (j + 0.5) / count
            cuts.append((mid - 0.17, mid + 0.17, 5.66, 10.61, "slit"))
            if path == WEST and (SIDE_DOOR - 7.85 < mid < SIDE_DOOR - 1.74 or mid > SIDE_DOOR + 1.91):
                cuts.append((mid - 0.16, mid + 0.16, 3.88, 4.58, "vent"))
    xs = sorted({0.0, path.length, *[v for c in cuts for v in c[:2]], *np.arange(1.12, path.length, 1.12)})
    rows = [-0.18, 0.29, 1.39, 2.49, 3.59, 4.69, 5.66, 7.31, 8.96, 10.61, 11.78, 12.95, EAVES]
    for a, b in zip(xs, xs[1:]):
        holes = [c for c in cuts if c[0] < 0.5 * (a + b) < c[1]]
        zs = sorted({*rows, *[v for c in holes for v in c[2:4]]})
        for low, high in zip(zs, zs[1:]):
            if any(c[2] < (low + high) / 2 < c[3] for c in holes):
                continue
            tile = int((a + b) / 2 / 1.12)
            tone = clay[(tile * 17 + int(low * 5) + int(7 * sin(tile * 1.63 + low))) % 4]
            band(m, at, a, b, low, high, tone)
            if low in rows:
                band(m, at, a, b, low, low + 0.016, "724337", 0.006)
        if abs(a / 1.12 - round(a / 1.12)) < 0.001:
            for low, high in zip(zs, zs[1:]):
                if not any(c[2] < (low + high) / 2 < c[3] for c in holes):
                    band(m, at, a, min(b, a + 0.014), low, high, "774636", 0.008)
    for a, b, low, high, kind in cuts:
        depth = 0.34 if kind in ("slit", "vent") else 0.74
        for s in [a, b]:
            m.quad(at(s, low), at(s, high), at(s, high, -depth), at(s, low, -depth), "74432f")
        for z in (low, high):
            m.quad(at(a, z), at(b, z), at(b, z, -depth), at(a, z, -depth), "86573f")
        band(m, at, a, b, low, high, shadow, -depth)
        if kind in ("slit", "vent"):
            band(m, at, a + 0.025, b - 0.025, low + 0.04, high - 0.04, "212427", -0.299)
            band(m, at, a + 0.044, b - 0.044, low + 0.069, high - 0.069, glass, -0.29)
            if kind == "slit":
                for z in (7.31, 8.96):
                    band(m, at, a, b, z, z + 0.04, "131d24", -0.276)
        else:
            # Door leaves stand vertically within the flared envelope.
            h = min(2.42, high - low)
            p, q = at(a, low, -0.27), at(b, low, -0.27)
            B = m.frame(*mix(p[:2], q[:2], 0.5), atan2(q[1] - p[1], q[0] - p[0]))
            w = dist(p, q)
            B(0, 0, low, w, 0.12, h, white if kind == "side" else glass)
            for t in (-0.5, 0, 0.5):
                B(w * t, -0.074, low, 0.037, 0.044, h, steel)
            for t in (-0.115, 0.115):
                B(t, -0.131, low + 0.91, 0.036, 0.066, 0.47, frame)
            if high > low + h + 0.1:
                band(m, at, a, b, low + h, high - 0.04, "182027", -0.69)
            if kind == "south":
                continue  # The south landing extends all the way to this sill.
            for t in np.linspace(a, b, 6)[:-1]:
                u = t + (b - a) / 5
                m.quad(at(t, low, -0.32), at(u, low, -0.32), at(u, low, 0.72), at(t, low, 0.72), stone)
    for a, b in zip(xs, xs[1:]):
        band(m, at, a, b, EAVES - 0.08, EAVES, "996048", 0.01)
        m.quad(at(a, EAVES), at(b, EAVES), at(b, EAVES, -0.28), at(a, EAVES, -0.28), "c48c70")


def crown(m):
    # 36555..36572 are a separate, off-centre ring, not a scaled footprint.
    m.skin(DRUM, EAVES - 0.01, "8c7970", EAVES - 0.21)
    cap = P(ROOF.coords)
    m.skin(cap, TOP - 0.09, "8e8983", TOP - 0.34)
    m.skin(cap.buffer(0.19).difference(cap.buffer(-0.13)), TOP, "704738", TOP - 0.15)

    def top(s, z, d=0):
        return station(ROOF, s, z, d)

    for j in range(103):
        a, b = ROOF.length * j / 103, ROOF.length * (j + 1) / 103
        band(m, top, a, b, EAVES - 0.06, TOP - 0.33, "cbc7bb" if j % 4 else "c3beb4")
        band(m, top, a, a + 0.023, EAVES, TOP - 0.33, "827b74", 0.01)
        for z in (14.32, 15.14, 16.30, 17.42):
            band(m, top, a, b, z, z + 0.029, "918e89", 0.015)
        band(m, top, a, b, TOP - 0.41, TOP - 0.18, "483d39", 0.042)
    for j in range(-14, 15):
        x, y = xy(0, j * 0.94, radians(28))
        m.skin(rect(-122 + x, -5.4 + y, 44, 0.039, radians(28)).intersection(cap), TOP - 0.076, "716964")
    # Slim protective rail along the outside edge, visible against the light cladding.
    for path in (WEST, SOUTH):
        for a, b in zip(np.linspace(0, path.length, 41), np.linspace(0, path.length, 41)[1:]):
            p = station(path, a, EAVES, -0.21)
            m.beam(p, (*p[:2], EAVES + 0.54), 0.016, 0.016, frame, 5)
            for z in (14.41, 14.66):
                m.beam(station(path, a, z, -0.21), station(path, b, z, -0.21), 0.017, 0.017, frame, 5)


def screen(m, path):
    def at(s, z, d=0):
        return station(path, s, z, d)

    for j in range(15):
        a, b = path.length * j / 15, path.length * (j + 1) / 15
        band(m, at, a, b, 0.08, 9.39, glass, -0.18)
        band(m, at, a, a + 0.086, 0.08, 12.95, "283338", 0.03)
        for z in np.arange(0.26, 12.91, 0.354):
            band(m, at, a, b, z, z + 0.087, "354043", 0.09)
            m.quad(
                at(a, z + 0.087, 0.09),
                at(b, z + 0.087, 0.09),
                at(b, z + 0.13, -0.16),
                at(a, z + 0.13, -0.16),
                "545959",
            )
        for z in (5.38, 9.25, 12.79):
            band(m, at, a, b, z, z + 0.14, steel, 0.106)


def south_return(m):
    # 63780 joins two arcs with different outward normals. Connect the
    # actual endpoints at each elevation to avoid an open seam at grade.
    def side(z, inset=0):
        return skin(WEST, WEST.length, z, inset), skin(SOUTH, 0, z, inset)

    levels = np.linspace(0, EAVES, 19)
    for low, high in zip(levels, levels[1:]):
        a, b = side(low)
        c, d = side(high)
        m.quad(a, b, d, c, white)
        a, b = side(low, 0.012)
        c, d = side(low + 0.019, 0.012)
        m.quad(a, b, d, c, "858786")


def flight(m, point, start, end, low, high, count, edges):
    """A stair slab with an exposed inclined underside, including curved runs."""
    for j in range(count):
        a = start + (end - start) * j / count
        b = start + (end - start) * (j + 1) / count
        z = low + (high - low) * j / count
        Z = low + (high - low) * (j + 1) / count

        def p(t, k, h):
            return point(t, edges[k], h)

        m.quad(p(a, 0, Z), p(a, 1, Z), p(b, 1, Z), p(b, 0, Z), stone)
        m.quad(p(a, 0, z), p(a, 1, z), p(a, 1, Z), p(a, 0, Z), "aaa49a")
        m.quad(p(a, 0, z - 0.33), p(b, 0, Z - 0.33), p(b, 1, Z - 0.33), p(a, 1, z - 0.33), soffit)
        for k in (0, 1):
            m.quad(p(a, k, z - 0.33), p(b, k, Z - 0.33), p(b, k, Z), p(a, k, Z), "d2cec5")
            if not j % 3 or j == count - 1:
                m.beam(p(b, k, Z), p(b, k, Z + 1.02), 0.024, 0.024, steel)
            if j == 0:
                m.beam(p(a, k, z), p(a, k, z + 1.02), 0.024, 0.024, steel)
            for r in (0.31, 0.49, 0.67, 0.85, 1.03):
                m.beam(
                    p(a, k, z + r),
                    p(b, k, Z + r),
                    0.028 if r > 1 else 0.014,
                    0.028 if r > 1 else 0.014,
                    frame,
                    5,
                )


def west_steps(m):
    # From the western square the stair climbs towards the black fins.
    # The opening in the terracotta wall is at the intermediate landing.
    def p(s, v, z):
        return station(WEST, s, z, v)

    edges = (-1.13, 1.81)
    flight(m, p, 17.26, 12.94, 0.13, MID, 12, edges)
    flight(m, p, 9.54, 1.62, MID, UPPER, 24, edges)
    for start, end, z in [(9.54, 12.94, MID), (0.0, 1.62, UPPER)]:
        ts = np.linspace(start, end, 7)
        surf = P([p(t, edges[0] - 0.42, z)[:2] for t in ts] + [p(t, edges[1], z)[:2] for t in ts[::-1]])
        m.skin(surf, z, stone, z - 0.33)
        for t in ts[::2]:
            m.beam(p(t, edges[1], z), p(t, edges[1], z + 1.03), 0.023, 0.023, steel)
        for h in (0.31, 0.49, 0.67, 0.85, 1.03):
            m.pipe([p(t, edges[1], z + h) for t in ts], 0.018, frame)
    # The white return and upper glazed door are aligned with 63785.
    a, b = points(63785)
    B = m.frame(*a, atan2(b[1] - a[1], b[0] - a[0]))
    B(1.48, 0, 0.06, 5.7, 0.36, 9.37, "31393c")
    B(3.82, 0, 0.04, 0.96, 0.64, 12.96, white)
    B(1.26, 0, 8.63, 4.44, 0.61, 0.83, white)
    B(0.35, 0.24, UPPER, 2.94, 0.18, 2.76, glass)
    for d in (-1.05, 0.35, 1.76):
        B(d, 0.35, UPPER, 0.066, 0.093, 2.76, steel)
    for d in (0.26, 0.44):
        B(d, 0.43, UPPER + 0.93, 0.046, 0.06, 0.77, frame)
    for h in np.arange(0.79, 12.98, 0.79):
        B(3.82, 0, h, 0.99, 0.65, 0.014, "969998")
    # Separate raised door near the westernmost point of the outer arc.
    base = skin(WEST, SIDE_DOOR, SIDE_SILL)
    u, v, _ = skin(WEST, SIDE_DOOR, SIDE_SILL, 1)
    axis = atan2(v - base[1], u - base[0])

    def step(t, w, z):
        x, y = xy(t, w, axis)
        return base[0] + x, base[1] + y, z

    flight(m, step, 4.67, 0.51, 0.13, SIDE_SILL, 13, (-1.04, 1.04))
    m.frame(*base[:2], axis)(0.1, 0, SIDE_SILL - 0.23, 0.83, 2.1, 0.23, stone)


def build(m):
    shell(
        m,
        WEST,
        [(13.96, SIDE_DOOR - 1.02, 19), (SIDE_DOOR + 1.02, WEST.length - 0.46, 21)],
        [(9.67, 12.85, MID, 9.33, "main"), (SIDE_DOOR - 0.94, SIDE_DOOR + 0.94, SIDE_SILL, 4.57, "side")],
    )
    shell(m, SOUTH, [(0.65, 22.18, 19), (25.36, SOUTH.length - 0.35, 6)], [SOUTH_DOOR])
    screen(m, SCREEN)
    # Close the east arc at the link and the short return at 63780.
    m.skin(P([*LINK.coords, SCREEN.coords[0], (-103, 1)]).buffer(0), 13.03, steel, 0.04, glass)
    m.skin(OUTLINE.difference(DRUM), 9.43, "8e8479", 9.21)
    for a, b in zip(LINK.coords, list(LINK.coords)[1:]):
        m.quad((*a, 12.88), (*b, 12.88), (*b, EAVES), (*a, EAVES), steel)
    a, b = LINK.coords[-1], WEST.coords[0]
    m.quad((*a, 9.36), (*b, 9.36), (*b, EAVES), (*a, EAVES), clay[1])
    for z in (10.61, 11.78, 12.95):
        m.beam((*a, z), (*b, z), 0.019, 0.019, shadow, 5)
    south_return(m)
    # Tie the sloped outer panels into the vertical glass returns.
    for path, s, fixed in [(SOUTH, SOUTH.length, LINK.coords[0]), (WEST, 0, points(63785)[0])]:
        m.quad(skin(path, s, 0), (*fixed, 0), (*fixed, EAVES), skin(path, s, EAVES), shadow)
    m.skin(DRUM.buffer(-2.85), EAVES - 0.12, "383435", 0.04, "312929")
    crown(m)
    west_steps(m)
    # Terrain clearance is measured from the base, not the projecting eaves.
    blocks.append(OUTLINE.buffer(-EAVES * FLARE))
    tags["音乐厅"] = [-120, -6, TOP]


# Ramp south edge follows the straight edge of lawn 22435. The 2019 view
# fixes its downhill direction and surface details, not the buried garage.
ORIGIN, END = points(22435)[:2]
BEARING = atan2(ORIGIN[1] - END[1], ORIGIN[0] - END[0])
WIDTH = 7.1
RUN = 22.5


def lane(t, v, h=0):
    x, y = xy(-t, v, BEARING)
    return ORIGIN[0] + x, ORIGIN[1] + y, h


def strip(a, b, l, r):
    return P([lane(t, v)[:2] for t, v in [(a, l), (b, l), (b, r), (a, r)]])


CUT = strip(0.01, RUN, 0.02, WIDTH - 0.02)
ACCESS = strip(0, 37, -0.2, WIDTH + 0.2)
MOUTH = ACCESS.difference(drive)
# Continue the western brick paving to the road, leaving the surveyed
# triangle of grass between the steps and the vehicular approach.
COURT = (
    P(
        [
            (-164, -5),
            *points(22437),
            *points(22438)[::-1],
            *points(22425)[::-1],
            (-119, 18),
            (-115, 18),
            (-116, 7),
            (-131, -15),
            (-136, -22),
            (-145, -25),
            (-157, -25),
            (-163, -18),
        ]
    )
    .buffer(0)
    .difference(drive)
)
# Square pavers run just inside the strip of lawn beside the guard rail.
PAVERS = strip(9, 30, -1.95, -0.34).difference(drive)
CLEAR = join([MOUTH, COURT])
NO_TREES = join([CLEAR, PAVERS])


def forecourt():
    m = Mesh("site/音乐厅西广场")
    m.skin(COURT, 0.129, "bf9582", -0.075, "97887a")
    for r in (2.4, 6.2):
        curb = WEST.buffer(r).difference(WEST.buffer(r - 0.19)).intersection(COURT)
        m.skin(curb, 0.138, "9f9186")
    for t in np.arange(9.25, 30, 0.68):
        tile = strip(t - 0.24, t + 0.24, -1.38, -0.67)
        if PAVERS.contains(tile):
            m.skin(tile, 0.079, "b4ada0", -0.036)
    # The driveway surface is below the adjacent pavement between the
    # two retaining walls. Stop at the visible threshold.
    m = Mesh("site/音乐厅坡道")

    def height(t):
        return 0.104 - 2.94 * max(0, 1 - t / RUN)

    B = m.frame(*ORIGIN, BEARING)

    # Taper the last metres to the road mesh instead of ending in a curb.
    def approach(x, y):
        return -0.012 + 0.116 * min(1, Point(x, y).distance(drive) / 2.8)

    m.skin(MOUTH.difference(strip(0, RUN, 0, WIDTH)).segmentize(0.8), approach, "91908b", -0.08)
    for j in range(30):
        a, b = RUN * j / 30, RUN * (j + 1) / 30
        m.quad(
            lane(a, 0, height(a)),
            lane(b, 0, height(b)),
            lane(b, WIDTH, height(b)),
            lane(a, WIDTH, height(a)),
            "777776",
        )
        if j % 4 < 2:
            m.quad(
                *[lane(t, v, height(t) + 0.012) for t, v in [(a, 3.49), (b, 3.49), (b, 3.61), (a, 3.61)]],
                "d8d4c9"
            )
    # Opposed white arrows visible on either side of the speed hump.
    for t, v, sign in ((26.1, 1.8, -1), (20.7, 5.3, 1)):
        arrow = [
            (0.88, 0),
            (0.22, 0.38),
            (0.22, 0.11),
            (-0.85, 0.11),
            (-0.85, -0.11),
            (0.22, -0.11),
            (0.22, -0.38),
        ]
        paint = P([lane(t + sign * u, v + w)[:2] for u, w in arrow])

        def on_lane(x, y):
            s = (ORIGIN[0] - x) * cos(BEARING) + (ORIGIN[1] - y) * sin(BEARING)
            return (height(s) if s < RUN else approach(x, y)) + 0.018

        m.skin(paint, on_lane, "d8d4c9")
    for v in (-0.11, WIDTH + 0.11):
        B(-RUN / 2, v, -3, RUN, 0.26, 3.42, "908b83")
        B(-RUN / 2, v, 0.42, RUN, 0.31, 0.076, "b0aaa0")
        for t in np.linspace(0.15, RUN - 0.15, 19):
            B(-t, v, 0.49, 0.043, 0.04, 0.92, steel)
        for z in (0.64, 0.82, 1.0, 1.18, 1.39):
            B(-RUN / 2, v, z, RUN, 0.043, 0.038, steel)
    B(0.08, WIDTH / 2, -3, 0.18, WIDTH, 0.22 + 2.94, "1d2324")
    B(0.79, WIDTH / 2, 0.16, 1.62, WIDTH + 0.61, 0.49, "746660")
    for j in range(18):
        B(-24.2, WIDTH * (j + 0.5) / 18, 0.104, 0.34, WIDTH / 18, 0.061, "cca32f" if j % 2 else "313136")
    # Protect the known paving from automatic planting without redistributing
    # trees or changing random seeds elsewhere on campus.
    for name, rows in instances.items():
        if name.startswith("trees/"):
            rows[:] = [row for row in rows if not NO_TREES.contains(Point(*row[:2]))]
