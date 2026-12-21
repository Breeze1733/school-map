"""Site works on the planning sheet, with relative levels from exterior views."""

from terrain import *

coping = "dad2c3"
stone = "bdb7aa"
brick = "a57f6d"


def plazas():
    m = Mesh("site/B12与B13广场")
    clear = join([drive.buffer(0.06), *blocks])
    tile = shape(46890)
    g = tile.union(box(104, -531, 112, -519.7)).difference(clear)
    ground_keep.append(g)
    m.skin(g, 0.208, "c6b7a3", 0.016)
    circle = shape(46889)
    m.skin(circle, 0.226, "ac9583")
    trim = [tile.difference(tile.buffer(-0.55)), circle.difference(circle.buffer(-0.38))]
    trim.extend(line(L(points(i)), 0.22) for i in (46887, 46888, 46891, 46892, 46895, 46896))
    m.skin(join(trim).intersection(g), 0.245, coping)
    tags["B12 南广场"] = [108.1, -545.8, 1]
    for index in (46909, 46915):
        well = shape(index)
        m.skin(well, 0.31, "748542", 0.05)
        m.skin(well.difference(well.buffer(-0.32)), 0.45, stone, 0.22)
    g = join([box(68.29, -400, 163.58, -376.4), box(103.6, -426, 142.11, -361.07)]).difference(clear)
    tags["B13 东广场"] = [123, -388, 1]
    ground_keep.append(g)
    m.skin(g, 0.201, "c8bfad", 0.05)
    lines = [l for i, l in chains("园林铺地") if 47058 <= i <= 47195]
    insets = join(P(l) for l in lines if l.is_ring and P(l).area < 45)
    m.skin(insets.intersection(g), 0.223, "ac927c")
    m.skin(join(line(l, 0.165) for l in lines).intersection(g), 0.244, "8a837a")
    m.skin(g.difference(g.buffer(-0.32)), 0.26, coping)


def graduate_site():
    # Use the same surface for the stepped landings and the feet of pedestrians.
    walk = Mesh("relief/研究生宿舍北台地")
    m = Mesh("site/研究生宿舍庭院")
    tags["E2 与 E3 北台阶"] = [334.1, 832, 3.2]
    top = 2.92

    def bank(inner, outer, z):
        # Joined cross sections at changes of direction leave no gaps.
        for i in range(1, len(inner)):
            q = [(*inner[i - 1], z), (*inner[i], z), (*outer[i], 0.18), (*outer[i - 1], 0.18)]
            if inner[i - 1][0] > inner[i][0]:
                q.reverse()
            walk.quad(*q, "778e42")
        for a, b in [(inner[0], outer[0]), (inner[-1], outer[-1])]:
            walk.quad((*a, 0.05), (*a, z), (*b, 0.18), (*b, 0.05), brick)
        ground_keep.append(P(inner + outer[::-1]))

    for sign in [-1, 1]:

        def mirror(seq):
            return [(334.1 + sign * (334.1 - x), y) for x, y in seq]

        inner = mirror([(247, 792), (290, 822.1), (330.7, 822.1)])
        crest = mirror([(242, 797.5), (286.9, 829), (330.7, 829)])
        toe = mirror([(235, 808), (283.5, 842), (330.7, 842)])
        bank(crest, toe, top)
        strip = P(inner + crest[::-1])
        ground_keep.append(strip)
        walk.skin(strip, top, "c8c1b3", 0.04, brick)
        m.skin(line(L(crest), 0.29), top + 0.103, coping, top - 0.16)
        for a, b in zip(crest, crest[1:]):
            for v in np.linspace(0, 1, round(dist(a, b) / 2.3) + 1):
                x, y = mix(a, b, v)
                m.cuboid(x, y, top, 0.066, 0.066, 1.07, "5e5b55")
            for dz in (0.46, 1.05):
                m.beam((*a, top + dz), (*b, top + dz), 0.039, 0.039, "676561")
        x = 334.1 + sign * 3.37
        for a, b, h, k in [(829, 836.6, top, 0.2), (814, 821.6, 0.2, top)]:
            m.pipe([(x, a, h + 0.97), (x, b, k + 0.97)], 0.06, "65615b")
            for j in range(6):
                m.cuboid(x, a + j * 1.52, h + (k - h) * j / 5, 0.088, 0.088, 1, "65615b")
    walk.skin(box(330.7, 821.6, 337.5, 829), top, stone, 0.03)
    for j in range(19):
        z = 0.2 + (j + 1) * (top - 0.2) / 19
        for y in (836.4 - 0.4 * j, 814.2 + 0.4 * j):
            walk.cuboid(334.1, y, 0.05, 6.8, 0.401, z - 0.05, "c5bdad")
            m.cuboid(334.1, y, z, 6.74, 0.063, 0.013, "999486")
    lane = box(330.7, 781.5, 337.5, 850.5).difference(drive)
    m.skin(lane, 0.193, stone, 0.03)
    ground_keep.append(lane)
    # Paving bands define the two diagonal approaches and the linking paths.
    lines = [l for _, l in chains("SG－0铺装波打线") if l.bounds[3] < 790 and l.bounds[1] > 733]
    hardscape = join(line(l, 5.5) for l in lines).difference(join([drive, *blocks]))
    m.skin(hardscape, 0.211, "c2baaa", 0.04)
    m.skin(join(line(l, 0.16) for l in lines).intersection(hardscape), 0.238, "92857a")
    ground_keep.append(hardscape)
    for i in (26174, 26566):
        wall = shape(i)
        m.skin(wall, 1.1, brick, 0.05)
        m.skin(wall.buffer(0.053), 1.21, coping, 1.1)
    # E1's low portal spans the recessed lower court, between the planters.
    for x in (150.1, 156.4, 166.6, 172.9):
        m.cuboid(x, 797.65, 0.2, 0.56, 0.7, 3.81, brick)
    for y in (797.65, 799.95):
        m.cuboid(161.5, y, 3.85, 23.54, 0.63, 0.54, brick)
        m.cuboid(161.5, y, 4.39, 23.65, 0.69, 0.084, coping)
    for x in np.linspace(150, 173, 15):
        m.cuboid(x, 798.8, 4.18, 0.2, 3.23, 0.22, "936951")
    bank([(183, 803), (207, 819), (232, 819)], [(179, 810), (205, 824.7), (231, 831)], 1.76)
    walk.skin(
        P([(183, 803), (207, 819), (232, 819), (228, 814.6), (212, 814.6), (184, 795)]),
        1.76,
        stone,
        0.08,
        brick,
    )


def cold_station(key, g):
    # Four storeys (5L-059). The equipment rows are schematic.
    m = Mesh("block/" + key)
    blocks.append(g)
    x, y = g.centroid.coords[0]
    tags[key] = [x, y, 17]
    a = atan2(22.76, 73.5)
    B = m.frame(x, y, a)
    m.skin(g, 16.2, "9b9994", 0.05, "ab6349")
    m.skin(g.difference(g.buffer(-0.37)), 17, "ceccc2", 16.19)
    for sign in [-1, 1]:
        for j in range(4):
            z = 4.02 * j + 0.71
            for i in range(-5, 6):
                B(i * 6.8, 23.5 * sign, z, 5.47, 0.19, 2.81, "354748")
            for k in range(8):
                B(0, 23.67 * sign, z + 0.37 * k, 74.2, 0.16, 0.115, "8f9991")
            for i in range(-3, 4):
                B(38.51 * sign, i * 6.46, z, 0.19, 5.23, 2.82, "465356")
            for k in range(8):
                B(38.65 * sign, 0, z + 0.37 * k, 0.16, 44.7, 0.115, "9ca29b")
        for j in range(8):
            u = (j - 3.5) * 7.35
            B(u, sign * 9, 16.2, 7.12, 10.1, 2.18, "c1c0b6")
            dx, dy = xy(u, sign * 9, a)
            p = (x + dx, y + dy)
            m.beam((*p, 18.37), (*p, 19.08), 3.21, 3.06, "878a82", 20)
            m.skin(disk(*p, 2.75), 19.12, "424946")
            for k in range(6):
                B(u, sign * 9, 19.14, 5.61, 0.09, 0.043, "bab9b0", pi * k / 6)


def market():
    # Stepped eastern facade at the corner of the student service centre.
    m = layers3["block/学生服务中心"]
    tags["西亚兴安超市"] = [-414.3, 263.7, 6.8]
    B = m.frame(-415.31, 262.12, pi / 2)
    B(-7.67, -0.4, 0.1, 3.94, 0.7, 12.1, "af6545")
    B(1.56, -0.42, 0.12, 14.53, 0.31, 11.83, "33474b")
    for u in np.linspace(-5.5, 8.7, 14):
        B(u, -0.63, 0.2, 0.093, 0.17, 11.69, "99a19e")
    for z in (1.4, 3, 4, 5.8, 7.9, 9.6, 11.7):
        B(1.56, -0.64, z, 14.52, 0.16, 0.1, "727c7c")
    for u in (-5.46, -1.15, 8.79):
        B(u, -0.83, 0.05, 0.48, 1.29, 12.2, "d8cfb6")
    B(1.6, -0.91, 11.86, 14.97, 1.6, 0.38, coping)
    for j in range(5):
        for k in range(15):
            B(-4.86 + j * 0.77, -0.78, 1.68 + 0.63 * k, 0.39, 0.16, 0.4, "c78d38", 0.36)
    B(3.81, -1.26, 3.25, 9.92, 2.41, 0.28, "dbd4c5")
    B(3.81, -2.45, 3.49, 9.93, 0.14, 1.31, "bf4931")
    for u in (0.05, 7.78):
        B(u, -1.99, 0.06, 0.52, 0.53, 3.22, coping)
    for j in range(12):
        a = pi * j / 6
        B(-7.6 + 0.5 * cos(a), -0.817, 10.28 + 0.5 * sin(a), 0.15, 0.13, 0.19, "edaf46")
    apron = box(-415.4, 251.8, -398, 271.65).difference(drive)
    m.skin(apron, 0.192, "c4b5a2", 0.04)
    m.skin(apron.difference(apron.buffer(-0.29)), 0.214, "968a7b")
    ground_keep.append(apron)
