"""Second-pass centre lines reconstructed in the existing metric frame."""

from studio import *

labels = [
    "北侧外环",
    "西侧外环",
    "西南外环",
    "南门外环东路",
    "东侧外环",
    "中环东路",
    "教学区环路",
    "生活区环路",
    "北门主路",
    "体育馆南路",
    "篮球场东侧路",
    "东北环线",
    "交流中心环线",
    "一饭西侧横路",
    "C10 与 C17 间校道",
    "南侧入口支路",
    "医学院南路",
    "B12 东南支路",
    "南区西内街",
    "C9 南侧路",
    "C8 北侧路",
    "C 区与 D 区之间",
    "北宿舍内街",
    "东侧出入口",
    "南门西车道",
    "南门东车道",
    "校门前广场",
    "B11 东侧支路",
    "B11 东北出口",
    "B1 外侧路",
    "B2 外侧路",
    "C12 东侧巷",
    "C13 南北巷",
    "体育馆前场",
    "医学院西南支路",
    "一饭西宿舍南北通道",
    "C4 与 C5 南街",
    "C3 西侧路",
    "C2 门前巷",
    "C1 门前巷",
    "C1 至 C3 横路",
    "西门田径场停车支路",
]


def align(roads):
    def adopt(i, pts, width=None):
        val = L(pts), width or roads[i][1]
        if i == len(roads):
            roads.append(val)
        else:
            roads[i] = val

    def snap(i, p):
        g = roads[i][0]
        return g.interpolate(g.project(Point(p))).coords[0]

    def reset(i, s, j):
        pts = list(roads[i][0].coords)
        pts[s] = snap(j, pts[s])
        adopt(i, pts)

    a = [
        snap(2, (-387.71, -77.73)),
        (-370.31, -47.13),
        (-354.57, -15),
        (-339.85, 17.5),
        (-326.33, 50.57),
        (-313.93, 84.35),
        (-302.7, 118.86),
        (-293.18, 151.78),
    ]
    adopt(5, [*curve(a, 2).coords, *substring(roads[5][0], 288, roads[5][0].length).coords])
    reset(7, -1, 5)
    reset(9, 0, 5)
    # Gym south fork. The mapped road continues straight east here.
    # 62017 ends on the western approach, slightly west of the bend.
    # Use that endpoint as a shared node rather than snapping the branch
    # to the old rounded shortcut through the north sidewalk.
    through, spur = roads[9][0], roads[10][0]
    branch = points(62017)[-1]
    adopt(9, [
        *(p for p in through.coords if p[0] < points(61976)[-1][0]),
        *reversed(points(61976)), points(61974)[1], branch,
        *points(61983), *points(61985),
        *(p for p in through.coords if p[0] > points(61985)[-1][0]),
    ])
    adopt(10, [
        *reversed(points(62017)), *reversed(points(62015)[:-1]),
        *(p for p in spur.coords if p[1] < points(62015)[0][1]),
    ])
    # The two straight kerbs are parallel, including the light-paved
    # approach. Keep the plaza end, where the drawn kerbs turn outwards.
    west, east = points(62074)[0][0], points(62082)[0][0]
    x = (west + east) / 2
    adopt(33, [snap(9, (x, roads[33][0].coords[0][1])),
               (x, points(62076)[-1][1])], east - west)

    # B12 east: the branch leaves at a right angle (62263), then
    # rejoins the medical road at 47788. The old polyline cut across
    # both forks and continued past the merge to the south bend.
    north, south = points(62263)[0], points(47788)[0]
    medical = roads[16][0]
    adopt(16, [
        medical.coords[0], north, south, *points(47787),
        *reversed(points(47776)[:-1]), points(47769)[0],
        *(p for p in medical.coords if p[0] < points(47769)[0][0]),
    ])
    adopt(17, [
        *points(62263), points(62258)[1], *points(62260), *points(62262),
        points(47777)[1], *points(47779), *points(47781), *points(47783), south,
    ])

    # South inner street. Independent kerb pairs 47819/20 and 47274/47344
    # bracket six metres on the two legs. Preserve the shared R34 endpoint.
    adopt(18, roads[18][0].coords, 6)

    # East entrance, between 29922/23. Tie both ends to the ring roads.
    adopt(23, [snap(6, points(40499)[0]), snap(4, points(40501)[-1])], 12)

    # North of B11 the long arcs 25118/24 bracket the dashed axis, not
    # the competing diagonal 29991. Stop at the T with R27.
    arc = L([p for i in range(25515, 25520) for p in points(i)])
    node = arc.interpolate(arc.project(Point(points(29985)[0]))).coords[0]
    adopt(27, [node, *list(roads[27][0].coords)[1:]])
    exit_arc = substring(arc, arc.project(Point(node)), 0)
    adopt(28, [*list(exit_arc.coords)[:-1], snap(6, points(25515)[0])], 5)

    adopt(14, [snap(1, (-649.8, 557.9)), (-642, 557.9), (-361, 557.9), snap(7, (-353, 557.9))])
    reset(22, 0, 14)
    reset(32, 0, 14)
    # Court loop. Preserve both reverse curves through the paved crossing.
    # ROAD2 49379 contains the inner edges of the two straight sections.
    ring = points(49379)
    north_width = points(49292)[0][1] - ring[5][1]
    south_width = ring[4][1] - points(49294)[0][1]
    fork = (points(49390)[0][0], points(49262)[0][1])
    adopt(
        19,
        [
            snap(1, points(49262)[1]),
            points(49262)[0],
            fork,
            *reversed(points(49391)),
            *reversed(points(49393)),
            *points(49394)[1:],
            snap(7, points(49387)[1]),
        ],
        north_width,
    )
    adopt(
        20,
        [
            fork,
            *points(49392),
            *points(49396),
            *points(49397)[-2::-1],
            snap(7, points(49395)[1]),
        ],
        south_width,
    )
    adopt(35, [snap(13, (-524.4, 239.9)), (-524.4, 180.7)], 10)
    adopt(36, [(-556, 180.7), (-430, 180.7), snap(21, (-405, 181))], 4)
    adopt(37, [(-485.7, 180.7), (-485.7, 118.6)], 4)
    adopt(38, [(-485.7, 147.3), (-518, 147.3), (-541, 170), (-541, 180.7)], 4)
    adopt(39, [(-464.2, 118.6), (-464.2, 92.7), (-469.5, 79), (-479, 68)], 4)
    adopt(40, [(-485.7, 118.6), (-415, 118.6), snap(21, (-381, 118.6))], 4)
    adopt(
        41,
        curve([snap(15, (-149, -211)), (-176, -192), (-188, -185), (-203, -185), (-220, -189)], 2).coords,
        6,
    )
    assert len(roads) == len(labels)
