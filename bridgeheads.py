"""Aprons, roadside paving and flush kerbs at the two campus footbridges."""

from terrain import *
from bridges import northXY, north_foot, north_start, southXY


# The short zebra crossings stop at the two sides of the ring road.
# Distances are along the respective campus streets, from the junction.
def entrances():
    for index, distance in ((7, 22), (9, 24)):
        street, w = roads[index]
        s = distance if index == 9 else street.length - distance
        x, y = street.interpolate(s).coords[0]
        X, Y = street.interpolate(s + 0.5).coords[0]
        yield x, y, atan2(Y - y, X - x), w


def kerb_cuts():
    return join(rect(x, y, 5.4, w + 4.8, a) for x, y, a, w in entrances())


def paving():
    # The side towards the gym widens past the abutment. Keep the central
    # planter and direct the two forks to opposite sides of the same crossing.
    east = southXY(0, 0)
    west = southXY(139.78, 0)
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
    nw = P(
        [northXY(north_foot - 2, t) for t in (-5, 5)] + [(-276, 555), (-321, 572), (-336, 556), (-314, 542)]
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
        walk(6.8, courts, (-321, 549), (-342, 557), (-357, 558)),
        walk(6.6, tennis, (-129, 483), (-108, 474), (-99, 466)),
        walk(4.8, (-146, 489), (-156, 482), (-182, 481), (-202, 482), (-209, 470)),
        walk(5.2, (-162, 482), (-129, 482), (-104, 475)),
        walk(5.4, (-267, 157), (-252, 153), (-228, 148), (-218, 162), (-210, 177)),
        walk(5.4, (-311, 182), (-317, 199), (-322, 218), (-331, 226)),
        walk(4.5, (-191, 133), (-189, 153), (-199, 168)),
    ]
    # Broad paved strips parallel to the two feeder roads, with gaps only at
    # kerb drops. They continue underneath the high part of the south span.
    for i, length in ((7, 109), (9, 105)):
        g, w = roads[i]
        seg = substring(g, 0, length) if i == 9 else substring(g, g.length - length, g.length)
        paths.append(line(seg, w + 8.9))
    for x, y, a, w in entrances():
        paths.append(rect(x, y, 8.4, w + 16, a))
    paths.append(P([(-236, 151), (-219, 144), (-193, 134), (-191, 167), (-228, 167)]))
    return join(paths).buffer(1.6).buffer(-1.6).simplify(0.065)


def dropped_kerbs(m):
    for x, y, a, w in entrances():
        B = m.frame(x, y, a)
        # A single crossing over the side street only. Follow the actual
        # kerb where the feeder road starts to flare at the junction.
        for j in range(-4, 5):
            B(0, j * 0.94, 0.007, 4.13, 0.44, 0.012, "ebe8d8")
        for side in (-1, 1):

            def point(u, v, z=0):
                X, Y = xy(u, side * (w / 2 + v), a)
                return (x + X, y + Y, z)

            for u, v in [(-2.7, -2), (-2, 2), (2, 2.7)]:
                m.quad(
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
    for fn, s, d in [
        (southXY, 0, -1),
        (southXY, 139.78, 1),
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
