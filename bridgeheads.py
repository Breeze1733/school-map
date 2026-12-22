"""Aprons, roadside paving and flush kerbs at the two campus footbridges."""

from terrain import *
from bridges import northXY, north_foot, north_start, southXY, south_foot


# Cross only the campus roads. The north-west zebra is on the stem of
# the T by the canteen, not across the through street or the ring road.
def entrances():
    for index, distance in ((7, -22), (9, 24), (14, -20), (6, (-79, 462))):
        street, w = roads[index]
        if isinstance(distance, tuple):
            s = street.project(Point(distance))
        else:
            s = distance if distance > 0 else street.length + distance
        x, y = street.interpolate(s).coords[0]
        X, Y = street.interpolate(s + 0.5).coords[0]
        yield x, y, atan2(Y - y, X - x), w


def plaza_exit():
    # Only lower the kerb on the canteen side of the through street.
    g, w = roads[7]
    q = g.project(Point(-348, 559))
    x, y = g.interpolate(q).coords[0]
    u, v = g.interpolate(q + 0.5).coords[0]
    return x, y, atan2(v - y, u - x), w


def kerb_cuts():
    cuts = [rect(x, y, 5.4, w + 4.8, a) for x, y, a, w in entrances()]
    x, y, a, w = plaza_exit()
    u, v = xy(0, w * 0.5 + 1.1, a)
    cuts.append(rect(x + u, y + v, 5.4, 2.6, a))
    return join(cuts)


def paving():
    # The side towards the gym widens past the abutment. Keep the central
    # planter and direct the two forks to opposite sides of the same crossing.
    east = southXY(0, 0)
    west = southXY(south_foot, 0)
    tennis = northXY(north_start, 0)
    courts = northXY(north_foot, 0)
    sw = P(
        [
            southXY(136, -5),
            southXY(136, 5),
            (-350.3, 204.2),
            (-370, 218),
            (-380, 203),
            (-370, 192),
            (-360, 183),
        ]
    )
    se = P([southXY(4, -5), southXY(4, 5), (-227, 138), (-197, 127), (-190, 110), (-215, 113)])
    # At grade the square opens up along the canteen side of the
    # straight stair. Keep the court side clear of the basketball fence.
    nw = P(
        [
            northXY(north_foot - 2, -4.5),
            northXY(north_foot - 2, 4.3),
            northXY(114, 4.3),
            northXY(114, 19.5),
            northXY(148, 22),
            (-321, 572),
            (-336, 556),
            (-314, 542),
        ]
    )
    ne = P(
        [northXY(north_start + 1, t) for t in (5, -5)] + [(-145, 487), (-125, 478), (-123, 486), (-142, 495)]
    )

    def walk(w, *pts):
        return line(curve(pts, 3), w)

    paths = [
        sw,
        se,
        nw,
        ne,
        walk(6.9, east, (-208, 120), (-191, 113), (-180, 107)),
        walk(6.4, west, (-369, 196), (-383, 198), (-400, 188), (-405, 180)),
        walk(5.4, (-363, 201), (-354, 211), (-346, 223), (-344, 231)),
        walk(5.4, (-369, 214), (-384, 229), (-389, 240)),
        walk(7.9, courts, (-321, 549), (-342, 557), (-353, 559)),
        # Follow both sidewalks around the second canteen junction.
        walk(5.2, (-340, 584), (-351, 570), (-357, 565), (-367, 564.5), (-390, 564.5)),
        walk(5.1, (-372, 544), (-369, 549), (-374, 551.4), (-390, 551.4)),
        walk(7.2, tennis, (-129, 486), (-109, 478), (-94, 474), (-84, 467), (-79, 462)),
        walk(5.1, (-91, 461), (-83, 470), (-71, 480), (-55, 488)),
        walk(4.8, (-85, 444), (-74, 458), (-64, 466), (-53, 472)),
        walk(4.8, (-146, 489), (-156, 482), (-182, 481), (-202, 482), (-209, 470)),
        walk(5.2, (-162, 482), (-129, 482), (-104, 475)),
        walk(5.4, (-267, 157), (-252, 153), (-228, 148), (-218, 162), (-210, 177)),
        walk(5.4, (-311, 182), (-317, 199), (-322, 218), (-331, 226)),
        walk(4.5, (-191, 133), (-189, 153), (-199, 168)),
    ]
    # Broad paved strips parallel to the two feeder roads, with gaps only at
    # kerb drops. They continue underneath the high part of the south span.
    for i, center, half in [(7, (-352, 559), 35), (6, (-79, 462), 30)]:
        g, w = roads[i]
        q = g.project(Point(center))
        paths.append(line(substring(g, q - half, q + half), w + 8.6))
    for i, length in ((7, 109), (9, 105)):
        g, w = roads[i]
        seg = substring(g, 0, length) if i == 9 else substring(g, g.length - length, g.length)
        paths.append(line(seg, w + 8.9))
    for x, y, a, w in entrances():
        paths.append(rect(x, y, 8.4, w + 16, a))
    paths.append(P([(-236, 151), (-219, 144), (-193, 134), (-191, 167), (-228, 167)]))
    return join(paths).buffer(1.6).buffer(-1.6).simplify(0.065)


def dropped_kerbs(m):
    slope = Mesh("street/天桥坡口")
    for x, y, a, w in [*entrances(), plaza_exit()]:
        B = m.frame(x, y, a)
        single = (x, y, a, w) == plaza_exit()
        # A single crossing over the side street only. Follow the actual
        # kerb where the feeder road starts to flare at the junction.
        if not single:
            for j in range(-4, 5):
                B(0, j * (w - 0.9) / 8, 0.034, 4.13, 0.44, 0.012, "ebe8d8")
            if y > 400:
                for side in (-1, 1):
                    B(side * 3.12, -side * w * 0.25, 0.032, 0.25, w * 0.48, 0.014, "efece1")
        for side in ([1] if single else [-1, 1]):

            def point(u, v, z=0):
                X, Y = xy(u, side * (w / 2 + v), a)
                return (x + X, y + Y, z)

            for u, v in [(-2.7, -2), (-2, 2), (2, 2.7)]:
                slope.quad(
                    point(u, -0.13, 0.185 if u == -2.7 else 0.004),
                    point(v, -0.13, 0.185 if v == 2.7 else 0.004),
                    point(v, 2.4, 0.191),
                    point(u, 2.4, 0.191),
                    "c5c3b9",
                )
            B(0, side * (w / 2 + 2.73), 0.19, 4.2, 0.53, 0.018, "c1a46b")
            for i in range(-12, 13):
                for j in (-1, 0, 1):
                    B(i * 0.162, side * (w / 2 + 2.73) + j * 0.156, 0.208, 0.07, 0.07, 0.012, "d0b37d")


def approaches():
    m = Mesh("street/天桥桥头")
    clean = paving().difference(join([drive.buffer(0.218), kerb_cuts(), *blocks]))
    # The round bed at the gym fork is visible in the school panorama.
    bed = disk(-210.6, 119.5, 3.42, 20)
    clean = clean.difference(bed)
    ground_keep.extend([clean, bed, kerb_cuts()])
    m.skin(clean, 0.188, "c9c6bc", 0.01, "aba89e")
    m.skin(clean.difference(clean.buffer(-0.29)), 0.196, "a7a79e")
    m.skin(bed, 0.47, "b2aba1", 0.03)
    m.skin(bed.buffer(-0.31), 0.59, "668743", 0.465)
    from wings import court_plants

    court_plants.append((-210.6, 119.5, 0.55, 3.15, 1))
    dropped_kerbs(m)
    north_edges(m, clean)
    # The D4 end has its own raised paving and transverse steps.
    # At the gym the two low tiled beds flank the level mouth of the ramp.
    for side in (-1, 1):
        corners = [southXY(u, side * t) for u, t in [(0, 4.3), (0, 6.35), (1.08, 6.35), (1.08, 4.3)]]
        planter = P(corners)
        m.skin(planter, 0.59, "c6c1b3", 0.19)
        m.skin(planter.buffer(-0.105), 0.63, "668743", 0.59)
        x, y = planter.centroid.coords[0]
        court_plants.append((x, y, 0.61, 1.31, 1))
    for fn, s, d in [
        (southXY, 0, -1),
        (northXY, north_start, -1),
        (northXY, north_foot, 1),
    ]:
        x, y = fn(s, 0)
        X, Y = fn(s + d * 0.1, 0)
        a = atan2(Y - y, X - x)
        B = m.frame(x, y, a)
        # Cut paving bands to the apron outline. Keep all lines out of tarmac.
        for q in [0.13, 0.29, 2.1, 4.1, 6.1, 8.1]:
            dx, dy = xy(q, 0, a)
            m.skin(rect(x + dx, y + dy, 0.085, 9.8, a).intersection(clean), 0.201, "958e83")
        for side in (-1, 1):
            for i in range(3):
                B(0.32 + i * 0.57, side * 3.57, 0.192, 0.54, 0.31, 0.024, "727975")
                for k in range(6):
                    B(0.13 + i * 0.57 + k * 0.072, side * 3.57, 0.216, 0.027, 0.23, 0.006, "363e43")
            B(0.17, side * 4.08, 0.19, 0.35, 0.41, 0.31, "b7b6ae")
    # Paved maintenance strips along the boulevard, on the outside of each
    # carriageway. Avoid painting across the two flared street mouths.
    g, w = roads[5]
    for center in [(-294, 151), (-233, 517)]:
        q = g.project(Point(center))
        seg = substring(g, q - 41, q + 41)
        for side in (-1, 1):
            edge = seg.offset_curve(side * (w / 2 + 2.1))
            path = line(edge, 3.7).difference(join([drive.buffer(0.23), clean]))
            m.skin(path, 0.157, "bdbcb7", 0.036)
            ground_keep.append(path)
            for u in np.arange(1.6, edge.length - 1, 4.1):
                a = edge.interpolate(u)
                b = edge.interpolate(u + 0.05)
                m.skin(
                    rect(a.x, a.y, 0.065, 3.71, atan2(b.y - a.y, b.x - a.x)).intersection(path),
                    0.163,
                    "999990",
                )


def north_edges(m, clean):
    # The brick apron fans into the pale court path. Cut the joints at the
    # plaza outline, without crossing the entrance to the stair flights.
    plaza = clean.intersection(
        P([northXY(s, t) for s, t in [(133, -4), (183, -4), (183, 16), (114, 16), (114, 4.3), (133, 4.3)]])
    )
    m.skin(plaza, 0.202, "bfad9b")
    for a, b in [((s, -4), (s, 16)) for s in range(115, 184, 3)] + [
        ((114, t), (183, t)) for t in range(-4, 17, 3)
    ]:
        m.skin(line(L([northXY(*a), northXY(*b)]), 0.049).intersection(plaza), 0.207, "9d8d7e")
    # A green see-through fence follows the east verge. Leave the west
    # footway clear under the paired columns. The hydrant is at the kerb.
    for a, b in [(37, 48), (86, 99)]:
        apron = P([northXY(s, t) for s, t in [(a, -6), (a, 6), (b, 6), (b, -6)]])
        ground_keep.append(apron)
        if a > 80:
            m.skin(apron, 0.153, "b29a87", 0.014)
            for s in np.arange(86, 99, 1.25):
                m.skin(line(L([northXY(s, t) for t in [-6, 6]]), 0.034), 0.159, "967969")
    g, w = roads[5]
    q = g.project(Point(northXY(67, 0)))
    edge = substring(g, q - 24, q + 25).offset_curve(-w / 2 - 4.5)

    def pt(u, z):
        return (*edge.interpolate(u).coords[0], z)

    green = "287860"
    n = ceil(edge.length / 2.8)
    for i in range(n):
        a, b = edge.length * i / n, edge.length * (i + 1) / n
        m.beam(pt(a, 0.02), pt(a, 1.43), 0.057, 0.057, green, 6)
        for z in [0.28, 1.14, 1.34]:
            m.beam(pt(a, z), pt(b, z), 0.022, 0.022, green, 5)
        for u in np.linspace(a, b, 12)[1:-1]:
            m.beam(pt(u, 0.22), pt(u, 1.37), 0.011, 0.011, green, 4)
    m.beam(pt(edge.length, 0.02), pt(edge.length, 1.43), 0.057, 0.057, green, 6)
    # The white low hoops separate the narrow outer lane on the west.
    rail = substring(g, q - 24, q + 24).offset_curve(w / 2 - 2.95)

    def hoop(u, z):
        return (*rail.interpolate(u).coords[0], z)

    n = ceil(rail.length / 2.7)
    for i in range(n):
        a, b = rail.length * i / n, rail.length * (i + 1) / n
        m.beam(hoop(a, 0), hoop(a, 0.79), 0.049, 0.049, "e5e7de", 6)
        for z in (0.15, 0.56):
            m.beam(hoop(a, z), hoop(b, z), 0.03, 0.03, "d6dcd6", 5)
        for k in range(6):
            u = a + (b - a) * (k + 0.5) / 6
            m.pipe(
                [
                    hoop(u + dx, z)
                    for dx, z in [(-0.16, 0.15), (-0.16, 0.60), (0, 0.72), (0.16, 0.6), (0.16, 0.15)]
                ],
                0.017,
                "edf0e9",
                4,
            )
    m.beam(hoop(rail.length, 0), hoop(rail.length, 0.79), 0.049, 0.049, "e5e7de", 6)
    x, y = northXY(81.4, -1.1)
    for z, h, r in [(0, 0.25, 0.16), (0.25, 0.58, 0.102), (0.83, 0.08, 0.159), (0.91, 0.08, 0.083)]:
        m.beam((x, y, z), (x, y, z + h), r, r, "ae3829", 9)
    m.beam((x, y - 0.22, 0.65), (x, y + 0.22, 0.65), 0.083, 0.083, "982c24", 8)
