from terrain import *

white = "f4f0e4"
fence = "2d5048"


def courts():
    import basketball
    import dorm_courts
    import hotel_sports
    import south_courts
    import table_tennis
    import volleyball
    import west_courts
    from swimming import pools
    from tennis import complex_site

    pools()
    complex_site()
    basketball.build()
    hotel_sports.build()
    south_courts.build()
    volleyball.build()
    m = Mesh("sport/宿舍区球场周边")
    ground_keep.extend(dorm_courts.beds())

    # Narrow planted margins on the court sides of the through path.
    for index, side in [(56738, -1), (56748, 1)]:
        edge = L(points(index))
        strip = edge.buffer(1.5 * side, single_sided=True).difference(border)
        m.skin(strip.segmentize(0.8), 0.125, "788f51", -0.06)
        m.skin(strip.buffer(-0.34).segmentize(0.8), 0.62, "668047", 0.1, "496535")
        ground_keep.append(strip)

    west_courts.build()
    dorm_courts.build()
    table_tennis.build()


# Centres and axes from arc pairs 44928..44938 / 49233..49251.
# x, y, rotation, half straight, inner radius, sprint side, name
SOUTH_OUTER = 46.26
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
    pad = oval(50.52).union(sprint.buffer(0.66)).difference(border)
    ground_keep.append(pad.buffer(0.65))
    outer = SOUTH_OUTER if side < 0 else 50.08
    running = oval(outer).union(sprint)
    assert running.disjoint(border)
    # Triangles spanning the bank used to pierce the red lanes. Fit
    # the green runoff to the actual outer line and leave the walk clear.
    m.skin(pad.difference(running), 0.15, "4f9787")
    m.skin(running, 0.19, "b45643", -0.04)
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
