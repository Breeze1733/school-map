"""Continuous campus in metres, XY east/north, Z up. No scenery outside the data layers."""

from terrain import *
import residence_fronts as fronts
import lecture_hall

r = random.Random(933)
chalk = "ebe8dc"
glass = "345969"
oxide = "ae5337"
steel = "779299"
sand = "ddd6c9"
tile = "b96341"


def mark(label, x, y, h):
    tags[label] = [round(x, 2), round(y, 2), round(h, 2)]


def source_road():
    from south_courts import PAD as court_pad
    from dorm_courts import LANE, walks
    from bridges import bridge_axes
    from bridgeheads import kerb_cuts

    bridgeAxes = bridge_axes()
    from residence_site import CLEAR, ROUTE, graded_surface, passage

    import residence_slope as slope

    fronts.build()
    passage()
    slope.approach()
    import concert

    drops = concert.ACCESS.union(kerb_cuts()).union(ROUTE).union(slope.APRON).union(fronts.MOUTH)
    from roadside import crossing_sites, mark_crossings, teaching_light

    stripes = join(rect(x, y, d + 2.6, w, a) for _, x, y, a, w, d in crossing_sites())
    m = Mesh("street")
    # Surface layering at the city boundary. No vertical skirt or slab.
    m.skin(rim.difference(water).difference(concert.CUT).difference(court_pad), -0.058, "cbc8b8")
    m.skin(landscape.difference(ROUTE).difference(slope.CLEAR).difference(concert.CLEAR), 0.012, "7ca760")
    m.skin(water, -0.181, "318697")
    m.skin(water.buffer(0.44).difference(water), 0.17, "c6bbb0", -0.23, "9b9485")
    sidewalk = border.difference(drive).difference(drops).difference(join(walks(LANE)))
    m.skin(sidewalk, 0.13, "c4c0af", -0.11)
    m.skin(drive.buffer(0.22).difference(drive).difference(drops), 0.153, chalk, 0.116)
    m.skin(drive.difference(CLEAR), -0.012, "646e73")
    graded_surface(m, drive.intersection(CLEAR), -0.012, "646e73")
    m.skin(line(promenade, 5.27), 0.134, "b3886b", -0.09)
    for side in (-2.4, 2.4):
        m.skin(line(promenade.offset_curve(side), 0.19), 0.161, sand)
    for i, (g, w) in enumerate(roads):
        if i == 33:
            # Carry the light finish through both returns to the plaza.
            west, start, east, end = gym_approach.bounds
            m.skin(sh.clip_by_rect(gym_approach, west - 1, start + 7, east + 1, end + 1), 0.003, "c6c1b3")
            continue
        if w < 7.4 or w == 35:
            continue
        avoid = join(
            [
                s.buffer(t / 2 + 4)
                for j, (s, t) in enumerate(roads)
                if i != j and g.distance(s) < (w + t) * 0.5 + 10
            ]
        )
        if w >= 14:
            d = 2.11 if i == 5 else 1.15
            p = line(g.difference(avoid), 2 * d)
            if i == 3:
                p = p.difference(axial(box(418, -62, 467, 62)))
            m.skin(p, 0.185, sand, -0.04)
            m.skin(p.buffer(-0.23), 0.46, "507633", 0.17)
        for side in (-1, 1):
            m.skin(
                line(g.offset_curve(side * (w * 0.5 - 0.39)).difference(avoid).difference(drops), 0.134),
                0.015,
                "edead7",
            )
        for q in np.arange(0, g.length - 3, 8):
            a = substring(g, q, min(q + (5.91 if i == 14 else 3.68), g.length))
            if (
                a.intersects(avoid)
                or a.intersects(drops)
                or a.intersects(stripes)
                or (i == 3 and abs(q - 476) < 61)
            ):
                continue
            for off in [-w * 0.294, w * 0.294] if w >= 14 else [0]:
                m.skin(line(a.offset_curve(off) if off else a, 0.126), 0.022, "f3ebd9" if off else "edcb78")
        for s in np.arange(10, g.length - 2, 35):
            x, y = g.interpolate(s).coords[0]
            u, v = g.interpolate(s + 1).coords[0]
            B = m.frame(x, y, atan2(v - y, u - x))
            a = w / 2 + 1.36
            lamp = Point(x + (y - v) * a, y + (u - x) * a)
            if drive.contains(lamp) or lamp.distance(bridgeAxes) < 6.8 or drops.intersects(lamp):
                continue
            if i == 14:
                continue
            if i == 6:
                east, north = xy(x, y, -A)
                if 323 < east < 330 and -225 < north < 152:
                    angle = atan2(v - y, u - x)
                    teaching_light(m, m.frame(lamp.x, lamp.y, angle), angle, lamp.x, lamp.y)
                    continue
            tone = "d1d5d0" if i >= 6 else "78888f"
            B(0, a, 0.12, 0.19, 0.19, 0.61, "696f6c")
            B(0, a, 0.68, 0.118, 0.118, 5.69, tone)
            for j in range(5):
                t = j * pi / 10
                B(0, a - 0.52 + 0.52 * cos(t), 6.31 + 0.52 * sin(t), 0.123, 0.139, 0.174, tone)
            B(0, a - 0.91, 6.81, 0.102, 1.04, 0.102, tone)
            B(0, a - 1.59, 6.75, 0.35, 0.83, 0.122, "7a8788")
            B(0, a - 1.59, 6.71, 0.27, 0.71, 0.047, "fff4ce")
    mark_crossings(m)


def building(key, g, h, n, kind="faculty", base=0.12, c=None, lower=None):
    if g.is_empty:
        return
    m = Mesh("block/" + key)
    blocks.append(g)
    x, y = g.centroid.coords[0]
    mark(key, x, y, h)
    c = c or r.choice(["b56641", "aa5339", "b15735", "be6744", "b7603c"])
    if kind == "pool":
        from swimming import annex

        annex(m, g, h, c)
        return
    if lower is not None:
        mask, low_height, floors = lower
        volume(m, key, g.intersection(mask), low_height, floors, kind, base, c, g)
        volume(m, key, g.difference(mask), h, n, kind, base, c, g)
    else:
        volume(m, key, g, h, n, kind, base, c, None)


def volume(m, key, g, h, n, kind, base, c, whole):
    dorm = kind == "dorm"
    split = key == "D5 教师宿舍"
    if split:
        m.skin(g.difference(fronts.RECESS), 3.2, chalk, -0.24, chalk)
    m.skin(g, h, "b6b4ab", 3.2 if split else base - 0.24, c)
    m.skin(g.buffer(0.32, join_style=2, mitre_limit=2), h + 0.29, "bfbbae", h - 0.12, chalk)
    rim0 = g.difference(g.buffer(-0.31))
    m.skin(rim0, h + 0.86, sand, h + 0.26, "e5e1d5")
    for X, Y, a, w, inside in sides(g):
        if w < 3:
            continue
        # No windows or awnings on the partition between stepped volumes.
        if whole is not None and whole.contains(Point(X + .04 * sin(a), Y - .04 * cos(a))):
            continue
        if key == "学生服务中心" and X > -415.5 and w > 18:
            continue
        if kind == "class" and key in ("A1", "A2", "A3") and X > -24 and abs(sin(a)) > 0.96:
            continue
        # 1-21: five levels on the south classroom bar, six on
        # the north and service side. Aerials show a common roof frame.
        n_side = n
        if kind == "class" and key in ("A1", "A2", "A3"):
            if Y < 157.54 + 88 * (int(key[1]) - 1) and X > -73:
                n_side = 5
        step = (h - base) / n_side
        B = m.frame(X, Y, a)
        bays = max(1, round(w / (3.36 if dorm else 3.1)))
        d = w / bays
        if w < 6:
            B(0, -0.08, base, 0.91, 0.23, h - base, glass)
            continue
        court = (
            kind == "class"
            and key in ("A1", "A2", "A3")
            and 10 < abs(Y - (167.54 + 88 * (int(key[1]) - 1))) < 13
        )
        gallery = dorm or inside or court
        recessed = split and Y > 226 and X < -406
        face = "e2e4df" if inside else "b76b4e" if kind == "class" else c
        for j in range(int(recessed), n_side):
            z = base + j * step
            B(0, -0.07, z + 0.74, w - 0.54, 0.18, step - 1.52, "3a5863" if j % 3 else glass)
            if not gallery:
                B(0, -0.21, z + 0.66, w - 0.51, 0.49, 0.13, "d7b094" if kind != "class" else chalk)
                B(0, -0.226, z + step - 1.39, w - 0.58, 0.086, 0.081, "7e898a")
            B(0, -0.18, z + 0.06, w + 0.04, 0.41, 0.33, face)
            B(0, -0.23, z + step - 0.56, w + 0.12, 0.53, 0.21, "e4ddca" if gallery else "d38a66")
            if gallery:
                B(0, -0.7, z, w + 0.16, 1.47, 0.218, chalk)
                if j:
                    B(0, -1.34, z + 0.22, w, 0.16, 0.47 if dorm else 0.71, "eee8d8" if dorm else "e8e9df")
                    if dorm:
                        B(0, -1.35, z + 0.914, w, 0.079, 0.065, "515f66")
                    B(0, -1.35, z + 1.17, w, 0.1, 0.089, "6b777b")
            else:
                B(0, -0.167, z + step * 0.68, w - 0.58, 0.16, 0.098, "94a4a2")
        for k in range(bays + 1):
            u = k * d - w / 2
            foot = 3.2 if recessed else base
            B(u, -0.18, foot, 0.38 if k not in (0, bays) else 0.65, 0.54, h - foot, face)
            if gallery:
                B(u, -1.27, foot, 0.36 if dorm else 0.46, 0.45, h - foot, chalk if not dorm or k % 3 else c)
                if dorm and k % 2 == 1:
                    for j in range(1, n):
                        B(u + 0.61, -0.52, base + 0.51 + j * step, 0.84, 0.63, 0.64, "e5e1cf")
                        B(u + 0.61, -0.846, base + 0.62 + j * step, 0.65, 0.033, 0.38, "789092")
            if k < bays:
                B(u + d / 2, -0.182, foot + 0.32, 0.095, 0.145, h - foot - 0.61, "9caaa7")
                if not gallery:
                    for f in (0.27, 0.73):
                        B(u + d * f, -0.173, base + 0.7, 0.048, 0.092, h - base - 1.46, "747e80")
                if kind == "class" and not gallery and k % 2 == 0:
                    B(u, -0.51, 0.19, 0.62, 1.16, h - 0.2, "b76b4e")
        # The two long porticos have a continuous soffit, not a centre awning.
        portico = key in ("B3", "B4") and abs(xy(X, Y, -A)[1]) < 42
        if not gallery and w > 18 and not portico:
            B(0, -1.49, base + step - 0.32, min(9, w * 0.38), 3, 0.33, "ede4d0")
            for s in [-1, 1]:
                B(s * min(3.29, w * 0.15), -2.44, base, 0.22, 0.26, step - 0.33, "cdc8b9")
    if kind == "class":
        from architecture import teaching_roof

        teaching_roof(m, key, h)
    # No equipment grid on generic footprints. The A and B wings have
    # separate roof models based on their respective aerial views.


def precincts():
    for k, j in enumerate((63932, 63933, 63934)):
        building("A" + str(k + 1), shape(j), 24, 6, "class")
    from teaching import main_block, tower

    main_block()
    tower()
    from architecture import academic, laboratories, dining

    academic()
    from wings import faculties, connectors, housing

    faculties()
    for i, j in enumerate([63797, 63838, 63798, 63839, 63799, 63840], 3):
        sign = 1 if i % 2 else -1
        a, b = (81.3, 98.8) if sign == 1 else (-107.1, -81.5)
        u = [266.74, 266.49, 186.4, 186.2, 106.4, 106.2][i - 3]
        bridge = axial(box(u - 1.93, a, u + 1.93, b))
        if i >= 5:
            u = 210 if i < 7 else 130
            bridge = bridge.union(
                axial(box(u, min(36 * sign, 71 * sign), u + 13.7, max(36 * sign, 71 * sign)))
            )
        g = shape(j)
        key = "B" + str(i)
        # 1-08 … 1-15: the north court bar and the short inner return
        # are marked 4层. The long axial front and south bar are 5层.
        # Use the courtyard wall for the step and stop at the link.
        north = [-19.323, -252.695, 22.764, -210.723, 64.507, -168.865][i - 3]
        outer = box(0, north, 350, north + 22)
        if i <= 4:
            inner = axial(box(250, 56.7, 280, 82) if sign == 1 else box(250, -82, 280, -57.6))
        else:
            end = 223.7 if i < 7 else 143.7
            inner = axial(box(end, min(36 * sign, 68 * sign), end + 20, max(36 * sign, 68 * sign)))
        building(key, g.difference(bridge), 21.28, 5, c=["b7603c", "ae5339", "b56b45"][i % 3],
                 lower=(outer.union(inner), 17.048, 4))
        m = layers3["block/" + key]
        m.south_bar_limit = north
        connectors(m, g.intersection(bridge))
    laboratories()
    from south import medical, add_frames

    medical(building)
    add_frames()
    for k, (j, t) in enumerate(
        [
            (63895, 63897),
            (63898, 0),
            (63891, 63894),
            (63890, 0),
            (63886, 63889),
            (63880, 63882),
            (63883, 63885),
            (63879, 0),
            (63924, 0),
            (63876, 63878),
            (63875, 0),
            (63869, 0),
            (63868, 0),
            (63867, 0),
            (63866, 0),
            (63870, 63872),
            (63873, 0),
        ]
    ):
        housing(k + 1, chain(j, t) if t else shape(j))
    for k, j in enumerate([63745, 63748, 63747, 63746, 63749]):
        key = "D" + str(k + 1) + " 教师宿舍"
        g = shape(j)
        building(key, g, 34.7, 11, "dorm")
        m = layers3["block/" + key]
        m.foundation = g
        X, Y, U, V = g.bounds
        # The pale core belongs inside the stepped outline, not in a
        # second 14 m deep tower outside the east re-entrant corner.
        mid = (X + U) / 2
        cy = V - 9.45
        assert g.covers(rect(mid, cy, 5.62, 7.62))
        m.cuboid(mid, cy, 34.91, 5.39, 7.42, 3.18, "b8623d")
        m.cuboid(mid, cy, 38.09, 5.62, 7.62, 0.22, chalk)
        for side in (-1, 1):
            m.cuboid(mid, cy + 3.73 * side, 35.77, 1.32, 0.13, 1.51, glass)
    for k, j, n in [
        ("交流中心 · 大学城中心酒店", 63751, 8),
        ("医保中心", 63943, 7),
        ("第二冷站", 63925, 4),
        ("学生服务中心", 63864, 3),
        ("生活区商铺", 63865, 2),
        ("生活区配楼", 63929, 4),
        ("西门服务楼", 63750, 1),
    ]:
        if j == 63751:
            from streetphotos import hotel

            hotel(k, shape(j))
        elif j == 63925:
            from site_details import cold_station

            cold_station(k, shape(j))
        elif j == 63943:
            # 5L-053: 2F at emergency end, H=25.2 on sheet. Height
            # division inferred from the return and the two-tier front.
            front = P([(-280, 698), (-249.255, 683.888), (-231.021, 675.516),
                       (-228.613, 680.791), (-212, 680), (-212, 650), (-280, 650)])
            building(k, shape(j), 25.2, n, lower=(front, 9.32, 2))
        elif j == 63929:
            # 5L-057: 4F at NW tip only. H is for the building as a whole.
            tip = P([(-270, 731.7), (-252.007, 737.099), (-253, 755), (-270, 755)])
            building(k, shape(j), 13.8, n, lower=(shape(j).difference(tip), 10.38, 3))
        else:
            building(k, shape(j), 9.15 if j == 63865 else n * 3.91, n)
    dining()
    from streetphotos import canteen

    canteen()
    from frontages import graduate, classrooms, labs

    labs()
    # Align the change of level with each courtyard, including the mirrored east wing.
    for j, (site, side) in enumerate([(22335, "西"), (22337, "中"), (22336, "东")]):
        edge = [
            [(120, 766.6), (182, 766.6), (237, 805)],
            [(230, 753), (308, 808), (334, 808)],
            [(334, 808), (360, 808), (438, 753)],
        ][j]
        below = P(edge + [(455, 690), (110, 690)])
        graduate(
            f"E{j + 1} 研究生宿舍{side}栋", shape(site), below, 40.8 if j == 0 else 44.4, 11 if j == 0 else 12
        )
    classrooms()
    from districts import works, public_fronts, locations

    public_fronts()
    works()
    locations()
    from village import renhouli

    renhouli()
    building("游泳场配楼", chain(63752, 63757), 5.15, 1, "pool")


def core():
    m = Mesh("block/图书馆")
    from library import library

    library(m)
    m = Mesh("block/音乐厅")
    from concert import build
    from library import music_link

    build(m)
    music_link(m)
    m = Mesh(lecture_hall.LAYER)
    g = chain(63801, 63807)
    blocks.append(g)
    mark("学术大讲堂", 77, 70, 22)
    lecture_hall.build(m, g)


def recreation():
    import gymnasium

    mark("体育馆", *gymnasium.CENTRE, 32)
    gymnasium.build()
    from sports import tracks, track_site

    for track in tracks:
        x, y, a = track[:3]
        m = track_site(*track)
        B = m.frame(x, y, a)
        for i in range(14):
            B(0, 7.5 * i - 48.75, 0.218, 68, 7.5, 0.014, "6c9a58" if i % 2 else "76a35d")
        m.skin(disk(x, y, 9.22).difference(disk(x, y, 9.06)), 0.27, chalk)
        B(0, 0, 0.249, 68, 0.16, 0.02, chalk)
        for s in [-1, 1]:
            B(34 * s, 0, 0.25, 0.16, 105, 0.02, chalk)
            B(0, s * 52.5, 0.25, 68, 0.16, 0.02, chalk)
            for w, h in [(40.32, 16.5), (18.32, 5.5)]:
                B(0, s * (52.5 - h), 0.25, w, 0.16, 0.02, chalk)
                for t in [-1, 1]:
                    B(t * w / 2, s * (52.5 - h / 2), 0.25, 0.16, h, 0.02, chalk)
            for t in (-1, 1):
                B(t * 3.68, s * 52.5, 0.25, 0.12, 0.12, 2.45, chalk)
            B(0, s * 52.5, 2.67, 7.5, 0.12, 0.12, chalk)
    import stadium

    stadium.build()
    from field_details import sports_edges, east_crossing

    sports_edges()
    east_crossing()
    from field_details import north_approach

    north_approach()
    from streetphotos import gym_front

    gym_front()
    from sports import courts

    courts()


def walks():
    m = Mesh("paths/文雍广场")
    B = m.frame(0, 0, A)
    mark("中心广场", 0, 0, 2)
    mark("月湖", -36, -112, 0.3)
    mark("南门", *xy(357, 0, A), 4)
    mark("韵湖", 37, 209, 0.3)
    m.skin(disk(0, 0, 55.85, 96), 1.94, "ccc8be", -0.28)
    m.skin(arc(0, 0, 55.6, 67, radians(97), radians(223), 147), 1.93, "d6cec1", -0.08)
    from square import paving, plaza

    paving(m)
    plaza(m, plant)
    for i in range(6):
        s = 55.72 + i * 0.68
        h = 1.977 - i * 0.157
        m.skin(arc(0, 0, s, s + 0.691, A - 0.458, A + 0.458, 125), h, "d9d3c6", 0.86, "978c7c")
        m.skin(arc(0, 0, s + 0.62, s + 0.65, A - 0.458, A + 0.458, 125), h + 0.012, "897e74")
        for j in range(34):
            m.frame(0, 0, A - 0.458 + j * 0.0279)(s + 0.34, 0, h, 0.66, 0.017, 0.008, "9f9687")
    m.skin(arc(0, 0, 59.7, 75.1, A - 0.458, A + 0.458, 125), 1.03, "c8baa7", -0.08)
    for i in range(6):
        B(75.1 + 0.65 * i, 0, 0.02, 0.66, 24, 1.01 - 0.146 * i, "d7cdbd")
        B(75.39 + 0.65 * i, 0, 1.036 - 0.146 * i, 0.055, 24, 0.011, "918d87")
    m = Mesh("paths")
    B = m.frame(0, 0, A)
    B(198, 0, -0.09, 239, 62, 0.258, "d8d3c5")
    for i in range(80, 318, 3):
        B(i, 0, 0.173, 0.076, 62, 0.011, "a29e95")
    for bed, curb in [(38209, 38210), (39260, 39261), (38780, 38781)]:
        g = shape(bed)
        m.skin(shape(curb), 0.326, "b9b6ab", 0.164)
        m.skin(g, 0.38, "7ea65a", 0.32)
        m.skin(g.difference(g.buffer(-1.02, join_style=2)), 0.92, "597935", 0.376)
    for lo, hi in [(139, 166), (222, 247)]:
        B((lo + hi) / 2, 0, 0.17, hi - lo, 34, 0.21, "7ea65a")
        for s in (-1, 1):
            B((lo + hi) / 2, 16.44 * s, 0.374, hi - lo, 1.13, 0.62, "597935")
    for s in (-1, 1):
        B(201.5, s * 24, 0.197, 229, 0.25, 0.007, "af9479")
        for k in range(92, 315, 12):
            B(k, s * 27, 0.18, 2.8, 2.8, 0.34, "c9c2b0")
            B(k, s * 27, 0.52, 2.54, 2.54, 0.24, "567a40")
            plant(*xy(k, s * 27, A), 0.72, 4.32 + (k % 5) * 0.34, (k // 12) % 4)
    for i in range(8):
        B(316.7 + 0.59 * i, 0, 0.04, 0.6, 62, 0.13 + 0.113 * (7 - i), "d1caba")
        B(316.96 + 0.59 * i, 0, 0.17 + 0.113 * (7 - i), 0.05, 62, 0.013, "989790")
    for side in (-1, 1):
        m.quad(
            *[
                (*xy(u, side * v, A), z)
                for u, v, z in [(293, 16, 0.19), (293, 31, 0.19), (316.46, 31, 0.961), (316.46, 16, 0.961)]
            ],
            "d7d1c5",
        )
    m.quad(
        *[
            (*xy(u, v, A), z)
            for u, v, z in [(310, -16, 0.38), (310, 16, 0.38), (316.46, 16, 0.961), (316.46, -16, 0.961)]
        ],
        "d7d1c5",
    )
    from entry import entry

    entry(plant)
    from avenue import gateway, plaza_edge, gutters

    gateway(m)
    gutters(m)
    m.skin(box(-15.5, 110, 16.9, 380), 0.22, "ccc8be", -0.24)
    m.skin(box(-104, 109, 212, 125), 0.188, "c6c1b9", -0.06)
    m.skin(box(-13, 53, 14, 111), 0.226, "d1cbbe", -0.15)
    from teaching import grounds

    grounds(plant)
    plaza_edge(m, plant)
    for y in range(129, 367, 3):
        m.cuboid(0.49, y, 0.224, 32, 0.034, 0.012, "a79e94")
    for x in (-14, -10, -6, 2, 6, 14):
        m.cuboid(x, 246, 0.224, 0.051, 236, 0.011, "aba699")
    from yunlake import embankment

    embankment(plant)
    for y in range(135, 367, 19):
        if 239 < y < 262:
            continue
        m.pipe(
            [(5.88, y, 0.22), (5.88, y, 4.73), (5.77, y, 5.14), (5.38, y, 5.31), (4.46, y, 5.31)],
            0.058,
            "efefea",
        )
        m.cuboid(4.44, y, 5.21, 0.83, 0.31, 0.114, "d1d2ca")
    for y in range(130, 365, 9):
        x = -13.92
        if any(abs(y - c) < 3 for c in [210, 296]):
            continue
        m.cuboid(x, y, 0.226, 3.66, 4.19, 0.26, "b7b2a1")
        m.cuboid(x, y, 0.48, 3.35, 3.97, 0.51, "537634")
        plant(x, y, 0.99, 5.21 + 0.53 * sin(y), 2 if y % 3 else 3)
        if y % 2 == 0:
            for j in range(4):
                m.cuboid(x + 2.26 + j * 0.158, y, 0.661, 0.14, 2, 0.09, "856248")
            for s in (-1, 1):
                m.cuboid(x + 2.51, y + s * 0.62, 0.21, 0.46, 0.24, 0.47, "586369")
    g = L([(36, 25), (68, 46)])
    m.skin(line(g, 6), 0.39, "d9ccb9", -0.39, "988572")
    for s in (-1, 1):
        v = g.offset_curve(s * 2.74)
        m.skin(line(v, 0.46), 1.13, sand, 0.38)
        m.skin(line(v, 0.33), 1.38, "67834c", 1.13)
    from bridges import bridges

    bridges()
    from streetscape import street_detail

    street_detail()
    from roadside import pavements

    pavements()


trees = []
cells = defaultdict(list)


def plant(x, y, z, w, k):
    if drive.contains(Point(x, y)) or water.contains(Point(x, y)) or promenade.distance(Point(x, y)) < 3.16:
        return
    i = floor(x / 10)
    j = floor(y / 10)
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            if any(hypot(x - u, y - v) < (0.55 if k == 10 else 0.692) * (w + s) for u, v, s in cells[a, b]):
                return
    cells[i, j].append((x, y, w))
    trees.append([x, y, z, w, k])
    return True


from tree import outer_groups
from canopy import canopy


def forest():
    from planting import plantings, palms, shrubbery

    palms()
    plantings(plant, trees)
    fixed = join(
        [
            *blocks,
            *ground_keep,
            border,
            water,
            axial(box(65, -32, 365, 32)),
            disk(0, 0, 66),
            line(promenade, 7.3),
            box(-18, 111, 18, 415),
            box(-106, 107, 213, 127),
        ]
    )
    # Green slopes visible beyond either railing and belts of trees along the middle ring.
    verge = line(mid, 87).difference(fixed.buffer(0.45))
    m = Mesh("street/林带")
    m.skin(verge, 0.048, "699455")
    grow = landscape.union(verge).difference(fixed.buffer(2))
    for d in (-30, -20, 20, 30):
        v = mid.offset_curve(d)
        for t in np.arange(0, v.length, 6.8):
            q = v.interpolate(t)
            if grow.contains(q):
                plant(q.x, q.y, 0.04, r.uniform(2.91, 5.81), r.randrange(5))
    sh.prepare(grow)
    for i in range(25000):
        x = r.uniform(-690, 520)
        y = r.uniform(-570, 880)
        if sh.contains_xy(grow, x, y):
            plant(x, y, 0.01, r.uniform(2.42, 5.71), r.randrange(5))
    for t in np.arange(0, promenade.length, 6.9):
        p = promenade.interpolate(t)
        if 239 < p.y < 250:
            continue
        if not fixed.contains(Point(p.x + 6, p.y)):
            plant(p.x + 6, p.y, 0, 3.47, 3)
    from dorm_courts import roadside_tree

    for i in range(15):
        canopy(i, True)
        m = canopy(i, False)
        for X, Y, Z, w, K in trees:
            variant = (10, 13, 14)[floor(13.51 * X + 27.19 * Y) % 3] if K == 10 else K
            if variant == i:
                # Fit the roadside wells after variant selection so other
                # trees retain their seeded dimensions and orientations.
                well = roadside_tree(X, Y)
                if well:
                    X, Y = well
                    Z = 0.19
                m.inst(X, Y, Z, w, r.uniform(-pi, pi), w * r.uniform(0.85, 1.15))
    from hotel_sports import plant_terrace
    from volleyball import plant_beds
    import west_courts

    shrubbery()
    plant_terrace(layers3["trees/shrub"])
    plant_beds(layers3["trees/shrub"])
    west_courts.planting(layers3["trees/shrub"])
    print("Trees", len(trees))
    outer_groups()


if __name__ == "__main__":
    source_road()
    precincts()
    core()
    recreation()
    from site_details import plazas, graduate_site, market

    plazas()
    graduate_site()
    market()
    from campus_views import campus_views

    campus_views(plant)
    walks()
    from groundstudy import b11, b2, transit, approach, towers

    b11()
    b2()
    transit()
    approach()
    towers()
    from lakeside import lake_details

    lake_details(plant)
    from entrances import build_entries

    build_entries()
    forest()
    from stadium import clear_stand
    from south_courts import clear_crowns

    clear_stand()
    clear_crowns()
    import sports_garden

    sports_garden.build()
    from relief import build_relief
    from concert import COURT, forecourt

    # Keep the contour hill east of tennis off the new brick sidewalk.
    ground_keep.extend([COURT, box(-118.865, 390.24, -111.94, 474.6)])
    build_relief()
    from closeup import garden, verge

    garden()
    verge()
    print(
        "Intersections",
        [
            (round(g.centroid.x), round(g.centroid.y), round(g.intersection(drive).area))
            for g in blocks
            if g.intersection(drive).area > 1
        ],
    )
    from grades import build_levels

    forecourt()

    from bridgeheads import plant_bridgeheads
    from bridges import build_spans
    from sports_terrace import build_terrace

    import dorm_courts

    levels = build_levels(layers3)
    dorm_courts.build_aprons(*levels)
    build_terrace(*levels)
    lecture_hall.entrance(*levels)
    build_spans(*levels)
    plant_bridgeheads()

    import c7_plaza

    c7_plaza.build(levels[0])
    save(levels=levels)
