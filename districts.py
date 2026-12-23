"""Facade details and in-progress buildings in the 2026 campus guide."""

from terrain import *
from bridges import northXY, north_start

light = "e4e1d8"
gray = "979a98"
handle = "39464b"
window = "294659"
brick = "b56641"


def frame(name, x, y, a):
    return layers3["block/" + name].frame(x, y, a)


def public_fronts():
    B = frame("医保中心", -245.5, 672.1, -0.435)
    B(0, -0.73, 0.19, 27, 2.1, 9.78, window)
    B(0, -1.64, 4.02, 28, 2.2, 0.38, light)
    for u in np.linspace(-13, 13, 24):
        B(u, -1.91, 4.36, 0.16, 0.45, 4.13, "548f82" if u > 0 else light)
    for u in (-11, -6, 0, 6, 11):
        B(u, -2.27, 0.23, 0.45, 0.46, 3.84, light)
    B(0, -1.14, 8.5, 28, 2.06, 1.68, brick)
    B(3, -2.27, 4.69, 9, 0.22, 2.94, "30393a")
    for side in [-1, 1]:
        B(side * 5, -2.08, 0.18, 0.72, 2.21, 0.54, light)
    # Entrance steps and covered vestibule, with a forecourt to the service drive.
    m = layers3["block/医保中心"]
    for j in range(5):
        B(0, -3.43 - j * 0.38, 0.17, 16, 0.4, 0.69 - 0.131 * j, "b6b5b1")
    for u in np.arange(-4.2, 4.3, 1.06):
        B(u, -2.57, 0.82, 0.079, 0.14, 2.86, gray)
    for z in (0.96, 2.04, 3.54):
        B(0, -2.58, z, 8.5, 0.17, 0.092, gray)
    for u in (-10.7, 10.7):
        B(u, -3.88, 0.16, 2.88, 1.19, 0.51, "b8afa0")
        B(u, -3.88, 0.67, 2.73, 1.07, 0.36, "557a31")
    forecourt = rect(-249.45, 663.54, 26, 14, -0.435).difference(drive)
    m.skin(forecourt, 0.16, "c7bda7", 0.018)
    ground_keep.append(forecourt)
    # Street retail at the opposite side of the second dining hall.
    B = frame("生活区商铺", -390.5, 532.7, pi / 2)
    B(0, -0.91, 0.13, 28, 2.33, 9.41, window)
    for h in [0.16, 3.43, 6.83, 9.26]:
        B(0, -1.84, h, 28.1, 1.42, 0.35, "a18873")
    for u in np.linspace(-13.89, 13.89, 6):
        B(u, -1.96, 0.18, 0.39, 0.49, 9.32, "a99380")
    for j in range(48):
        B(-3.59 + j * 0.38, -2.65, 6.84, 0.113, 0.39, 3.68, "876856")
    B(-8.93, -2.64, 6.39, 10.74, 0.61, 2.47, "76503c")
    B(5.41, -2.55, 9.92, 18.34, 0.59, 0.41, "79594b")
    for u in (-12.8, -5.55, 1.22, 7.26, 13.78):
        B(u, -2.53, 0.18, 0.52, 0.46, 6.71, "765747")
    for x in (-11, -5.38, 0, 5.54, 11.07):
        B(x, -2.34, 0.28, 5.12, 0.18, 2.37, "2c3c3d")
        B(x, -2.34, 3.58, 5.12, 0.18, 2.72, "343b3d")
        for u in (-1.95, -0.91, 0.91, 1.95):
            B(x + u, -2.48, 0.18, 0.069, 0.117, 2.48, "aca394")
        for u in (-1.49, 1.49):
            B(x + u, -2.48, 3.45, 0.07, 0.117, 2.83, "938578")
        B(x, -2.67, 2.48, 4.92, 0.49, 0.092, "bcb099")
    for i in range(6):
        B(i * 5 - 12.5, -1.48, 9.56, 0.21, 0.22, 2.24, handle)
    B(0, -1.48, 11.8, 25.22, 0.24, 0.22, handle)
    # Secondary fascia, recessed shop doors and planters below the slats.
    m = layers3["block/生活区商铺"]
    apron = P([(-391, 518), (-386, 518), (-369, 543), (-371, 547), (-391, 547)]).difference(drive)
    m.skin(apron, 0.164, "c9c7c2", 0.03)
    ground_keep.append(apron)
    for j in range(5):
        u = -11.1 + 5.55 * j
        B(u, -2.68, 2.55, 5.34, 0.47, 0.89, ["5c4338", "66504b", "495a63", "58483c", "ada187"][j])
        for v in (-1.76, -0.66, 0.66, 1.76):
            B(u + v, -2.17, 0.21, 0.071, 0.32, 6.47, "888379")
        for z in (2.11, 5.96):
            B(u, -2.19, z, 5.24, 0.28, 0.079, gray)
        if j >= 2:
            B(u, -4.96, 0.15, 3.46, 0.88, 0.56, "684d3f")
            B(u, -4.96, 0.71, 3.36, 0.81, 0.52, "527635")
            for t in range(10):
                B(
                    u + 1.45 * cos(2.44 * t),
                    -4.94 + 0.31 * sin(t),
                    1.13,
                    0.33,
                    0.23,
                    0.28 + 0.13 * cos(t),
                    "698937",
                    0.62 * t,
                )
    from closeup import storefront

    storefront(m, B)
    # East wall of the science building, paired brick piers and glazed upper gallery.
    B = frame("B13 医学院楼", 68.4, -393, pi / 2)
    B(-10.52, -1.71, 9.11, 11.4, 4.07, 36.2, brick)
    B(-9.74, -3.79, 11.56, 0.87, 0.18, 31.91, window)
    for s in (-1, 1):
        B(s * 6.62, -3.73, 0.16, 2.45, 8.6, 44.5, brick)
    B(0, -3.02, 35.42, 14, 7.86, 6.4, window)
    for h in (35.4, 41.77):
        B(0, -3, h, 16, 8.31, 0.43, light)
    for u in np.arange(-5.2, 5.51, 1.38):
        B(u, -6.99, 35.8, 0.09, 0.23, 6, gray)
    # Characteristic passages around the B buildings, roof ducts run in parallel pairs.
    for i, idx in enumerate((63797, 63838, 63798, 63839, 63799, 63840), 3):
        m = layers3["block/B" + str(i)]
        # Keep the provisional outer ducts on the five-storey south bar.
        roof = shape(idx).intersection(box(0, -400, 350, m.south_bar_limit))
        g = (
            roof.intersection(axial(box(0, 101 if i % 2 else -184, 330, 180 if i % 2 else -110)))
            .buffer(-1.8)
        )
        for x, y, a, w, _ in sides(g.simplify(0.86)):
            if w < 22:
                continue
            B = m.frame(x, y, a)
            for v in (1.4, 2.07):
                dx, dy = xy(0, v, a)
                if not roof.covers(rect(x + dx, y + dy, w - 1, 0.31, a)):
                    continue
                B(0, v, 22.41, w - 1, 0.31, 0.27, light)
                for u in np.arange(1.85 - w / 2, w / 2 - 1, 5.8):
                    B(u, v, 21.54, 0.22, 0.19, 0.90, gray)
            for u in np.arange(4 - w / 2, w / 2 - 3, 10.6):
                dx, dy = xy(u, 2.99, a)
                if not roof.covers(Point(x + dx, y + dy).buffer(0.49)):
                    continue
                m.beam((x + dx, y + dy, 21.54), (x + dx, y + dy, 23.33), 0.45, 0.37, light, 9)
                m.beam((x + dx, y + dy, 23.33), (x + dx, y + dy, 23.46), 0.49, 0.47, gray, 9)
    # West residential towers, finish wall rather than deep balconies along the concrete core.
    for i, (key, X, Y, a) in enumerate(
        [
            ("E1 研究生宿舍西栋", 158.4, 751.2, 0),
            ("E2 研究生宿舍中栋", 316.3, 790.8, 0),
            ("E3 研究生宿舍东栋", 351.9, 790.8, 0),
        ]
    ):
        B = frame(key, X, Y, a)
        # Three portals, inset glass entrance doors and a light-coloured soffit.
        m = layers3["block/" + key]
        B(0, -0.68, 0.18, 19.53, 1.51, 7.13, "3e3937")
        B(0, -2, 6.94, 19.8, 3.08, 1.51, "aa8475")
        for z in (6.85, 8.45):
            B(0, -3.59, z, 19.94, 0.38, 0.156, "e5ddd2")
        for x in (-9.34, -3.66, 3.66, 9.34):
            B(x, -2.34, 0.16, 0.79, 2.44, 6.84, "a98277")
        from closeup import lobby

        lobby(m, B, layers3["fine/" + key].frame(X, Y, a), X, Y)
        for side in (-1, 1):
            B(side * 10.04, -2.29, 0.21, 1.62, 4.55, 9.53, "a17b70")
            B(side * 10.73, -4.58, 0.24, 0.18, 0.12, 9.54, light)
        B(4.71, -7.02, 0.14, 0.29, 0.28, 4.66, "383a39")
        B(4.71, -7.17, 2.06, 0.117, 0.051, 2.54, "efeee3")
        B(4.71, -7.02, 4.81, 0.4, 0.39, 0.13, handle)
        walk = rect(X, Y - 11, 18.6, 15).difference(drive)
        m.skin(walk, 0.169, "c9c7c2", 0.038)
        for j in range(7):
            band = rect(X, Y - 6.21 - j * 1.76, 8.2 if j < 4 else 18.53, 1.33).difference(drive)
            m.skin(band, 0.18, "a25f48")
        for side in [-1, 1]:
            m.skin(rect(X + side * 6.78, Y - 8.04, 4.59, 6.54), 0.192, "75914a")
        ground_keep.append(walk.buffer(1))


def works():
    data = json.loads(Path("source/worksites.json").read_text(encoding="utf8"))
    for k, n, h, key in [
        ("centerWest", 2, 17.7, "一站式学生社区西栋（在建）"),
        ("centerEast", 5, 24, "一站式学生社区东栋（在建）"),
    ]:
        g = P(data[k]).buffer(-0.91, join_style=2)
        g = g.difference(line(L([northXY(7, 0), northXY(north_start - 12, 0)]), 13))
        if n == 2:
            g = g.difference(rect(-147.7, 566.9, 22, 24, -0.36))
        m = Mesh("block/" + key)
        tags[key] = [*g.centroid.coords[0], h]
        blocks.append(g)
        m.skin(g.buffer(3).difference(drive), 0.132, "a59f8c", 0.017)
        # Only the visible concrete frame, no conjectural curtain wall.
        for j in range(1, n + 1):
            z = h * j / n
            m.skin(g, z, "bcbbb4", z - 0.38, "aaa59d")
            if j == n:
                m.skin(g.difference(g.buffer(-0.19)), z + 0.53, gray, z)
        for x, y, a, w, _ in sides(g):
            if w < 2.45:
                continue
            B = m.frame(x, y, a)
            for t in np.linspace(0.5 - w / 2, w / 2 - 0.5, 1 + ceil(w / 7.75)):
                B(t, 0.41, 0.11, 0.62, 0.64, h - 0.2, "a3a49d")
            for j in range(n):
                B(0, 0.23, h * j / n + 0.2, w, 0.28, 1.18, "80978a")
                B(0, 0.23, h * (j + 1) / n - 0.82, w, 0.67, 0.46, gray)
    tags["研究生宿舍二期（在建）"] = [229, 671, 3]
    m = Mesh("construction/研究生宿舍二期")
    for i in ("NW", "SW", "SE"):
        l = L(data[i])
        p = line(l, 31)
        site = p.buffer(3).difference(border)
        ground_keep.append(site)
        m.skin(site, 0.143, "b9a589", 0.015)
        m.skin(site.difference(site.buffer(-0.17)), 2.16, "728e8e", 0.15)
        for a, b in zip(data[i], data[i][1:]):
            edge = L([a, b])
            g = line(substring(edge, 2.25, edge.length - 2.25), 14)
            m.skin(g, 0.57, "aeaca6", 0.14)
            m.skin(g.difference(g.buffer(-0.41)), 1.08, "858984", 0.56)


def locations():
    for k, i, x, y in [
        ("北门", 8, 105, 856),
        ("北一门", 7, -291, 790),
        ("东一门", 7, -305, 184),
        ("东二门", 7, -300, 556),
        ("西一门", 21, -443, 11),
        ("西二门", 13, -632, 206),
        ("西三门", 19, -622, 402),
        ("西四门", 14, -630, 558),
        ("西门", 15, -185, -272),
        ("东门", 23, 239, 121),
    ]:
        p = snap(roads[i][0], (x, y))
        tags[k] = [*p, 1.75]
    for k, i, t in [
        ("甲工路", 8, 185),
        ("文雍路", 6, 483),
        ("尚德路", 6, 1608),
        ("尚德路北段", 11, 144),
        ("尚学路（西）", 7, 495),
    ]:
        q = roads[i][0].interpolate(t)
        tags[k] = [q.x, q.y, 0.53]
    tags.update(
        {
            "笃行路": [*promenade.interpolate(0.53, normalized=True).coords[0], 0.4],
            "博学桥": [37, 251, 1.4],
            "博学广场": [0, 247, 1],
            "尚学路（东）": [39, 117, 0.3],
            "C10 林荫路": [-469, 557.9, 0.1],
        }
    )
