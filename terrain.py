from studio import *

A = atan2(-170, 278)


def axial(p):
    return rotate(p, A, origin=(0, 0), use_radians=True)


def path(s):
    return [tuple(map(float, z.split(","))) for z in s.split()]


# Control chain in sheet metres. Replace approximate stations with matched linework vertices.
survey = []
for name in ["大市政-中心线", "00-6月8日调整后道路中心线", "自编-道路中线"]:
    for i, l in chains(name):
        if l.length > 3.5:
            survey.append(l)
index = sh.STRtree(survey)


def trace(s, limit=3.7):
    guide = curve(path(s), 2)
    q = []
    for i in index.query(guide, predicate="dwithin", distance=limit):
        seg = survey[i]
        a, b = seg.coords[0], seg.coords[-1]
        if abs(guide.project(Point(a)) - guide.project(Point(b))) < dist(a, b) * 0.946:
            continue
        for x, y in seg.coords:
            p = Point(x, y)
            t = guide.project(p)
            if t > 1 and t < guide.length - 1 and guide.distance(p) < limit:
                q.append((t, x, y))
    q.sort()
    nodes = [(0, *guide.coords[0])]
    for t, x, y in q + [(guide.length, *guide.coords[-1])]:
        if t - nodes[-1][0] < 1:
            continue
        if t - nodes[-1][0] > 37:
            j = nodes[-1][0]
            for u in np.arange(j + 11, t - 9, 9):
                nodes.append((u, *guide.interpolate(u).coords[0]))
        nodes.append((t, x, y))
    return L([guide.coords[0], *[(x, y) for _, x, y in nodes[1:]], guide.coords[-1]]).simplify(0.14)


def snap(g, p):
    return g.interpolate(g.project(Point(p))).coords[0]


NW = trace("-703,649 -470,740 -280,814 -106,865 119,878 377,891 476,874", 6)
W = trace("-703,649 -670,602 -643,549 -631,483 -635,416 -654,365 -701,257", 5)
SW = trace("-701,257 -388,-78 -200,-286 123,-633")
SE = trace("123,-633 330,-305 416,-188 548,-48", 5)
# The peninsula has a concave east edge. Use short, controlled arc stations along the outer road.
E = trace(
    "476,874 471,779 456,720 428,626 371,514 338,469 283,402 253,367 230,325 215,269 214,230 221,191 248,128 279,91 316,62 371,35 548,-48",
    4,
)
rim = P([p for g in [SW, SE, L(list(E.coords)[::-1]), L(list(NW.coords)[::-1]), W] for p in g.coords]).buffer(
    0
)

mid = trace(
    "-388,-78 -351,-7 -298,135 -266,289 -254,411 -237,507 -201,596 -151,684 -123,749 -109,807 -104,862", 5
)
roads = [(NW, 22), (W, 19), (SW, 19), (SE, 24), (E, 14.5), (mid, 27)]
loop = trace(
    "-105,117 -105,399 -96,438 -71,469 -29,489 4,494 47,515 78,546 98,587 136,591 193,589 239,598 278,612 302,604 326,586 345,551 344,521 322,486 270,430 227,380 199,330 185,268 184,220 194,173 214,127 242,88 274,53 333,19 354,-6 357,-34 344,-64 181,-328 158,-349 120,-357 87,-348 61,-325 -146,-103 -171,-62 -170,-28 -157,12 -132,47 -112,91 -105,117",
    4,
)
roads.append((loop, 9))


def road(s, w=9, connect=None, fit=True):
    g = trace(s) if fit else curve(path(s), 1)
    ps = list(g.coords)
    if connect:
        for idx, j in zip((0, -1), connect):
            if j is not None:
                ps[idx] = snap(roads[j][0], ps[idx])
    roads.append((L(ps).simplify(0.12), w))


road(
    "-308,802 -285,735 -290,668 -313,611 -354,555 -401,488 -420,419 -420,354 -405,282 -371,219 -322,184 -283,182",
    9,
    (0, 5),
)  # 7
road("105,877 105,632 101,601 95,580 85,558", 9, (0, 6))
road("-286,175 -194,117 -104,117", 9, (5, 6))
road("-191,117 -165,94 -152,56 -153,25 -163,1", 8.5, (9, 6))
road(
    "106,830 190,830 255,845 315,857 409,852 445,832 452,796 427,697 395,610 373,565 357,556 340,569",
    8.8,
    (8, 6),
)
road("105,830 -19,830 -30,830 -30,819 -30,764 -30,755 -19,755 105,755", 5, (8, 8))
road("-699,211 -588,240 -386,240", 8.7, (2, 7))
road("-642,560 -468,560 -352,557", 7.6, (1, 7), False)
road("-200,-286 -108,-159 -101,-145", 9, (2, 6))
road("-167,-243 -127,-265 -148,-296 -90,-359 54,-517 150,-517 178,-480 178,-336", 6, (15, 6))
road("178,-357 229,-382 227,-395 162,-502", 5, (16, 16))
road("-83,-268 -83,-359 -16,-359 -16,-418", 5, (None, 16))
road("-644,403 -591,403 -590,425 -523,425 -519,413 -422,413", 4.8, (1, 7), False)
road("-590,404 -590,384 -528,384 -521,393 -421,393", 4.8, (19, 7), False)
road("-435,240 -434,200 -398,171 -376,127 -405,85 -403,57 -421,39 -428,15 -455,-6", 5.6, (13, 2), False)
road("-518,560 -518,611 -518,618 -507,618 -394,618 -386,618 -386,627 -386,690 -289,691", 4.8, (14, 7), False)
road("214,126 260,94", 7.4, (6, 4))
for sign in (-1, 1):
    p = [xy(a, sign * b, A) for a, b in [(326, 33), (355, 33), (369, 32), (376, 20), (377, 7)]]
    p[0] = snap(loop, p[0])
    roads.append((curve(p), 9.4))
roads.append((L([xy(369, 0, A), snap(SE, xy(441, 0, A))]), 35))
road("240,466 240,413 247,407", 4.8, (None, 6))
road("241,467 268,465 289,449", 4.8, (27, 6))
road("355,-29 379,0 441,-19 468,-45 434,-98 402,-152 392,-204", 5.2, (6, 3), False)
road("258,-211 312,-248 314,-270", 5, (6, 3), False)
import streets

streets.combine(roads)
from calibrate import align

align(roads)
mid = roads[5][0]
loop = roads[6][0]


# The aerial photograph shows a third, curved approach around a planted
# triangle at the south end of Jiagong Road. Its tangent points are estimated.
slip = curve([snap(roads[8][0], (105, 638)), (116, 619), (127, 608), (140, 599), snap(loop, (152, 591))], 3)


# R33 flares into the south plaza. Its two returns end on the
# same transverse edge. A round buffer cap cut a notch in the paving.
gym_y = roads[33][0].coords[0][1]
gym_approach = P([
    (points(62074)[0][0], gym_y), *points(62076), *points(62083),
    (points(62082)[0][0], gym_y),
])


def roadway(margin):
    strips = [g.buffer(w / 2 + margin, quad_segs=5) for g, w in roads]
    strips[33] = gym_approach.buffer(margin)
    if margin:
        # Gym south walk, edges 62050–52 and 62079. Use the ~3 m
        # setback along R09, ending inside the intersecting streets.
        axis, width = roads[9]
        strips[9] = axis.buffer(width / 2 + 3, quad_segs=5)
    strips.append(slip.buffer(4.5 + margin))
    strips[26] = roads[26][0].buffer(17.5 + margin, cap_style="flat")
    strips.append(axial(box(366.2, -26.4, 375, 25.8)).buffer(margin))
    return join(strips).buffer(4.9, quad_segs=4).buffer(-4.9, quad_segs=4).simplify(0.085)


drive = roadway(0).union(gym_approach)  # Retain both narrow tips after filleting the junctions.
border = roadway(2.58)
lawns = sh.from_wkb(Path("source/lawns.wkb").read_bytes())


# Signed sheet entity numbers, negative when traversed in reverse. The
# small gaps between adjacent survey segments are joined with straight lines.
def trace_edges(*entities):
    return [p for i in entities for p in points(abs(i))[:: 1 if i > 0 else -1]]


# Northern return of the Yun Lake promenade. The drawing has a square corner
# at 39640/39641. Both views along the lake show a rounded, planted return.
bank_x, bank_y = points(39640)[-1]
north_shore = L(
    [
        (17, bank_y),
        *[(bank_x - 9.5 + 9.5 * cos(a), bank_y + 9.5 + 9.5 * sin(a)) for a in np.linspace(-pi / 2, 0, 32)],
        points(35188)[-1],
    ]
)

# Yun Lake, stepped cascade by A5 and Qin Lake. 42901 is the measured
# revision of the western shore, not the earlier proposed landscaping.
east_bank = [
    (17, 126),
    *trace_edges(35190, -35191),
    *points(35192)[1:],
    (60, 281),
    (65, 322),
    *trace_edges(35227, -35202, *range(35206, 35211)),
    *trace_edges(
        *range(35353, 35359),
        35352,
        35351,
        35349,
        35350,
        35348,
        35347,
        35346,
        35345,
        35344,
        -35193,
        35295,
        35299,
        35307
    ),
]
qin_bank = trace_edges(-35189, -30574, -42902, 42905, 42906, 42907, -42908, -42904, -42901)
isle = P(trace_edges(30572, -30566, -30567, 30568, -30569, 30570, -30571))
pond = P(
    [
        *east_bank,
        *qin_bank,
        (78.3, 454.4),
        (81.2, 454.4),
        (81.2, 436.4),
        (73.5, 436.4),
        (73.5, 389.3),
        (75.5, 389.3),
        (75.5, points(35188)[0][1]),
        *list(north_shore.coords)[::-1],
    ]
).difference(isle)

# The separate cove behind Renhouli and the pond around B1 are both
# visible on the campus guide. Stop at the roads, not the buried channels.
reed_islet = ease(P(path("282,505 290,512 302,511 304,508 293,501 284,501")), 2)
cove = shape(30575).difference(reed_islet)
east_pond = P(trace_edges(30616, 30619, -30620, 30617, 30618))
# Outer waterline beside the concert hall. Retain the gap for the footpath.
moon = P(
    trace_edges(
        36648,
        36649,
        36650,
        -36651,
        -36652,
        36653,
        -36654,
        -36655,
        36656,
        -36657,
        36658,
        36694,
        36720,
        -36721,
        -36722,
        36723,
        36718,
        -36719,
    )
)
moon_walk = L([(-107, -150), (-49, -72), (-37, -54)])
bay = (
    P(path("15,107 85,107 115,95 125,47 103,11 66,-12 42,0 12,48"))
    .difference(disk(0, 0, 47, 60))
    .difference(ease(box(32, 37, 120, 102), 24))
)
pond = join([pond, bay, cove, east_pond, moon.difference(line(moon_walk, 9))])
water = pond.difference(border)
promenade = streets.shore_walk(water)
landscape = (
    lawns.intersection(rim)
    .difference(
        join([border, water.buffer(0.41), line(promenade, 5.3), disk(0, 0, 64), axial(box(57, -36, 322, 36))])
    )
    .buffer(-0.17)
    .buffer(0.17)
    .simplify(0.13)
)
