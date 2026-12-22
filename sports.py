from terrain import *

white = "f4f0e4"
steel = "43575e"
fence = "2d5048"


def pool_details(m):
    # The west stands recede northwards. Use the seven measured riser lines.
    for j, index in enumerate(range(48347, 48354)):
        x, y, _, end = L(points(index)).bounds
        m.cuboid(x - 0.4, (y + end) / 2, 0.12, 0.81, end - y, 0.51 + j * 0.39, "b3b2af")
        m.cuboid(x - 0.35, (y + end) / 2, 0.63 + j * 0.39, 0.49, end - y, 0.08, "a97552")
    ground_keep.append(box(-222, 325, -215, 376))
    fine = Mesh("fine/游泳场桁架与扶梯")
    for x in (-198.3, -165.1):
        for side in (-1, 1):
            edge = x + side * 12.5
            for y in (335.1, 355.6, 379.7):
                for offset in (-0.29, 0.29):
                    fine.pipe(
                        [
                            (edge + side * t, y + offset, z)
                            for t, z in [
                                (0.61, 0.29),
                                (0.61, 0.94),
                                (0.52, 1.14),
                                (0.36, 1.22),
                                (-0.25, 1.22),
                                (-0.41, 1.14),
                                (-0.48, 0.92),
                                (-0.48, 0.32),
                            ]
                        ],
                        0.032,
                        "c4c6bc",
                    )
                fine.cuboid(edge - 0.48 * side, y, 0.38, 0.13, 0.62, 0.042, steel)
    # White Y frames and diagonal webs visible across the pool.
    for x in (-181.7, -149.8):
        for side in (-1, 1):
            u = x + side * 2.16
            for k in range(11):
                y = 332.3 + 5 * k
                for direction in (-1, 1):
                    if 0 <= k + direction <= 10:
                        m.beam((u, y, 2.31), (u, y + 1.47 * direction, 3.56), 0.059, 0.048, white)
                if k == 10:
                    continue
                fine.beam((u, y, 3.11), (u, y + 5, 3.11), 0.04, 0.04, white)
                fine.pipe([(u, y + i * 0.625, 3.11 + 0.52 * (i % 2)) for i in range(9)], 0.031, white)


def pool_canopy(m):
    # The western basin has a pale segmented cover in the aerial mosaic.
    # Its depth and the shallow camber are estimated. Leave the eastern basin open.
    def point(j, y):
        return (-198.3 + 1.08 * j, y, 5.61 + 1.69 * (1 - (j / 12) ** 2))

    for j in range(-12, 12):
        for k in range(10):
            y = 331.8 + 5.1 * k
            tone = "c4cbc4" if k % 3 == 1 and j in (-7, -2, 2, 7) else "ebe7dc"
            m.quad(point(j, y), point(j + 1, y), point(j + 1, y + 5.1), point(j, y + 5.1), tone)
    for k in range(11):
        y = 331.8 + 5.1 * k
        m.pipe([point(j, y) for j in range(-12, 13, 2)], 0.092, "bcbcb2")
        for j in (-12, 12):
            x, _, z = point(j, y)
            m.cuboid(x, y, 0.26, 0.145, 0.19, z - 0.26, white)
            m.beam((x, y, 4.35), point(j * 5 / 6, y), 0.069, 0.069, white)


def courts():
    m = Mesh("sport/游泳场")
    tags["游泳场"] = [-181.7, 357.3, 3]
    ground_keep.append(box(-219, 321, -147, 389))
    m.skin(box(-216, 325, -147, 388), 0.26, "d6d5cd", -0.14)
    for x in (-198.3, -165.1):
        g = rect(x, 357.3, 25, 50)
        m.skin(g.buffer(0.74), 0.31, white, 0.27)
        m.skin(g, 0.334, "49b5d2")
        for j in range(10):
            u = x + 2.5 * j - 11.25
            m.cuboid(u, 357.3, 0.335, 0.21, 46, 0.005, "318495")
            for s in (-1, 1):
                m.cuboid(u, 357.3 + s * 23, 0.336, 1.4, 0.21, 0.005, "267491")
                m.cuboid(u, 357.3 + s * 25.49, 0.31, 0.54, 0.52, 0.47, white)
                m.cuboid(u, 357.3 + s * 25.49, 0.78, 0.59, 0.56, 0.078, "437da3")
            if j:
                for k in range(10):
                    m.cuboid(
                        u - 1.25,
                        334.8 + 5 * k,
                        0.33,
                        0.095,
                        4.99,
                        0.071,
                        "d96645" if k in (0, 9) else "fff3c8" if k % 2 else "326e9b",
                    )
    for x, w, c in [(-214, 5, "aa694c"), (-181.7, 5.5, "36948c"), (-149.8, 5.3, "448d88")]:
        for s in (-1, 1):
            for j in range(11):
                m.cuboid(x + s * (w * 0.5 - 0.35), 332.3 + j * 5, 0.2, 0.14, 0.18, 3.4, white)
            m.cuboid(x + s * (w * 0.5 - 0.33), 357.3, 3.43, 0.21, 51, 0.26, white)
        for j in range(10):
            u = x + w * ((j + 0.5) / 10 - 0.5)
            m.cuboid(u, 357.3, 3.58 + 0.58 * (1 - ((u - x) * 2 / w) ** 2), w * 0.1 + 0.02, 51, 0.24, c)
    pool_details(m)
    pool_canopy(m)
    m = Mesh("sport/网球场")
    tags["网球场"] = [-160.8, 436.2, 2]
    net = Mesh("net/球网")

    def screen(x, y, X, Y, z, h):
        net.quad((x, y, z), (x, y, z + h), (X, Y, z + h), (X, Y, z), "7194ad")
        m.beam((x, y, z + h), (X, Y, z + h), 0.043, 0.043, fence)
        n = ceil(hypot(X - x, Y - y) / 3.39)
        for j in range(n + 1):
            u, v = mix((x, y), (X, Y), j / n)
            m.cuboid(u, v, z, 0.097, 0.097, h, fence)

    def tennis(x, y):
        B = m.frame(x, y, 0)
        B(0, 0, 0.014, 19.28, 36.6, 0.19, "609884")
        B(0, 0, 0.203, 10.97, 23.77, 0.021, "3d729c")
        for s in [-1, 1]:
            for w in (4.115, 5.485):
                B(s * w, 0, 0.224, 0.071, 23.84, 0.009, white)
            B(0, s * 11.885, 0.224, 11.05, 0.081, 0.011, white)
            B(0, s * 6.4, 0.224, 8.23, 0.075, 0.009, white)
            B(s * 6.385, 0, 0.2, 0.11, 0.11, 1.1, steel)
        B(0, 0, 0.224, 0.07, 12.8, 0.01, white)
        net.cuboid(x, y, 0.21, 12.77, 0.024, 1, "7194ad")
        B(0, 0, 1.21, 12.8, 0.052, 0.062, white)

    # The hotel courts are a separate, uncovered pair west of the access road.
    main_courts = m
    m = Mesh("sport/酒店室外运动区")
    ground_keep.append(box(-76, 743, -33.7, 821))
    tags["中心酒店网球场"] = [-54, 801, 2]
    for x in (-63.65, -44.35):
        tennis(x, 801)
    for x in (-73.3, -34.7):
        screen(x, 782.7, x, 819.3, 0.16, 3.8)
    for y in (782.7, 819.3):
        screen(-73.3, y, -34.7, y, 0.16, 3.8)
    tags["中心酒店泳池"] = [-54, 761, 1]
    m.skin(rect(-54, 761, 38, 32), 0.195, "ccbea9", 0.03)
    m.skin(rect(-54, 761, 32, 23), 0.22, white, 0.19)
    m.skin(rect(-54, 761, 31, 22), 0.243, "6ab3c1")
    for y in (746, 776):
        for x in range(-69, -36, 5):
            m.cuboid(x, y, 0.2, 2.06, 0.72, 0.25, "e3dfd1")
    for x in (-71, -37):
        for y in (749, 773):
            m.beam((x, y, 0.2), (x, y, 2.3), 0.05, 0.05, steel)
            m.beam((x, y, 2.3), (x, y, 2.64), 1.43, 0.09, "b3b19a")

    m = main_courts
    ground_keep.append(box(-216, 396, -119, 477))
    for y in (416.5, 456.05):
        for x in (-189.45, -170.05, -150.65, -131.35):
            tennis(x, y)
        for x in (-199.1, -160.36, -121.7):
            screen(x, y - 18.3, x, y + 18.3, 0.16, 4.44)
        for Y in (y - 18.3, y + 18.3):
            screen(-199.1, Y, -121.7, Y, 0.16, 4.44)
        for x in [-179.75, -141]:
            for s in [-1, 1]:
                m.cuboid(x + s * 0.81, y, 0.25, 0.48, 5, 0.47, "d7dcdf")
                for t in [-1, 1]:
                    m.cuboid(x + s * 1.32, y + t * 2.32, 0.2, 0.095, 0.095, 2.71, white)
                for j in range(9):
                    m.cuboid(
                        x + s * 0.79 + (j - 4) * 0.181,
                        y,
                        3.16 - 0.022 * (j - 4) ** 2,
                        0.193,
                        5.5,
                        0.132,
                        white,
                    )
    for i in range(17):
        m.cuboid(-200.2 - i * 0.81, 416.5, 0, 0.823, 36.6, 0.66 + 0.39 * i, "9faeab")
    for j in range(7):
        m.cuboid(-213.6, 398.5 + j * 6, 0.17, 0.17, 0.19, 11.2, white)
    m.cuboid(-209, 416.5, 11, 10.2, 37, 0.31, "ad7755")
    # Covered pair at the NE corner. The four southern courts are open.
    y = 456.05
    for x in (-160.3, -140.95, -121.8):
        for j in range(8):
            m.cuboid(x, y - 17.9 + j * 5.11, 0.2, 0.26, 0.28, 7.94, white)
    for x in (-150.55, -131.35):

        def pt(t, Y):
            return (x + 0.8 * (t - 12), y + Y, 8 + 2.37 * (1 - ((t - 12) / 12) ** 2))

        for j in range(24):
            m.quad(pt(j, -18.3), pt(j, 18.3), pt(j + 1, 18.3), pt(j + 1, -18.3), white)
            for Y in (-18.3, 18.3):
                m.beam(pt(j, Y), pt(j + 1, Y), 0.102, 0.102, steel, 5)
    m = Mesh("sport/篮球场")
    tags["南区篮球场"] = [-244, 46, 2]
    tags["生活区篮球场"] = [-316, 517, 2]
    centers = [
        (*L(points(i)).centroid.coords[0], 0.21)
        for i in [43669, 43753, 43837, 43921, 44005, 44089, 44173, 45026, 45110, 45194, 45278, 45362]
    ]
    centers += [
        (x, y, -0.352)
        for x, y in [(-343.06, 526.78), (-325.06, 520.16), (-307.03, 513.52), (-288.95, 506.92)]
    ]
    for x, y, a in centers:
        B = m.frame(x, y, a)
        p = rect(x, y, 15, 28, a)
        ground_keep.append(p.buffer(2.1))
        B(0, 0, 0.013, 16.94 if x < -500 else 17.15, 30.04, 0.112, "c57964")
        B(0, 0, 0.126, 15, 28, 0.017, "489a94")
        m.skin(p.difference(p.buffer(-0.083)), 0.15, white)
        m.skin(disk(x, y, 1.82).difference(disk(x, y, 1.75)), 0.152, white)
        B(0, 0, 0.147, 15, 0.082, 0.01, white)
        for s in [-1, 1]:
            B(0, s * 11.09, 0.144, 4.9, 5.82, 0.006, "bd6957")
            for k in (-1, 1):
                B(k * 2.45, s * 11.09, 0.15, 0.07, 5.82, 0.01, white)
            B(0, s * 8.2, 0.15, 4.9, 0.079, 0.01, white)
            for off, r in [(8.2, 1.8), (12.425, 6.75)]:
                dx, dy = xy(0, s * off, a)
                g = disk(x + dx, y + dy, r, 24)
                m.skin(
                    g.difference(g.buffer(-0.072)).intersection(rect(x, y, 14.9, off * 2, a)), 0.159, white
                )
            B(0, s * 14.68, 0.12, 0.16, 0.18, 3.48, steel)
            B(0, s * 13.87, 3.56, 0.16, 1.61, 0.15, steel)
            B(0, s * 12.99, 2.95, 1.82, 0.105, 1.08, white)
            B(0, s * 12.928, 3.01, 1.7, 0.024, 0.96, "93bcc1")
            dx, dy = xy(0, s * 12.62, a)
            g = disk(x + dx, y + dy, 0.25)
            m.skin(g.difference(g.buffer(-0.036)), 3.21, "c34224", 3.16)

    m = Mesh("sport/C6 南排球场")
    tags["C6 南排球场"] = [-477, 253.96, 2]
    for index in (57926, 57932, 57949):
        x, y = L(points(index)).centroid.coords[0]
        y += 4.48
        B = m.frame(x, y, 0)
        ground_keep.append(rect(x, y, 24.1, 15.1))
        B(0, 0, 0.04, 24.03, 15, 0.132, "b67051")
        g = rect(x, y, 18, 9)
        m.skin(g, 0.18, "487f6a")
        m.skin(g.difference(g.buffer(-0.072)), 0.20, white)
        for u in (-3, 0, 3):
            B(u, 0, 0.19, 0.075, 9, 0.019, white)
        for v in (-5.2, 5.2):
            B(0, v, 0.18, 0.105, 0.105, 2.54, steel)
        net.cuboid(x, y, 1.61, 0.026, 9.98, 1, "7194ad")
        B(0, 0, 2.6, 0.055, 10.5, 0.061, white)

    m = Mesh("sport/宿舍区羽毛球场")
    records = json.loads(Path("source/rackets.json").read_text("utf8"))

    def badminton(x, y, a):
        B = m.frame(x, y, a)
        g = rect(x, y, 7.54, 15.28, a)
        ground_keep.append(g.buffer(0.48))
        m.skin(g, 0.195, "be8272", 0.05)
        B(0, 0, 0.195, 6.1, 13.4, 0.012, "496f99")
        for side in [-1, 1]:
            for w in (2.59, 3.05):
                B(w * side, 0, 0.21, 0.046, 13.44, 0.012, white)
            for d in (1.98, 5.94, 6.7):
                B(0, d * side, 0.21, 6.14, 0.045, 0.012, white)
            B(0, 4.34 * side, 0.21, 0.043, 4.73, 0.012, white)
            B(3.11 * side, 0, 0.2, 0.072, 0.072, 1.55, steel)
        net.cuboid(x, y, 0.98, 6.22, 0.016, 0.77, "7194ad", a)
        B(0, 0, 1.74, 6.28, 0.038, 0.049, white)

    # Low planting along both curved approaches. Use the breaks in the
    # drawn strips beside each court so paths into the courts stay open.
    for index in [56741, *range(56750, 56775, 4), *range(56778, 56807, 4)]:
        near = points(index)
        far = points(index + (4 if index == 56741 else 3))
        bed = P([*near, *reversed(far)])
        m.skin(bed.segmentize(0.8), 0.31, "605e42", 0.12)
        m.skin(bed.buffer(-0.045).segmentize(0.8), 0.89, "678142", 0.29, "425e30")
        ground_keep.append(bed)

    # Narrow planted margins on the court sides of the through path.
    for index, side in [(56738, -1), (56748, 1)]:
        edge = L(points(index))
        strip = edge.buffer(1.5 * side, single_sided=True).difference(border)
        m.skin(strip.segmentize(0.8), 0.125, "788f51", -0.06)
        m.skin(strip.buffer(-0.34).segmentize(0.8), 0.62, "668047", 0.1, "496535")
        ground_keep.append(strip)

    tags["西三门羽毛球场"] = [-555.62, 401.95, 1.7]
    for x in (-566.2, -545.05):
        for y in (393.9, 401.95, 410):
            badminton(x, y, pi / 2)
    for name, y in [
        ("C8 与 C9 间羽毛球场", 401.95),
        ("C9 北羽毛球场", 462.39),
        ("C11 南羽毛球场", 463.65),
        ("C8 南羽毛球场", 344.95),
        ("C7 北羽毛球场", 343.81),
    ]:
        xs = [x for i, x, v, a in records["badminton"] if abs(y - v) < 0.01]
        tags[name] = [float(np.mean(xs)), y, 1.3]
        for x in xs:
            badminton(x, y, 0)

    tags["C10 南乒乓球区"] = [-435.7, 466.69, 1.1]
    for i in range(57360, 57396, 6):
        x, y = L(points(i)).centroid.coords[0]
        g = rect(x, y, 3.98, 7.1)
        ground_keep.append(g.buffer(0.3))
        m.skin(g, 0.166, "ab826a", 0.03)
        B = m.frame(x, y, 0)
        B(0, 0, 0.854, 1.525, 2.74, 0.072, "365e88")
        for s in [-1, 1]:
            B(0.744 * s, 0, 0.927, 0.025, 2.74, 0.006, white)
            B(0, 1.35 * s, 0.927, 1.51, 0.027, 0.006, white)
            for t in (-1, 1):
                B(0.58 * s, 0.96 * t, 0.17, 0.073, 0.07, 0.7, steel)
        B(0, 0, 0.927, 0.029, 2.74, 0.005, white)
        B(0, 0, 0.932, 1.81, 0.023, 0.148, "c5c5be")


# Centres and axes from arc pairs 44928..44938 / 49233..49251.
# x, y, rotation, half straight, inner radius, sprint side, name
tracks = [
    (-218.635, -91.743, 0.2095, 42.2, 36.5, -1, "南区田径场"),
    (-348.16, 401.26, -0.1299, 40, 37.92, 1, "生活区田径场"),
]


def track_site(x, y, a, half, radius, side, key):
    m = Mesh("sport/" + key)
    tags[key] = [x, y, 1]

    def pt(u, v):
        dx, dy = xy(u, v, a)
        return x + dx, y + dy

    def oval(d):
        return L([pt(0, -half), pt(0, half)]).buffer(d, quad_segs=48)

    # The sprints project beyond the tangent of the oval. Keep the white
    # lines continuous where the two lane systems intersect.
    lo, hi = (-half, 72.87) if side < 0 else (-73, 73)
    lanes = 9 if side < 0 else 10
    width = 1.22 if side < 0 else 1.216
    sprint = rect(*pt(side * (radius + lanes * width / 2), (lo + hi) / 2), lanes * width, hi - lo, a)
    pad = oval(50.52).union(sprint.buffer(0.66)).difference(drive)
    ground_keep.append(pad.buffer(0.65))
    m.skin(pad, 0.15, "4f9787")
    outer = 46.26 if side < 0 else 50.08
    m.skin(oval(outer).union(sprint).difference(drive), 0.19, "b45643", -0.04)
    m.skin(oval(radius), 0.213, "659556")
    stripes = []
    for i in range(9):
        d = radius + i * width
        stripes.append(oval(d + 0.074).difference(oval(d)))
    for i in range(lanes + 1):
        stripes.append(rect(*pt(side * (radius + i * width), (lo + hi) / 2), 0.074, hi - lo, a))
    for v in (lo, hi, hi - 100):
        stripes.append(rect(*pt(side * (radius + lanes * width / 2), v), width * lanes, 0.11, a))
    m.skin(join(stripes).intersection(pad), 0.235, white)

    net = Mesh("net/" + key + "球门")
    m.skin(disk(x, y, 0.15), 0.275, white)
    for s in (-1, 1):
        centre = pt(0, s * 41.5)
        arc = disk(*centre, 9.15, 36)
        m.skin(arc.difference(arc.buffer(-0.12)).intersection(rect(x, y, 68, 72, a)), 0.268, white)
        m.skin(disk(*centre, 0.16), 0.27, white)
        for t in (-1, 1):
            corner = disk(*pt(34 * t, 52.5 * s), 1)
            m.skin(corner.difference(corner.buffer(-0.1)).intersection(rect(x, y, 68, 105, a)), 0.27, white)
            front = pt(3.68 * t, s * 52.5)
            rear = pt(3.68 * t, s * 54.41)
            m.beam((*front, 2.73), (*rear, 0.26), 0.055, 0.055, white)
            net.quad((*front, 0.26), (*front, 2.73), (*rear, 0.28), (*rear, 0.26), "9dabaf")
        net.quad(
            (*pt(-3.68, s * 52.5), 2.73),
            (*pt(3.68, s * 52.5), 2.73),
            (*pt(3.68, s * 54.41), 0.26),
            (*pt(-3.68, s * 54.41), 0.26),
            "9dabaf",
        )
    if side < 0:
        for index in (44917, 44892):
            strip = shape(index)
            m.skin(strip, 0.241, "b95e4b")
            m.skin(strip.difference(strip.buffer(-0.065)), 0.26, white)
        for index in (44884, 44915):
            circle = shape(index)
            m.skin(circle, 0.24, "d5cec0")
            m.skin(circle.difference(circle.buffer(-0.11)), 0.258, white)
    return m
