"""Carriageway detail, lanes, pavement and on-sheet parking bays."""

from terrain import *

white = "efeee1"
iron = "526365"


def street_detail():
    m = Mesh("street/人行路与车位")
    fixed = join(
        [
            *blocks,
            *ground_keep,
            water,
            drive,
            disk(0, 0, 67),
            axial(box(66, -32, 365, 32)),
            box(-17, 125, 17, 388),
        ]
    )
    sh.prepare(fixed)
    # Original CAD parking outlines are closed paths. Never create cars or people.
    stalls = []
    for j in range(7):
        # P11 row against the curved edge of the small western car park.
        x = -225.4 + j * 2.55
        p = rect(x, -195.8 - 0.06 * (x + 216), 2.47, 5.33, -0.06)
        if not p.intersects(drive):
            stalls.append(p)
            m.skin(p.difference(p.buffer(-0.072)), 0.199, white)
    m.skin(line(L([(-227, -192), (-203, -190)]), 4.1), 0.062, "737b7d", -0.04)
    # Several rows meet the kerb (notably R17 and R18). Allow only
    # shallow overlaps, then trim the actual paint and paving clear.
    clear_kerb = drive.buffer(0.26)
    sh.prepare(clear_kerb)
    seen = set()
    for k in ["car", "建筑-停车场-车位", "停车", "停车场", "G-道路-停车位"]:
        for i, p in chains(k):
            if not p.is_ring or not 11 < p.length < 23:
                continue
            area = P(p)
            if not area.is_valid or not 8 < area.area < 22:
                continue
            if clear_kerb.intersects(area):
                if area.intersection(drive).area > 0.25:
                    continue
                area = area.difference(clear_kerb)
            if area.area < 8 or fixed.intersects(area):
                continue
            # Duplicate closed outlines in the parking layer (47936/46,
            # 47954/58, etc.) would draw coplanar white triangles twice.
            key = area.normalize().wkb
            if key in seen:
                continue
            seen.add(key)
            stalls.append(area)
            m.skin(area.difference(area.buffer(-0.092)), 0.199, white)
    if stalls:
        bays = join(stalls).buffer(0.43, quad_segs=2).buffer(-0.21, quad_segs=2)
        bays = bays.difference(drive.buffer(0.23))
        m.skin(bays, 0.18, "858881", 0.02)
        ground_keep.append(bays)

    def parcels(layer):
        a = [l for i, l in chains(layer)]
        return sh.get_parts(sh.polygonize([sh.union_all(a, grid_size=0.25)]))

    paths = []
    for g in parcels("人行路"):
        if 1 < g.area < 820:
            paths.append(g)
    # Trace pairs of drawn parallel footpath edges only; discard decorative hatch marks.
    lines = [
        l
        for i, l in chains("人行路")
        if l.length > 7 and l.length < 85 and l.distance(Point(-475, 410)) < 337 and len(l.coords) == 2
    ]
    idx = sh.STRtree(lines)
    for i, l in enumerate(lines):
        a, b = l.coords
        for j in idx.query(l, predicate="dwithin", distance=4.1):
            if j <= i:
                continue
            q = lines[j]
            if l.distance(q) < 1.46:
                continue
            c, d = q.coords
            if (
                abs((b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]))
                > 0.026 * l.length * q.length
            ):
                continue
            u, v = sorted(l.project(Point(x)) for x in (c, d))
            if v - u < 5:
                continue
            p, t = [l.interpolate(x) for x in (u, v)]
            paths.append(P([p, t, q.interpolate(q.project(t)), q.interpolate(q.project(p))]))
    foot = join(paths).difference(fixed).simplify(0.08)
    # The C6 and C7 models replace these paths, including their corners.
    from c7_plaza import CUT
    from volleyball import WALK

    m.skin(foot.difference(WALK).difference(CUT), 0.155, "c7bda7", 0.019)
    ground_keep.append(foot)
    beds = join(g for g in parcels("园林花坛") if 4 < g.area < 280).difference(fixed)
    m.skin(beds, 0.41, "536e34", 0.09)
    m.skin(beds.buffer(-0.24), 0.53, "74983c", 0.4)
    ground_keep.append(beds)
    print("Parking", len(stalls), "footpath m²", round(foot.area))
    # University avenue median fencing, hatched break and concrete gate apron.
    g, w = roads[3]
    t = g.project(Point(roads[26][0].coords[-1]))
    B = m.frame(0, 0, A)
    B(411, 0, 0.033, 66, 34.7, 0.052, "c5c3b9")
    for k in range(380, 433, 3):
        B(k, 0, 0.088, 0.036, 34.67, 0.009, "999b96")
    for v in range(-16, 17, 2):
        B(411, v, 0.092, 65.8, 0.035, 0.012, "aaaba5")
    for s in (-1, 1):
        B(403, s * 17.18, 0.094, 49.7, 0.29, 0.13, "d6d4c7")
        for k in (389, 394, 400, 405):
            B(k, 14.73 * s, 0.097, 0.42, 4.17, 0.026, white)
    for j in np.arange(-59, 59, 1.67):
        p = g.interpolate(t + j)
        q = g.interpolate(t + j + 1)
        C = m.frame(p.x, p.y, atan2(q.y - p.y, q.x - p.x))
        if 10 < j < 19:
            continue
        C(0, 0, 0.035, 0.19, 2.43, 0.031, white, -0.71)
        for s in (-1, 1):
            C(0, s * 1.17, 0.031, 1.68, 0.132, 0.028, white)
            C(0, s * 0.86, 0.05, 0.108, 0.104, 0.98, iron)
            for h in (0.26, 0.92):
                C(0, s * 0.86, h, 1.7, 0.075, 0.064, white)
            for a in (-0.63, -0.42, -0.21, 0.21, 0.42, 0.63):
                C(a, s * 0.86, 0.26, 0.038, 0.04, 0.65, white)
            for k in (4.72, 8.06):
                if int(j * 10) % 68 < 29:
                    C(0, k * s, 0.047, 1.68, 0.11, 0.016, white)
    # Road diamonds, corner drains and tactile kerb ramps at the most visited crossings.
    for i, c in [
        (14, (-506, 558)),
        (14, (-425, 558)),
        (13, (-523, 239)),
        (7, (-420, 406)),
        (6, (-105, 207)),
        (6, (-105, 297)),
        (6, (-105, 380)),
        (8, (105, 762)),
    ]:
        road, w = roads[i]
        t = road.project(Point(c))
        for s in (-1, 1):
            p = road.interpolate(max(0, t + s * 13))
            q = road.interpolate(road.project(p) + 0.7)
            if p.distance(q) < 0.1:
                continue
            B = m.frame(p.x, p.y, atan2(q.y - p.y, q.x - p.x))
            for a in (-1, 1):
                for b in (-1, 1):
                    B(0.68 * a, w * 0.247 * s + 0.34 * b, 0.037, 1.57, 0.114, 0.023, white, -a * b * 0.464)
            B(0, s * (w * 0.5 - 0.22), 0.028, 0.75, 0.34, 0.028, "35403c")
            for u in np.arange(-0.32, 0.34, 0.081):
                B(u, s * (w * 0.5 - 0.22), 0.058, 0.029, 0.31, 0.017, "84928c")
    # C10 side of the shaded avenue: upright frames and continuous rain cover.
    for i in (14,):
        road, w = roads[i]
        for h in range(6):
            X = -489 + h * 5.6
            Y = 557.9 - w / 2 - 2.34
            m.cuboid(X, Y, 2.43, 5.64, 1.79, 0.15, "45635b")
            for u in [-2.69, 2.69]:
                m.cuboid(X + u, Y - 0.52, 0.11, 0.095, 0.105, 2.4, iron)
            m.cuboid(X, Y - 0.43, 0.63, 5.23, 0.102, 1.52, "dfdbcd")
            for v in (-2.58, -1.31, 0, 1.31, 2.58):
                m.cuboid(X + v, Y - 0.368, 0.61, 0.051, 0.073, 1.59, iron)
            for z in (0.61, 2.14):
                m.cuboid(X, Y - 0.367, z, 5.29, 0.065, 0.065, iron)
            for v in np.arange(-2.58, 2.6, 0.37):
                m.cuboid(X + v, Y, 2.57, 0.053, 1.78, 0.032, "73817b")
            m.cuboid(X, Y - 0.45, 2.19, 5.43, 0.13, 0.12, iron)
    ground_keep.append(box(-494, 549, -455, 553.5))
