"""The stepped promenade, staggered footbridge and tree pits along 韵湖."""

from terrain import *

# Two rectangular spans share a corner square. Both have the same clear
# axis through the overlap. Line 38687 is the edge of the west landing.
west, north = points(40519)
inside, low = points(40520)
corner, outer = points(40521)
end = points(40523)[-1]
landing = box(16.21, points(38687)[1][1], west[0], points(38687)[0][1])
span = P([west, corner, outer, end, points(38746)[-1], low, inside, points(40522)[-1]])
deck = span.union(landing)
mid_x = (inside[0] + corner[0]) / 2
high_y = (west[1] + inside[1]) / 2
low_y = (low[1] + inside[1]) / 2
centre = L([(16.6, high_y), (mid_x, high_y), (mid_x, low_y), (74.1, low_y)])

# Each position is also shown in the older 37502..37531 and 39436..39454
# set of paving lines. Use only one copy of each outline.
pits = [
    38691,
    38692,
    38696,
    38697,
    38698,
    38699,
    38700,
    38705,
    38706,
    38707,
    38716,
    38717,
    38718,
    38719,
    38720,
    38723,
    39619,
    39620,
    39621,
    39622,
    39623,
    39628,
    39629,
    39630,
    39631,
    39632,
]
terraces = [
    (38669, 38668, 38667, 38670, 38685),
    (37423, 37422, 37421, 37415, 37424),
    (39607, 39608, 39609, 39604, 37424),
]


def crossing():
    m = Mesh("deck/韵湖折桥")
    trim = Mesh("shore/韵湖桥缘")
    # Open spans in the low-angle campus photo, with planters on both sides.
    m.skin(span, 0.52, "c8c4b8", 0.095, "878778")
    m.skin(landing, 0.415, "b3afa7", -0.29, "90877b")
    for i in (40519, 40520, 40521, 40522, 40523, 38746):
        a, b = points(i)
        g = L([a, b])
        # The two ends continue onto land. Leave the waterside returns closed.
        if g.length > 25:
            g = substring(g, 0, g.length - 5.9)
        edge = line(g, 0.94).intersection(span)
        trim.skin(edge, 1.03, "a9ada5", 0.51, "8e948b")
        trim.skin(edge.buffer(-0.049), 1.09, "c7c5ba", 1.02)
        hedge = edge.buffer(-0.092)
        trim.skin(hedge, 1.285, "64803f", 1.08)
        for t in np.arange(0.55, g.length - 0.2, 1.15):
            p = g.interpolate(t)
            crown = disk(p.x, p.y, 0.64, 4).intersection(hedge)
            trim.skin(crown, 1.4 + 0.055 * sin(t * 4), "78953b", 1.28)
    for x in [27.3, 36.5, 44.3, 53.7, 60.1]:
        y = high_y if x < 40 else low_y
        for s in [-1, 1]:
            trim.cuboid(x, y + 2.77 * s, -0.42, 0.65, 0.68, 0.6, "747976")
    for x in np.arange(26.5, 74, 1.37):
        trim.skin(box(x, low[1], x + 0.042, west[1]).intersection(span), 0.533, "a7a299")
    for y in np.arange(236.2, 265, 1.47):
        trim.skin(box(16.22, y, west[0], y + 0.05), 0.428, "968f86")
    for s in (-1, 1):
        y = 250.46 + 14.58 * s
        trim.cuboid(21, y, 0.397, 8.31, 0.44, 0.18, "d1c9bd")
    ground_keep.append(deck.buffer(1))
    tags["韵湖折桥"] = [mid_x, high_y, 1.6]


def embankment(plant):
    crossing()
    stone = Mesh("relief/韵湖西岸台阶")
    edge = Mesh("shore/韵湖西岸")
    # Four narrow treads between successive drawn edges. Drop from the
    # shaded walk to the lake and cut around the projecting bridge landing.
    for indices in terraces:
        y, Y = sorted(p[1] for p in points(indices[0]))
        xs = [points(i)[0][0] for i in indices]
        for j, (x, X) in enumerate(zip(xs, xs[1:])):
            top = 0.58 - j * 0.133
            tread = box(x, y, X, Y).difference(landing)
            stone.skin(tread, top, "bcb7ae", -0.21, "888681")
            edge.skin(box(X - 0.11, y, X - 0.043, Y).difference(landing), top + 0.013, "e0ded5")
            for v in np.arange(y + 0.5, Y, 2.36):
                if X > 16.21 and landing.bounds[1] < v < landing.bounds[3]:
                    continue
                edge.cuboid((x + X) / 2, v, top + 0.003, X - x, 0.035, 0.011, "8d8982")
        stone.skin(box(12.75, y, xs[0], Y), 0.402, "aca99e", 0.2)
    # Raised stone edges and smooth caps between flights.
    for a, b in [(126.1, 137.8), (188.4, 226.3), (276.4, 314.3), (363, 376)]:
        edge.skin(box(14.32, a, 16.97, b), 0.309, "c6c1ba", 0.14)
        for y in np.arange(a, b - 1, 2):
            edge.cuboid(14.79, y + 0.95, 0.3, 0.91, 1.976, 0.43, "b6b4ad")
            edge.cuboid(14.79, y + 0.95, 0.73, 1.01, 1.985, 0.079, "d0cec7")
    for i in pits:
        g = shape(i)
        x, y = g.centroid.coords[0]
        if plant(x, y, 0.37, 4.42 + 0.49 * cos(y), 3):
            edge.skin(g.buffer(0.17, join_style="mitre"), 0.39, "cecbc3", 0.23)
            edge.skin(g, 0.405, "749546")
            edge.beam((x, y, 0.41), (x, y, 1.54), 0.144, 0.115, "e7e4dc", 10)
    for i in [37867, 37869, 37871, 37872, 39493, 39495, 39497, 39499]:
        edge.skin(line(L(points(i)), 0.91), 0.249, "dcdad0")
    tags["韵湖西岸台阶"] = [15, 182, 0.8]
    tags["韵湖北段"] = [28, 338, 1.6]
