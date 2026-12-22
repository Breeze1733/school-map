"""Street photographs and source geometry. Measurements here are visual estimates."""

from terrain import *

ivory = "e6e3db"
grey = "777d7e"
steel = "3c5052"
rust = "b76b4e"


def concert(m):
    # The drum tapers towards the foot, with full-height slits rather than ribbon glazing.
    def at(u, z, e=0):
        x, y = xy((23 + 0.167 * z + e) * cos(u), (15 + 0.167 * z + e) * sin(u), radians(27))
        return (-120 + x, -6 + y, z)

    def panel(a, b, z, Z, c, e=0):
        m.quad(at(a, z, e), at(b, z, e), at(b, Z, e), at(a, Z, e), c)

    for i in range(74):
        a = i * tau / 74
        b = (i + 1) * tau / 74
        # Leave real voids in the panel courses; return reveals to recessed glazing.
        cuts = ((a, a + 0.027), (a + 0.05, b))
        for j in range(12):
            z = j * 1.15
            Z = z + 1.15
            for l, r in cuts if j in (2, 4, 5, 6, 7, 8) else [(a, b)]:
                c = ["ad6341", "b26845", "b96d48", "b66d4b"][(i + 7 * j + int(sin(i * 7 + j) * 12)) % 4]
                panel(l, r, z, Z, c)
                panel(l, r, z, z + 0.023, "874331", 0.012)
                panel(l, r, Z - 0.022, Z, "c1815d", 0.011)
                panel(l, l + 0.0011, z, Z, "894634", 0.015)
            panel(a, a + 0.0015, z, Z, "874830", 0.019)
        for z, Z in [(4.6, 10.35), (2.3, 3.45)]:
            l, r = a + 0.027, a + 0.05
            for t in (l, r):
                m.quad(at(t, z), at(t, Z), at(t, Z, -0.325), at(t, z, -0.325), "814331")
            for h in (z, Z):
                m.quad(at(l, h), at(l, h, -0.33), at(r, h, -0.33), at(r, h), "985039")
            panel(l, r, z, Z, "262d2d", -0.32)
            panel(l + 0.002, r - 0.002, z + 0.075, Z - 0.089, "304957", -0.31)
            for h in np.arange(z + 0.04, Z, 1.92):
                panel(l, r, h, h + 0.044, "171f23", -0.295)
            panel(l, l + 0.0018, z, Z, "cd8760", 0.011)
        panel(a, b, 13.8, 14.12, "b2734f", 0.02)
        panel(a, b, 14, 17.4, "d5d0c6", -4.4)
        panel(a, a + 0.003, 14, 17.4, "898077", -4.37)
        panel(a, b, 15.8, 15.86, "aca092", -4.36)
        panel(a, b, 17.4, 17.68, "57433b", -4.24)
        panel(a, b, 17.68, 17.78, "ac7457", -4.18)
        for z in [14.18, 15.06, 16.63, 17.33]:
            panel(a, b, z, z + 0.029, "918b80", -4.35)
        m.quad(at(a, 14.12), at(b, 14.12), at(b, 14.12, -0.47), at(a, 14.12, -0.47), "d49672")
    for z, r, c in [(14.11, 0, "975539"), (17.67, -4.2, "887b71")]:
        m.skin(P([at(i * tau / 74, z, r)[:2] for i in range(74)]), z, c)
    # Narrow summit seam and transverse roof joints visible from above.
    cap = P([at(i * tau / 74, 17.67, -4.25)[:2] for i in range(74)])
    for v in np.arange(-12.5, 13, 0.89):
        x, y = xy(0, v, radians(27))
        m.skin(rect(-120 + x, -6 + y, 48, 0.048, radians(27)).intersection(cap), 17.689, "766960")
    for u in np.arange(-21, 22, 2.5):
        x, y = xy(u, 0, radians(27))
        m.skin(rect(-120 + x, -6 + y, 0.058, 30, radians(27)).intersection(cap), 17.694, "746659")
    m.skin(rect(-120, -6, 42, 0.39, radians(27)).intersection(cap), 17.77, "a7947e", 17.7)
    for i in (26, 38, 51):
        a = i * tau / 74
        u, v, z = at(a, 0, 0.2)
        B = m.frame(u, v, atan2(15 * cos(a), -23 * sin(a)) + radians(27))
        B(0, -0.12, 0.16, 3.39, 0.54, 3.48, "462f28")
        for t in (-1.58, 1.58):
            B(t, -0.392, 0.16, 0.153, 0.52, 3.48, "613722")
        B(0, -0.51, 3.6, 3.39, 0.52, 0.182, "713a26")
        B(0, -0.43, 0.16, 3.08, 0.23, 3.413, "915334")
        B(0, -0.58, 0.16, 0.047, 0.09, 3.25, "50322b")
        for j in range(8):
            B(0, -0.589, 0.29 + 0.39 * j, 3.08, 0.044, 0.022, "703927")
        for t in (-0.134, 0.134):
            B(t, -0.675, 1.04, 0.045, 0.062, 0.88, "998976")
        B(0, -1.44, 0.04, 4.5, 2.3, 0.19, "c2bcb1")


def auditorium(m):
    # Turquoise glazed corner and brick shaft at the inside of the south elevation.
    B = m.frame(81.19, 50.4, 0)
    B(0, 1.92, 0.16, 5.22, 5.14, 21.51, rust)
    B(-1.89, -0.82, 0.13, 1.96, 0.58, 20.2, "2c6872")
    B(-2.81, 0.41, 0.13, 0.24, 2.84, 20.2, "2c6872")
    for z in np.arange(0.21, 20.42, 1.56):
        B(-1.89, -1.15, z, 2.04, 0.096, 0.088, steel)
        B(-2.95, 0.38, z, 0.095, 3.1, 0.088, steel)
    for t in (-2.84, -1.91, -0.94):
        B(t, -1.15, 0.16, 0.082, 0.091, 20.2, steel)
    for t in (-0.74, 0.44, 1.54):
        B(-2.96, t, 0.16, 0.072, 0.074, 20.2, steel)
    B(0.95, -0.733, 17.67, 2.77, 0.3, 0.84, "365461")
    for t in (6.35, 10.52, 14.7, 18.86):
        B(0.24, -0.69, t, 4.61, 0.084, 0.046, "905c49")
    for x in np.arange(84.5, 113, 2.76):
        m.cuboid(x, 53.412, 2.43, 0.077, 0.22, 5.24, steel)
        m.cuboid(x, 53.77, 7.71, 0.054, 0.19, 8.9, "914f3a")
    # Mullions follow the curved side of the pond, not a single planar strip.
    shell = chain(63801, 63807)
    facade = shell.exterior.intersection(box(47, 42, 78.68, 54))
    for curve in sh.get_parts(facade):
        if curve.length < 0.31:
            continue
        for t in np.linspace(0.05, curve.length - 0.05, max(2, round(curve.length / 1.51))):
            pt = curve.interpolate(t)
            q = curve.interpolate(t + 0.034)
            a = atan2(q.y - pt.y, q.x - pt.x)
            F = m.frame(pt.x, pt.y, a)
            # Direction of the polygon boundary varies with the source drawing.
            sign = 1 if shell.contains(Point(pt.x - 0.2 * sin(a), pt.y + 0.2 * cos(a))) else -1
            F(0, -sign * 0.338, 2.35, 0.076, 0.24, 5.37, steel)
            F(0, -sign * 0.059, 7.65, 0.034, 0.084, 12.59, "8e503f")
            F(0, -sign * 0.071, 0.36, 0.038, 0.12, 1.98, "934d35")
    for x in (64.32, 69.51, 74.92):
        for z in (9.47, 10.79, 12.11):
            m.cuboid(x, 43.99 if x > 67 else 44.83, z, 0.29, 0.47, 1.23, "32494f")
    for s in (-1, 1):
        B(2.39 * s, -0.72, 0.29, 0.074, 0.127, 21.23, "935440")
    for u in (-0.68, 1.53):
        B(u, -0.757, 2.12, 0.49, 0.18, 4.27, "30464b")
    for z in np.arange(2.15, 6.52, 0.76):
        B(1.53, -0.862, z, 0.57, 0.073, 0.071, steel)
    # Square stone perimeter and narrow planted border.
    p = box(84, 47, 111, 49.1).difference(water)
    m.skin(p, 0.49, "bdb6a5", 0.012)
    m.skin(p.buffer(-0.22), 0.91, "537634", 0.46)
    ground_keep.append(p)


def east_crossing():
    # View looking north. Sidewalk and two crossings straddle the junction with R09.
    m = Mesh("street/体育馆与教学区路口")
    g, w = roads[6]

    def frame(t):
        x, y = g.interpolate(t).coords[0]
        X, Y = g.interpolate(t + 0.7).coords[0]
        return m.frame(x, y, atan2(Y - y, X - x))

    for y in (107.9, 125.7):
        t = g.project(Point(-106, y))
        B = frame(t)
        for j in range(-4, 5):
            B(0, j * 0.951, 0.047, 3.42, 0.47, 0.022, "ebe9d8")
        sign = 1 if y > 116 else -1
        B(sign * 2.87, sign * 2.06, 0.045, 0.224, 4.09, 0.031, ivory)
    for side, y in [(-1, 100.2), (1, 133)]:
        B = frame(g.project(Point(-108, y)))
        u = 2.04 * side
        B(0.13 * side, u, 0.06, 3.07, 0.189, 0.02, ivory)
        for sign in (-1, 1):
            B(-1.04 * side, u + sign * 0.246, 0.062, 1.06, 0.205, 0.018, ivory, side * sign * 0.49)
        B(-0.17, u + 0.43 * side, 0.061, 0.186, 0.91, 0.017, ivory)
        for sign in [-1, 1]:
            B(-0.16 + sign * 0.23, u + 0.72 * side, 0.063, 0.87, 0.161, 0.017, ivory, side * sign * -0.86)
    path0 = substring(g, g.project(Point(-113, 84)), g.project(Point(-105, 113)))
    strip = line(path0.offset_curve(-5.73), 1.8).difference(drive)
    m.skin(strip, 0.167, "a35b53", 0.121)
    ground_keep.append(strip)
    for t in [6, 18]:
        B = frame(g.project(path0.interpolate(t)))
        for j in [-0.68, 0.68]:
            u, v = g.interpolate(g.project(path0.interpolate(t)) + j).coords[0]
            a, b = g.interpolate(g.project(path0.interpolate(t)) + j + 0.05).coords[0]
            x, y = xy(0, -5.74, atan2(b - v, a - u))
            wheel = disk(u + x, v + y, 0.34)
            m.skin(wheel.difference(wheel.buffer(-0.061)), 0.188, ivory)
        B(0, -5.74, 0.18, 1.28, 0.064, 0.018, ivory)
        B(0.09, -5.74, 0.18, 0.079, 0.72, 0.018, ivory)
    # Leave the sightline to the two zebras open. In the photo, trees sit in side planters.
    ground_keep.extend([box(-117, 84, -110, 103), box(-103, 109, -96, 121)])
    for x, y in [(-94.8, 108.9), (-95, 123.1), (-118.75, 106.6)]:
        p = disk(x, y, 2.23).difference(drive)
        m.skin(p, 0.421, "b1aa98", 0.11)
        m.skin(p.buffer(-0.22), 0.57, "537634", 0.412)
        ground_keep.append(p)
        from wings import court_plants

        court_plants.append((x, y, 0.58, 6.05 if x < -110 else 5.86, 11))
    # Denser edge along the west pavement and a separate pocket behind the cycle lane.
    for x, y, r, k in [
        (-116.4, 98.5, 5.83, 3),
        (-122.91, 100.47, 6.31, 0),
        (-119.48, 91.86, 5.04, 3),
        (-125.83, 108.21, 5.41, 10),
        (-113.38, 136.65, 4.77, 3),
        (-99, 136, 5.18, 3),
        (-96.2, 144, 5.44, 10),
    ]:
        if drive.distance(Point(x, y)) < 1.18:
            continue
        court_plants.append((x, y, 0.2, r, k))
        bed = disk(x, y, 1.11)
        m.skin(bed, 0.197, "756147", 0.134)
        ground_keep.append(bed)
    B = frame(g.project(Point(-109, 100.42)))
    B(0, 2.14, 0.071, 2.77, 0.166, 0.022, ivory)
    for s in (-1, 1):
        B(-0.89, 2.14 + s * 0.22, 0.073, 1.13, 0.182, 0.023, ivory, s * 0.47)
    edge = path0.offset_curve(-6.55)
    m.skin(line(edge, 0.081), 0.184, ivory)


def sports_edges():
    m = Mesh("sport/围网与灯杆")
    net = Mesh("net/运动场围网")

    def fence(g, h):
        n = max(1, round(g.length / 3.25))
        points = [g.interpolate(t).coords[0] for t in np.linspace(0, g.length, n + 1)]
        for x, y in points:
            m.beam((x, y, 0.02), (x, y, h + 0.11), 0.064, 0.058, "263b38", 6)
        for a, b in zip(points, points[1:]):
            for z in (0.18, h):
                m.beam((*a, z), (*b, z), 0.046, 0.046, "304843", 5)
            net.quad((*a, 0.18), (*b, 0.18), (*b, h), (*a, h), "304844")

    # BV1A7SoYaE9J, 03:07-03:12. The high green backstop follows
    # the four court baselines south of the stairs, not the stair rail.
    from bridges import court_fence, northXY

    fence(L([northXY(107.5, court_fence), northXY(182.2, court_fence)]), 4.8)

    from sports import tracks

    for x, y, a, half, radius, side, key in tracks:

        def pt(u, v):
            dx, dy = xy(u, v, a)
            return (x + dx, y + dy)

        def perimeter(s, t):
            return L([pt(50.8 * cos(v), s * half + 50.8 * sin(v)) for v in t])

        for s in (-1, 1):
            for start, end in [(0.017, 0.46), (0.52, 0.976)]:
                p = perimeter(s, np.linspace(start * s * pi, end * s * pi, 62))
                # Follow the extended sprint apron, keeping openings at each end.
                if start < 0.1 and side == 1:
                    p = L(
                        [pt(50.8, s * (half + 0.86)), pt(50.8, s * 74), pt(39, s * 74)] + list(p.coords)[32:]
                    )
                elif end > 0.9 and side == -1 and s == 1:
                    p = L(list(p.coords)[:30] + [pt(-39, 74), pt(-49, 74)])
                for q in sh.get_parts(p.difference(drive.buffer(0.44))):
                    if q.length > 1.4:
                        fence(q, 3.28)
            if x < -300 or s == 1:
                for start, end in [(-half, -3), (3, half)]:
                    seg = L([pt(s * 50.8, start), pt(s * 50.8, end)])
                    for q in sh.get_parts(seg.difference(drive.buffer(0.44))):
                        if q.length > 1.4:
                            fence(q, 3.28)

    def light(x, y):
        if drive.distance(Point(x, y)) < 0.62:
            return
        m.beam((x, y, 0.13), (x, y, 11.62), 0.121, 0.078, steel, 8)
        m.cuboid(x, y, 11.57, 1.63, 0.16, 0.11, steel)
        for s in (-1, 1):
            m.cuboid(x + s * 0.53, y, 11.67, 0.54, 0.47, 0.51, steel)
            m.cuboid(x + s * 0.53, y - 0.245, 11.71, 0.47, 0.055, 0.39, ivory)
        ground_keep.append(disk(x, y, 1.19))

    for indices in [[45362, 45278, 45026, 45110, 45194], [44173, 43669, 43753, 43837], [44005, 44089, 43921]]:
        pts = [L(points(i)).centroid for i in indices]
        left = min(pts, key=lambda p: p.x)
        right = max(pts, key=lambda p: p.x)
        for s in (-1, 1):
            dx, dy = xy(0, s * 15.32, 0.21)
            for p in (left, right):
                light(p.x + dx, p.y + dy)
            if (indices[0] == 45362 and s < 0) or (indices[0] == 44005 and s > 0):
                fence(L([(p.x + dx, p.y + dy) for p in (left, right)]), 3.66)


SECOND_CENTRE = (-290.02, 564.05)
SECOND_ANGLE = -0.435


def second_xy(u, v):
    x, y = xy(u, v, SECOND_ANGLE)
    return SECOND_CENTRE[0] + x, SECOND_CENTRE[1] + y


def second(m):
    # South face from the 2014 school photo. Left stair climbs eastwards towards the terrace.
    X, Y = SECOND_CENTRE
    a = SECOND_ANGLE
    B = m.frame(X, Y, a)

    def at(u, v, z):
        x, y = xy(u, v, a)
        return (x + X, y + Y, z)

    apron = rect(*at(1, -7, 0)[:2], 43, 14, a).difference(drive)
    m.skin(apron, 0.258, "bba999", 0.057)
    ground_keep.append(apron)
    for t in range(-10, 11):
        B(2 * t, -7, 0.26, 0.041, 13.92, 0.013, "9a9488")
    B(-14.72, -1.48, 0.18, 10.21, 3.42, 20.74, "b46949")
    B(-14.72, -1.48, 20.93, 10.44, 3.66, 0.19, ivory)
    B(-18.36, -3.29, 0.23, 3.28, 0.34, 16.22, "2c6872")
    B(-19.92, -1.71, 0.23, 0.31, 3.47, 16.22, "2c6872")
    for z in np.arange(0.26, 16.7, 1.36):
        B(-18.36, -3.47, z, 3.43, 0.14, 0.079, steel)
        B(-20.13, -1.77, z, 0.118, 3.52, 0.078, steel)
    for u in (-19.96, -18.4, -16.71):
        B(u, -3.51, 0.26, 0.09, 0.15, 16.42, steel)
    for side in (-1, 1):
        B(-18.32, -1.74, 16.58 + 0.28 * side, 3.99, 4.14, 0.19, ivory)
    for j in range(1, 5):
        B(-13.11, -3.21, 3.86 * j, 6.91, 0.074, 0.064, "8d533e")
    B(-13.14, -3.2, 17.81, 3.71, 0.21, 1.76, "af694b")
    B(4.91, -0.95, 0.17, 29.16, 1.28, 15.32, "b46b4a")
    B(-4.31, -1.74, 0.27, 10.3, 0.29, 13.31, "294659")
    for u in np.arange(-9, 1, 1.41):
        B(u, -1.91, 0.21, 0.127, 0.12, 13.44, steel)
    for z in [2.26, 5.16, 7.65, 10.02, 12.41, 13.56]:
        B(-4.27, -1.88, z, 10.58, 0.46, 0.105, steel)
    for z in (5.1, 10.08, 13.64):
        B(-4.29, -1.98, z, 10.77, 1.08, 0.39, ivory)
    for u in (-8.7, -4.25, 0.49):
        B(u, -1.97, 5.2, 0.38, 0.47, 8.54, ivory)
    for u, w in [(5.4, 6.65), (12.5, 3.45), (17.07, 3.12)]:
        B(u, -1.71, 0.28, w, 0.36, 12.57, "294659")
        for j in np.linspace(-w * 0.5, w * 0.5, 5):
            B(u + j, -1.97, 0.29, 0.084, 0.142, 12.61, steel)
        for z in [2.23, 3.94, 5.27, 7.69, 10.19, 11.85]:
            B(u, -1.97, z, w, 0.11, 0.108, steel)
        B(u, -1.94, 5.19, w, 0.82, 0.63, ivory)
    B(5.34, -3.17, 5.12, 7.18, 3.78, 0.51, ivory)
    for j in range(6):
        B(5.34, -4.97, 5.67 + 0.168 * j, 7.17, 0.08, 0.071, steel)
    for j in range(5):
        B(1.85 + j * 1.75, -4.97, 5.52, 0.09, 0.088, 1.07, steel)
    # Three white reveals, a handrail return and a sloping rendered stringer.
    for u, w in [(5.4, 6.65), (12.5, 3.45), (17.07, 3.12)]:
        for dx in (-1, 1):
            B(u + dx * w * 0.5, -2.09, 0.284, 0.254, 0.582, 12.69, ivory)
        for z in (5.09, 9.04, 12.72):
            B(u, -2.113, z, w + 0.32, 0.619, 0.251, ivory)
        for x in (u - 0.121, u + 0.121):
            B(x, -2.16, 1.195, 0.038, 0.137, 0.807, "c5cac5")
    B(-1.57, -3.45, 0.23, 3.95, 3.65, 4.97, "eceade")
    for v in (-5.149, -1.855):
        m.quad(at(-13.762, v, 0.233), at(-3.391, v, 0.233), at(-3.391, v, 5.211), at(-13.762, v, 0.37), ivory)
        for z in (0.33, 0.441):
            m.beam(at(-13.73, v, z), at(-3.42, v, z + 4.78), 0.068, 0.067, ivory, 6)
    for j in range(12):
        B(-3.37 + 0.317 * j, -5.093, 5.22, 0.045, 0.052, 1.032, steel)
    for j in range(28):
        B(-13.48 + 0.367 * j, -5.091, 0.53 + 0.17 * j, 0.034, 0.049, 0.96, steel)
    for j in range(29):
        z = 0.43 + 0.166 * j
        u = -13.59 + 0.358 * j
        B(u, -3.47, 0.22, 0.364, 3.18, z - 0.22, "b5b1aa")
        B(u, -3.47, z, 0.37, 3.27, 0.046, "d9d1c5")
        if j % 3 == 0:
            B(u, -5.07, z, 0.078, 0.095, 1.07, steel)
    for z in (0.63, 0.91, 1.19, 1.47):
        m.pipe([at(-13.75, -5.07, z), at(-3.44, -5.07, z + 4.77), at(0.32, -5.07, z + 4.77)], 0.045, steel)
    for j in range(3):
        for k in range(3):
            B(18.22 + j * 0.44, -1.69, 13.45 + k * 0.51, 0.25, 0.16, 0.24, steel)
    u = -21.8
    B(u, -11.03, 0.24, 3.86, 1.77, 0.25, "b8aca0")
    B(u, -11.03, 0.51, 3.71, 1.53, 0.72, "527635")
    from wings import court_plants

    court_plants.append((*at(u, -11.03, 0.6), 2.73, 1))


def medicine(m):
    # Inferred position within B13's sole enclosed light well; see the contractor's bridge photo.
    x = 41.38
    y = -387.11
    for z in (28.79, 32.82, 36.85, 40.88, 44.91):
        for y0 in (-395.64, -378.56):
            m.cuboid(42.71, y0, z, 16.09, 0.53, 1.56, "dcdcd7")
            for dx in (-6, -2, 2, 6):
                m.cuboid(42.71 + dx, y0, z, 1.04, 0.41, 3.92, "d6d6d2")
    m.cuboid(x, y, 36.83, 3.33, 17.86, 3.91, "365461")
    for side in (-1, 1):
        X = x + side * 1.71
        for i in range(21):
            m.cuboid(X, y + (i - 10) * 0.86, 36.82, 0.17, 0.076, 3.99, "33373a")
        for z in (37.99, 40.04):
            m.cuboid(X, y, z, 0.18, 17.66, 0.093, "38393a")
        for Y in (-395.81, -378.38):
            m.cuboid(x, Y, 32.22, 15.65, 0.97, 1.62, ivory)
            m.cuboid(x, Y, 39.83, 15.65, 0.97, 1.62, ivory)
    for z in (36.22, 40.69):
        m.cuboid(x, y, z, 3.71, 18.18, 0.92, "ebece7")
    for y0 in (-363.2, -404.61):
        for x0 in np.linspace(3, 66, 8):
            m.cuboid(x0, y0, 47.87, 0.61, 0.77, 3.04, "b56641")
        m.cuboid(34.44, y0, 50.81, 63.86, 0.89, 0.58, "ae5f40")


def library_back(m, a, b, D, h):
    # Six visible rows across the convex skin. Independent of the interior floor count.
    def band(r, R, z, t, c, start=a, end=b):
        m.skin(arc(0, 0, r, R, radians(start), radians(end), 114), t, c, z)

    band(D - 0.3, D + 0.19, 0.1, h, "b46a4b")
    step = (h - 0.7) / 6
    for j in range(6):
        z = 0.18 + j * step
        band(D + 0.18, D + 0.229, z + 0.22, z + 0.29, "8f513d")
        for i, ang in enumerate(np.linspace(a + 0.69, b - 0.69, 38)):
            B = m.frame(0, 0, radians(ang))
            if 10 <= i < 30 and j < 2:
                B(D + 0.33, 0, z, 0.23, 2.32, step + 0.06, "37616a")
                B(D + 0.49, 0, z, 0.13, 0.114, step, "9ca7a5")
                for dz in (1.64, 4.62):
                    B(D + 0.48, 0, z + dz, 0.12, 2.31, 0.109, "829292")
                if i % 4 == 2:
                    x, y = xy(D + 0.71, 0, radians(ang))
                    m.beam((x, y, z), (x, y, z + step + 0.1), 0.54, 0.54, ivory, 12)
            elif j == 5 and 5 <= i < 13:
                B(D + 0.27, 0, z + 1.38, 0.25, 2.28, 4.08, "3b555d")
                B(D + 0.43, 0, z + 1.38, 0.15, 0.108, 4.12, steel)
                for h0 in (1.42, 2.29, 4.78):
                    B(D + 0.48, 0, z + h0, 0.13, 2.29, 0.088, "657373")
            else:
                B(D + 0.23, 0, z + 1.16, 0.148, 0.76, 3.99, "5c3830")
                B(D + 0.32, 0.064, z + 1.26, 0.107, 0.53, 3.79, "293e45")
                B(D + 0.39, 0.367, z + 1.16, 0.28, 0.125, 4.01, "d28a68")
                B(D + 0.4, 0.064, z + 1.12, 0.29, 0.72, 0.114, "d8b49b")
                B(D + 0.43, -0.261, z + 1.16, 0.32, 0.168, 4.02, "994e39")
                for dz in (1.28, 2.63, 3.72, 5.03):
                    B(D + 0.411, 0.064, z + dz, 0.113, 0.54, 0.049, "45433f")
            for dz in (1.15, 3.16, 5.14):
                B(D + 0.227, 1.1, z + dz, 0.04, 0.039, 1.96, "a45f46")
    for z in (0.19, 0.44, 1.37, 2.93, 3.28, 4.68, 5.19, 5.71):
        band(D + 0.43, D + 0.59, z, z + 0.06, "798887", a + 9.8, b - 7.54)
    for z in (h + 0.88, h + 1.16, h + 1.45):
        band(D + 0.25, D + 0.36, z, z + 0.055, "636665")
    for ang in np.linspace(a + 0.34, b - 0.34, 64):
        m.frame(0, 0, radians(ang))(D + 0.32, 0, h + 0.34, 0.079, 0.082, 1.16, steel)
    band(D + 0.29, D + 1.52, step - 0.68, step + 0.48, ivory, a + 9.8, b - 7.54)
    for ang in np.linspace(a + 0.45, b - 0.45, 11):
        x, y = xy(D - 0.27, 0, radians(ang))
        m.beam((x, y, h + 0.39), (x, y, h + 5.45), 0.44, 0.44, ivory, 16)
    # The open roof grid and the curved coping are built together in library.roof.


def north_approach():
    # E1, R11. The adjacent road and the retaining wall are visible from the NW.
    # Keep the road at datum. Rise to a terrace so the sunken court remains walkable.
    m = Mesh("site/E1北侧院墙")
    walk = Mesh("deck/E1北侧台阶")
    floor = box(147, 781.81, 176.34, 798.36)
    m.skin(floor, 0.23, "b8b3a9", 0.053)
    for i in range(11):
        m.cuboid(148.11 + 2.69 * i, 790, 0.232, 0.047, 16, 0.014, "a5a39b")
    for s in [-1, 1]:
        x = 161.5 + s * 12.62
        m.cuboid(x, 791.07, 0.23, 3.74, 13.98, 1.53, "aa8072")
        m.cuboid(x, 791.07, 1.76, 3.91, 14.07, 0.11, "d5c5b6")
        m.cuboid(x, 791.07, 1.87, 3.3, 13.53, 0.5, "5e753b")
        for d in (-1, 1):
            m.cuboid(x + 1.77 * d, 791.07, 1.82, 0.23, 14.01, 0.72, "9b786a")
        m.cuboid(161.5 + 8.19 * s, 798.61, 0.21, 6.56, 0.71, 2.65, "a48173")
        m.cuboid(161.5 + 8.19 * s, 798.61, 2.86, 6.56, 0.78, 0.14, "d6cbbf")
        m.cuboid(161.5 + 4.94 * s, 799.33, 0.21, 0.56, 3.42, 2.8, "ad8978")
    walk.cuboid(161.5, 801, 0.19, 28.97, 4.55, 1.28, "b4afa3")
    for j in range(9):
        z = 0.372 + j * 0.138
        for y in (795.84 + j * 0.34, 806.15 - j * 0.34):
            walk.cuboid(161.5, y, 0.16, 9.62, 0.345, z - 0.16, "c8c2bb")
            m.cuboid(161.5, y, z, 9.58, 0.064, 0.012, "a69d90")
    for x in (156.91, 166.09):
        for y, d in ((795.84, 1), (806.15, -1)):
            for j in (0, 3, 6, 8):
                m.cuboid(x, y + d * j * 0.34, 0.36 + j * 0.138, 0.066, 0.066, 0.94, steel)
            for z in (0.99, 1.31):
                m.pipe([(x, y, z), (x, y + d * 2.72, z + 1.104)], 0.04, steel)
        m.cuboid(x, 801, 2.4, 0.08, 4.97, 0.071, steel)
    approach = box(157.5, 806.31, 165.5, 826).difference(drive)
    apron = box(140.8, 804, 145.92, 826).difference(drive)
    for p in (approach, apron):
        m.skin(p, 0.217, "cbc8bf", 0.045)
        for y in np.arange(807, 825, 1.76):
            m.cuboid(p.centroid.x, y, 0.217, p.bounds[2] - p.bounds[0], 0.04, 0.012, "aea79f")
    m.skin(box(139.7, 770, 146.93, 804.09), 0.186, "c8c4bb", 0.057)
    ground_keep.extend([box(139, 781.7, 177, 826), box(139, 770, 147.2, 782)])
    # Setback path, separated from R11 by grass. Do not reproduce temporary works.
    line0 = L([(179, 800), (213, 822.7), (250, 824.8), (285, 844.1), (337, 844.1), (383, 844.1), (422, 818)])
    p = line(line0, 3.49).difference(drive).difference(join(blocks).buffer(0.53))
    m.skin(p, 0.192, "c8c7bd", 0.04)
    ground_keep.append(p)
    # Break up the flat paved area between the terrace and the boundary road.
    for b in [
        box(146.12, 803.51, 157.33, 825.37),
        box(165.67, 803.51, 177.93, 825.37),
        P([(176.72, 785), (209, 807.87), (209, 816.18), (176.72, 795.51)]),
        P([(181, 805.51), (204, 821.8), (204, 825.83), (181, 825.16)]),
    ]:
        lawn = (
            b.difference(drive.buffer(0.34)).difference(p.buffer(0.16)).difference(join(blocks).buffer(2.43))
        )
        m.skin(lawn, 0.257, "78904e", 0.107)
        m.skin(lawn.buffer(-0.41), 0.283, "779348", 0.248)
    for s in (150.4, 172.3):
        for y in (808.85, 817.37, 823.61):
            m.cuboid(s, y, 0.15, 0.26, 0.26, 1.08, steel)
            m.cuboid(s, y, 1.23, 0.28, 0.28, 0.17, "ece9dd")
            m.cuboid(s, y, 1.4, 0.33, 0.33, 0.071, steel)
