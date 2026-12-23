from terrain import *

specimens = json.loads(Path("source/specimens.json").read_text("utf-8-sig"))
r = random.Random(23048)


def plantings(plant, trees):
    from wings import court_plants
    from dorm_courts import roadside_tree, plant_verges

    for tree in court_plants:
        plant(*tree)
    m = Mesh("planting/广场树池")
    avoid = join(
        [
            *blocks,
            *ground_keep,
            water,
            drive,
            line(promenade, 6.55),
            axial(box(65, -31, 365, 31)),
            box(-17, 115, 17, 387),
            disk(0, 0, 63),
        ]
    )
    sh.prepare(avoid)

    def clear(p):
        return not avoid.intersects(p)

    def sow(x, y, z, radius, k):
        n = len(trees)
        plant(x, y, z, radius, k)
        return n < len(trees)

    for i, x, y, w in specimens["树池"]:
        z = 1.94
        if abs(x * sin(A) - y * cos(A)) < 12.3:
            continue
        a = atan2(y, x)
        m.cuboid(x, y, z, w + 0.26, w + 0.26, 0.39, "c0bbae", a)
        m.cuboid(x, y, z + 0.39, w, w, 0.17, "5a742d", a)
        sow(x, y, z + 0.52, 2.26 if hypot(x, y) < 53 else 3.54, 1)
    m = Mesh("planting/行道树池")
    for kind in ["树冠", "04-名木古树分布"]:
        for i, x, y, w in specimens[kind]:
            if w < 1.82 or not clear(Point(x, y)):
                continue
            sow(x, y, 0.03, w, 11)
    # Species zones are from the campus flower guide. Positions within a zone are inferred.
    zones = [
        (5, (-262, 104), (-222, 115)),
        (5, (-201, -8), (-176, -85)),
        (5, (62, 146), (59, 213)),
        (5, (80, 258), (70, 335)),
        (5, (-214, 318), (-150, 318)),
        (5, (-532, 482), (-525, 537)),
        (5, (-370, 779), (-308, 757)),
        (6, (57, 149), (69, 320)),
        (6, (84, 30), (107, 49)),
        (6, (-207, 516), (-174, 537)),
        (7, (-293, -18), (-272, -163)),
        (8, (345, -103), (388, -40)),
        (8, (81, 260), (81, 338)),
        (8, (-406, 175), (-441, 176)),
        (12, (268, 546), (315, 528)),
    ]
    for kind, (x, y), (X, Y) in zones:
        for t in np.linspace(0, 1, ceil(hypot(X - x, Y - y) / 8)):
            for j in range(18):
                u = x + t * (X - x) + r.uniform(-6, 6)
                v = y + t * (Y - y) + r.uniform(-6, 6)
                if clear(Point(u, v)) and sow(u, v, 0.084, r.uniform(2.67, 4.22), kind):
                    break
    m.skin(disk(-42.2, 343.46, 2.15), 0.54, "899a48", 0.14)
    sow(-42.2, 343.46, 0.54, 4.74, 9)
    # Keep tree pits clear of both ends of each zebra, including junctions
    # without a rectangular tactile pad. Allow room for the landing buffer.
    from roadside import crossing_sites

    approaches = join(rect(x, y, d + 4.6, w + 7, a) for _, x, y, a, w, d in crossing_sites())
    sh.prepare(approaches)
    # Setbacks and spacing by road, seeded so additional layers don't shuffle existing trees.
    count = []
    kerbs = drive.buffer(0.24)
    sh.prepare(kerbs)
    for i, (g, w) in enumerate(roads):
        n = 0
        if i in [24, 25, 26]:
            count.append(n)
            continue
        step = 7.44 if i in (13, 14, 19, 20, 22) else 8.35 if w < 10 else 9.25
        for s in [-1, 1]:
            off = w / 2 + (1.5 if i == 14 else 1.63 if w >= 7 else 1.35)
            for t in np.arange(5.41 + r.uniform(0.1, 1.7), g.length - 4, step):
                a, b = [g.interpolate(t + q).coords[0] for q in [-1.3, 1.3]]
                angle = atan2(b[1] - a[1], b[0] - a[0])
                x, y = g.interpolate(t).coords[0]
                x -= sin(angle) * s * off
                y += cos(angle) * s * off
                v = Point(x, y)
                if not clear(v) or drive.distance(v) < 1.04 or v.distance(water) < 0.68:
                    continue
                if not rim.contains(v) and i > 4:
                    continue
                if i == 3 and abs(t - 476) < 37:
                    continue
                if i == 6 and abs(x * sin(A) - y * cos(A)) < 34 and x > 185:
                    continue
                tree = 10 if i in [5, 7, 13, 14, 19, 20, 21, 22, 31, 32] else r.choice([0, 2, 3, 10])
                radius = r.uniform(4.46, 5.46) if tree == 10 else r.uniform(3.28, 4.71)
                if i == 7 and 518 < y < 549 and s < 0:
                    continue
                if i == 20 and -544 < x < -515 and y < 382:
                    continue
                if i == 14:
                    radius = 5.64 + 0.68 * sin(t * 0.34 + s) + 0.36 * cos(t * 0.84)
                if i in (13, 14, 21, 22, 35, 36, 37, 38, 39, 40):
                    # Vary spacing within the verge without moving roots onto the road.
                    u = x + 0.62 * sin(1.7 * t)
                    v1 = y + 0.48 * cos(0.9 * t + s)
                    if clear(Point(u, v1)) and drive.distance(Point(u, v1)) > 1.07:
                        x, y = u, v1
                if approaches.contains(Point(x, y)) or not sow(x, y, 0.138, radius, tree):
                    continue
                n += 1
                if roadside_tree(x, y):
                    # Court hedges and tree wells share a single cutout.
                    continue
                if i == 14:
                    B = m.frame(x, y, angle)
                    B(0, 0, 0.121, 1.26, 1.22, 0.055, "79654d")
                    for j in range(45):
                        B(
                            r.uniform(-3.2, 3.2),
                            r.uniform(-1.15, 1.15),
                            0.17,
                            r.uniform(0.056, 0.135),
                            0.053,
                            0.008,
                            r.choice(["968055", "9a7746", "5f6332"]),
                            r.random() * pi,
                        )
                elif i > 4 or rim.contains(v):
                    B = m.frame(x, y, angle)
                    # A safe trunk centre does not guarantee clearance at
                    # the corners on a bend. Fit all layers to the same rim.
                    scale = 1.0
                    while kerbs.intersects(rect(x, y, 1.85 * scale, 1.64 * scale, angle)):
                        scale -= 0.05
                        assert scale > 0.5, (x, y)
                    B(0, 0, 0.121, 1.85 * scale, 1.64 * scale, 0.047, "9c9686")
                    B(0, 0, 0.168, 1.62 * scale, 1.4 * scale, 0.013, "746348")
                    if i in [6, 8, 10, 11, 13, 14, 15, 21]:
                        B(0, 0, 0.18, 1.46 * scale, 1.22 * scale, 0.176, "627e34")
        if i == 14:
            # The shelter sits behind the trunks in commons63. Fit them in the strip between it and the kerb.
            for j, x in enumerate([-490, -481.3, -472.05, -462.7, -454.8]):
                y = 553.08 + 0.084 * cos(j)
                if sow(x, y, 0.146, 5.47 + 0.37 * cos(3 * j), 10):
                    n += 1
                    m.cuboid(x, y, 0.119, 1.73, 1.32, 0.052, "79654d")
                    for k in range(25):
                        m.cuboid(
                            x + 1.92 * sin(k * 6.72),
                            y + 0.58 * sin(k * 1.32),
                            0.184,
                            0.105,
                            0.057,
                            0.009,
                            "a17e55",
                            k * 1.1,
                        )
            for s in (-1, 1):
                bed = (
                    line(g.offset_curve(s * (w * 0.5 + 1.54)), 2.6)
                    .difference(drive.buffer(0.22))
                    .difference(join(ground_keep))
                )
                m.skin(bed, 0.167, "79654d", 0.13)
                m.skin(bed.difference(bed.buffer(-0.081)), 0.187, "b8ae9d", 0.16)
        count.append(n)
    plant_verges(m, trees)
    if Path("study").is_dir():
        Path("study/tree-lines.json").write_text(json.dumps(count))
    # Trimmed, layered edge planting on selected park and residential verges.
    for i in [5, 6, 7, 8, 9, 10, 13, 15, 21, 22]:
        g, w = roads[i]
        for s in [-1, 1]:
            bed = line(g.offset_curve(s * (w * 0.5 + 3.47)), 1.67).intersection(landscape).difference(avoid)
            for area in parts(bed):
                if area.area < 7:
                    continue
                h = r.uniform(0.4, 0.69)
                m.skin(area.simplify(0.28), h, r.choice(["527635", "577a31", "456334"]), 0.032)
                m.skin(area.buffer(-0.19, quad_segs=2).simplify(0.18), h + 0.13, "698937", h - 0.01)


def palms():
    # Entrance pairs, pinnate drooping fronds. Fixed geometry, separate from random grove placement.
    m = Mesh("planting/入口棕榈")
    rows = [xy(389 + 7.6 * i, s * (23.2 + i * 1.68), A) for s in [-1, 1] for i in range(3)]
    rows.extend((8.4, y) for y in (155, 181, 211, 235, 283, 310, 338))
    rows.extend(xy(u, s * 25.8, A) for u in (361, 370, 379) for s in (-1, 1))
    rows.extend((-17.44, y + q) for y in (167.54, 255.54, 343.54) for q in (-13.5, 13.5))
    from streetphotos import palms as hotel_palms

    rows.extend(hotel_palms)
    for n, (x, y) in enumerate(rows):
        h = r.uniform(8.72, 11.52)
        s = (-1) ** n
        ground_keep.append(disk(x, y, 2.83))
        palm(m, x, y, h, s, r)


def palm(m, x, y, h, s, rng, base=0, scale=1):
    """Ringed trunk and drooping fronds. Heights are local to the mesh."""
    m.beam((x, y, base + 0.05), (x, y, h - 0.83), 0.245, 0.167, "756455", 9)
    for z in np.arange(base + 0.43, h - 0.88, 0.37):
        m.beam((x, y, z), (x, y, z + 0.092), 0.255 - 0.069 * z / h, 0.24 - 0.069 * z / h, "968671", 9)
    m.beam((x, y, h - 0.91), (x, y, h), 0.26, 0.23, "72782b")
    for j in range(18):
        a = j * 2.399 + s * 0.43
        length = rng.uniform(3.35, 4.71) * scale * (1 - 0.032 * j)

        def pt(t, d=0, lift=0):
            u, v = xy(length * t, d, a)
            return x + u, y + v, h + length * (t * (0.56 + j * 0.065) - 1.12 * t * t) + lift

        m.pipe([pt(t) for t in np.linspace(0, 1, 9)], 0.046, "64752d", 4)
        for k in range(1, 21):
            t = k * 0.046
            w = 0.51 * sin(t * pi) ** 0.62
            for l in [-1, 1]:
                m.quad(
                    pt(t),
                    pt(t + 0.02),
                    pt(t + 0.14, l * w, -w * 0.73),
                    pt(t + 0.128, l * w, -w * 0.88),
                    rng.choice(["4b6b28", "6a8a31", "40642f", "7d953e"]),
                )


def shrubbery():
    # Small sprays at the outer edge of trimmed beds. Separate from the tree census.
    rng = random.Random(5831)
    for near in [True, False]:
        m = Mesh(("detail/" if near else "trees/") + "shrub")
        m.sprays = []
        for j in range(38 if near else 10):
            t = j * 2.399
            d = rng.uniform(0.17, 0.77)
            z = (1 - d * d) * 0.63
            x, y = d * cos(t), d * sin(t)
            r = rng.uniform(0.23, 0.42) if near else 0.61
            a = t + rng.uniform(-1.1, 1.1)

            def P(u, v):
                return x + u * cos(a) + v * sin(a) * 0.41, y + u * sin(a) - v * cos(a) * 0.41, z + v

            m.sprays.append(2 * len(m.v))
            m.quad(
                P(-r, -r),
                P(r, -r),
                P(r, r),
                P(-r, r),
                rng.choice(["4a7039", "72953a", "437832", "69963a", "587f25"]),
            )
    # Established median planting visible either side of the overpasses.
    # Clip to the same openings as the carriageway mesh. Leave sight lines
    # open across the feeder roads and below both decks.
    road = roads[5][0]
    junctions = join(
        g.buffer(w / 2 + 4.8) for i, (g, w) in enumerate(roads) if i != 5 and road.distance(g) < 31
    )
    for point in [(-294, 151), (-233, 517)]:
        q = road.project(Point(point))
        for u in np.arange(-65, 65, 0.93):
            if abs(u) < 4.9:
                continue
            for off in (-0.93, 0.06, 0.96):
                x, y = road.interpolate(q + u).coords[0]
                X, Y = road.interpolate(q + u + 0.25).coords[0]
                x, y = x - 4 * (Y - y) * off, y + 4 * (X - x) * off
                if junctions.distance(Point(x, y)) < 1.2:
                    continue
                m.inst(x, y, 0.435, 0.86 + 0.12 * sin(1.8 * u + off), u, 0.56 + 0.19 * cos(u + off))
        for u in (-58, -43, -30, -15, 14, 26, 41, 57):
            g = road.interpolate(q + u)
            if junctions.distance(g) > 4:
                layers3["trees/1"].inst(g.x, g.y, 0.41, 2.96 + 0.47 * cos(u), u, 3.63)
    mask = join([drive.buffer(0.27), water, *blocks])
    sh.prepare(mask)
    keep = join(ground_keep)
    sh.prepare(keep)
    sh.prepare(landscape)

    def row(points, z, width):
        line = L(points)
        for t in np.arange(0.17, line.length, 0.82 * width):
            p = line.interpolate(t)
            x = p.x + rng.uniform(-0.15, 0.15)
            y = p.y + rng.uniform(-0.15, 0.15)
            if mask.intersects(Point(x, y)):
                continue
            m.inst(
                x,
                y,
                z,
                rng.uniform(0.73, 1.17) * width,
                rng.uniform(-pi, pi),
                rng.uniform(0.64, 1.09) * width,
            )

    for x in (-499, -494, -489, -484, -479, -474, -469, -464, -459, -454, -449, -444, -439, -434):
        if x in (-484, -454):
            continue
        y = 549.18 + 0.39 * sin(x)
        for j in range(4):
            t = j * 1.57
            m.inst(x + 0.47 * cos(t), y + 0.47 * sin(t), 0.31, 1.28, t, 0.92)
        # Low branching ornamental shrubs visible behind the C10 pickup sign.
        if x in (-494, -474, -459, -439):
            trunk = Mesh("planting/C10小乔木" + str(x))
            trunk.beam((x, y, 0.1), (x, y, 0.97), 0.114, 0.072, "57483c")
            for j in range(7):
                t = 2.4 * j
                tx = x + 0.86 * cos(t)
                ty = y + 0.74 * sin(t)
                trunk.beam((x, y, 0.74), (tx, ty, 1.88), 0.061, 0.031, "665340")
                m.inst(tx, ty, 1.71, 1.71, t, 1.27)
    for y in (532.7, 538.25, 543.8):
        row([(-385.54, y - 1.42), (-385.54, y + 1.42)], 0.77, 0.84)
    for x, y in [(316.3, 790.8), (351.9, 790.8)]:
        for side in (-1, 1):
            row([(x + side * 5.2, y - 6.7), (x + side * 9.2, y - 6.7)], 0.18, 0.72)
    for side in (-1, 1):
        for a, b in [(104, 129), (139, 166), (176, 212), (222, 247), (257, 311)]:
            row([xy(u, side * 16.7 - 0.3, A) for u in (a + 0.4, b - 0.4)], 0.55, 0.91)
        row([xy(390, side * 26.8, A), xy(411, side * 29.6, A), xy(424, side * 36, A)], 0.12, 1.92)
        row([xy(364, side * 6.7, A), xy(364, side * 17.8, A)], 0.28, 0.75)
    for y in (167.54, 255.54, 343.54):
        for d in (-1, 1):
            row([(-17.71, y + 15.1 * d), (-17.71, y + 26 * d)], 0.37, 0.99)
    for a, b in [(144, 189), (204, 239), (276, 320), (333, 349)]:
        row([(12.7, a), (12.7, b)], 0.35, 0.77)
    for y in (549.2, 566.6):
        for a, b in [(-581, -542), (-504, -472), (-449, -419)]:
            row([(a, y), (b, y)], 0.15, 0.94)
    for a, b in [
        ((170, 749), (180, 749)),
        ((191, 752), (222, 774)),
        ((256, 761), (295, 789)),
        ((375, 787), (409, 763)),
    ]:
        row([a, b], 0.17, 1.08)
    for i in (5, 6, 7, 8, 9, 10, 13, 15, 21, 22):
        g, w = roads[i]
        for s in (-1, 1):
            v = g.offset_curve(s * (w / 2 + 3.5))
            for q in np.arange(1, v.length, 1.39):
                p = v.interpolate(q)
                if landscape.contains(p) and not mask.intersects(p) and not keep.intersects(p):
                    m.inst(
                        p.x, p.y, 0.23, rng.uniform(0.82, 1.43), rng.uniform(-pi, pi), rng.uniform(0.61, 0.98)
                    )
    # Clipped hedge at the D4 side of the staircase, below the sight line.
    from bridges import southXY

    for offset in (4.8, 5.55):
        row([southXY(s, offset) for s in (108, 116, 124, 132, 136)], 0.16, 0.93)
    from residence_slope import planting

    planting(m)
    print("Shrubs", len(instances["trees/shrub"]))
