"""Aprons, roadside paving and flush kerbs at the two campus footbridges."""

from terrain import *
from bridges import court_fence, court_row, northXY, north_foot, north_start, southXY, south_foot, south_exit_xy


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


# Grey path, trees and low edge seen in BV1Pg411w7fX (00:57–01:18).
# The spacing and section are inferred. Leave both ends of the row open.
TENNIS_WALK = L([northXY(north_start, 0), northXY(north_start - 4, 0), (-129, 486), (-109, 478), (-94, 474)])
WELL_ROW = TENNIS_WALK.offset_curve(4.68)
WELLS = []
for station in range(7, 48, 8):
    centre = WELL_ROW.interpolate(station)
    tangent = WELL_ROW.interpolate(station + 0.1)
    angle = atan2(tangent.y - centre.y, tangent.x - centre.x)
    WELLS.append(rect(centre.x, centre.y, 1.94, 1.94, angle))
WALL_RUNS = [substring(WELL_ROW, s + 0.96, s + 7.04) for s in range(7, 47, 8)]


def tennis_edge(m):
    for pit in WELLS:
        soil = pit.buffer(-0.17, join_style=2)
        m.skin(pit.difference(soil), 0.39, "c1b6a1", -0.05, "a59b88")
        m.skin(soil, 0.27, "80674f", 0)
    for run in WALL_RUNS:
        m.skin(line(run, 0.38), 0.68, "9f968a", -0.12)
        m.skin(line(run, 0.49), 0.76, "d6cdbd", 0.66)
    # Narrow stone margins and movement joints break up the exposed run.
    for side in (-1, 1):
        m.skin(line(TENNIS_WALK.offset_curve(side * 3.53), 0.14), 0.214, "a19c90", 0.15)
    for s in np.arange(2.8, TENNIS_WALK.length, 4.6):
        pt = TENNIS_WALK.interpolate(s)
        q = TENNIS_WALK.interpolate(s + 0.1)
        m.skin(rect(pt.x, pt.y, 0.041, 6.91, atan2(q.y - pt.y, q.x - pt.x)), 0.207, "918c83")


def plant_bridgeheads():
    # Place these trees after building the forest so the other crowns keep
    # their random sequence. Leave the tree wells and low wall unobstructed.
    reserve = line(WELL_ROW, 6.2)
    for name, rows in instances.items():
        if name.startswith("trees/"):
            rows[:] = [r for r in rows if not reserve.contains(Point(*r[:2]))]
    layers3["trees/1"].inst(*D4_WELL.centroid.coords[0], 0.28, 3.5, 0.54, 4.6)
    for i, pit in enumerate(WELLS):
        tree = layers3[f"trees/{(1, 0, 3)[i % 3]}"]
        tree.inst(pit.centroid.x, pit.centroid.y, 0.26, 2.8 + 0.32 * cos(i), i * 2.39, 3.9 + 0.33 * sin(i))


# The D4 street photo shows a brick verge and a square well beyond
# the side steps. Keep the clear descent between the pit and the building.
D4_WELL = rect(*south_exit_xy(10.8, 5.75), 1.32, 1.32, -0.60)
GYM_TILES = P([southXY(u, v) for u, v in [(-8, -6.3), (-8, 6.3), (0, 6.3), (0, -6.3)]])


def pave_cells(m, patch, tone):
    # No long diagonals across the grade breaks at either bridge mouth.
    from grades import STEP

    west, south, east, north = patch.bounds
    for x in range(floor(west / STEP) * STEP, ceil(east), STEP):
        for y in range(floor(south / STEP) * STEP, ceil(north), STEP):
            cell = patch.intersection(box(x, y, x + STEP, y + STEP))
            if cell.area:
                m.skin(cell, 0.2, tone)
    # Close only the exposed perimeter, never the internal cell boundaries.
    for part in parts(patch):
        ring = list(part.exterior.segmentize(0.5).coords)
        for a, b in zip(ring, ring[1:]):
            m.quad((*a, 0.2), (*b, 0.2), (*b, 0.01), (*a, 0.01), "aba89e")


def d4_verge(m, clean):
    road, width = roads[7]
    q = road.project(Point(south_exit_xy(2, 4)))
    kerb = substring(road, q - 19, q + 12).offset_curve(-width / 2 - 1.94)
    brick = line(kerb, 3.34).intersection(clean)
    pave_cells(m, brick, "ac907e")
    pit = D4_WELL
    m.skin(pit, 0.29, "ada18d", 0.11)
    m.skin(pit.buffer(-0.11, join_style=2), 0.296, "79654d")
    x, y = pit.centroid.coords[0]
    m.beam((x, y, 0.285), (x, y, 1.49), 0.185, 0.158, "e0dfcb", 10)
    return brick


def broad_leaves(m, side):
    # Narrow clumps of arching leaves behind the tiled face in the gym panorama.
    for i in range(10):
        x, y = southXY(0.34 + (i % 2) * 0.4, side * (4.60 + 0.36 * (i // 2)))
        for j in range(9):
            angle = j * 2.4 + i
            reach = 0.17 + j * 0.023
            h = 0.71 - 0.04 * j + 0.09 * sin(i + j)
            dx, dy = xy(reach, 0, angle)
            u, v = xy(0, 0.051, angle)
            a, b = x + dx * 0.41, y + dy * 0.41
            m.add(
                [
                    (x, y, 0.61),
                    (a + u, b + v, 0.64 + h * 0.71),
                    (a - u, b - v, 0.64 + h * 0.71),
                    (x + dx, y + dy, 0.63 + h),
                ],
                [(0, 1, 2), (2, 1, 3)],
                ("789345", "94aa50", "617e32")[j % 3],
            )


def approaches():
    m = Mesh("street/天桥桥头")
    clean = paving().difference(join([drive.buffer(0.218), kerb_cuts(), *blocks]))
    # The round bed at the gym fork is visible in the school panorama.
    bed = disk(-210.6, 119.5, 3.42, 20)
    # Close the corner between the tennis perimeter walk and the curved
    # north approach without stacking two coplanar footways.
    clean = clean.difference(bed).union(box(-118.86, 474.6, -111.94, 479))
    # Partition the two surface finishes instead of stacking nearly
    # coplanar triangles that interpolate differently over the new grades.
    strip = line(TENNIS_WALK, 7.2)
    # The old diagonal edge of the apron cut through the gym entrance
    # and left the southern planter suspended outside the paving.
    shoulders = P([southXY(s, t) for s, t in [(-1, -6.5), (-1, 6.5), (1.25, 6.5), (1.25, -6.5)]])
    clean = join([clean, strip, line(WELL_ROW, 2.28).buffer(1.0), GYM_TILES, shoulders])
    ground_keep.extend([clean, bed, kerb_cuts()])
    gym = GYM_TILES
    pave_cells(m, strip, "bcbab4")
    pave_cells(m, gym, "d4cabc")
    brick = d4_verge(m, clean)
    plain = clean.difference(join([strip, gym, brick]))
    m.skin(plain, 0.188, "c9c6bc", 0.01, "aba89e")
    m.skin(plain.difference(clean.buffer(-0.29)), 0.196, "a7a79e")
    tennis_edge(m)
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
        court_plants.append((x, y, 0.61, 0.61, 1))
        broad_leaves(m, side)
    # A single joint across the light square paving at the gym. No
    # repeated drains, posts or bands across the other bridge mouths.
    m.skin(line(L([southXY(-0.06, v) for v in (-4, 4)]), 0.08).intersection(gym), 0.205, "807a71")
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
    from wings import court_plants

    from basketball import EAST, WEST, strip

    verge = strip(EAST, WEST, court_fence, -3.15).difference(clean)
    ground_keep.append(verge)
    m.skin(verge, 0.20, "cfb595", 0.02)
    # Square tree wells in the first shot of BV1Pg411w7fX, along the
    # canteen side of the walk. Retain a straight clear central passage.
    for s in court_row:
        x, y = northXY(s, 3.25)
        pit = rect(x, y, 1.26, 1.26, -0.3454)
        m.skin(pit, 0.247, "cbbca6", 0.195)
        m.skin(pit.buffer(-0.1), 0.25, "826953")
        court_plants.append((x, y, 0.25, 2.16, 1))

    # The brick apron fans into the pale court path. Cut the joints at the
    # plaza outline, without crossing the entrance to the stair flights.
    plaza = clean.intersection(
        P(
            [
                northXY(s, t)
                for s, t in [(north_foot, -4), (183, -4), (183, 16), (114, 16), (114, 4.3), (north_foot, 4.3)]
            ]
        )
    )
    # BV1Pg411w7fX 00:00–00:10. The zigzag brick path in front of
    # the stairs runs along the court. The canteen square has separate paving.
    path = plaza.intersection(
        P([northXY(s, t) for s, t in [(north_foot, -4), (north_foot, 4), (183, 4), (183, -4)]])
    )
    square = plaza.difference(path)
    m.skin(square, 0.202, "bfad9b")
    for a, b in [((s, -4), (s, 16)) for s in range(115, 184, 3)] + [
        ((114, t), (183, t)) for t in range(-4, 17, 3)
    ]:
        m.skin(line(L([northXY(*a), northXY(*b)]), 0.049).intersection(square), 0.207, "9d8d7e")
    m.skin(path, 0.2, "d5ba93")
    for s in np.arange(north_foot + 0.9, 183, 1.55):
        zigzag = L([northXY(s + 0.23 * (i % 2), i * 0.32) for i in range(-13, 14)])
        m.skin(line(zigzag, 0.32).intersection(path), 0.204, "b77e71")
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
