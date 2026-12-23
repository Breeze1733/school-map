"""Badminton courts and approaches at C7 through C11.

Use the long centrelines on the sheet. A gentle eastward terrain grade
supports level playing rectangles joined only in the margin between them.
The heights and details are estimates, see study/references.md.
"""

from itertools import pairwise

import numpy as np
import shapely as sh

import badminton
from court_details import grilles
from terrain import Mesh, box, ground_keep, points, rect, tags

LAYER = "sport/C9 与 C11 羽毛球场"
WIRE = "net/C9 与 C11 羽毛球场"
WALK, LINK = "c7bda7", "bbb3a2"
HALF = 3.20  # flat through the outside edge of the net post bases
DEPTH = 7.60


class Row:
    def __init__(self, label, first, count, *, slope=0.015, depth=DEPTH, right=None):
        self.label = label
        self.axes = range(first, first + count * 12, 12)
        self.xs = sorted(points(i)[0][0] for i in self.axes)
        self.y = float(np.mean([p[1] for p in points(first)]))
        self.left, self.right = self.xs[0] - 3.88, right if right is not None else self.xs[-1] + 3.88
        self.south, self.end = self.y - depth, self.y + depth
        self.slope = slope
        self.pad = box(self.left, self.south, self.right, self.end)
        self.stations = [self.left, *(x + d for x in self.xs for d in (-HALF, HALF)), self.right]
        # The outer apron edges stay on the site grade. Between the post
        # bases each interval is either flat or a short sloping transition.
        self.offsets = [0, *([slope * HALF, -slope * HALF] * len(self.xs)), 0]
        if right is not None:
            self.offsets[-1] = 0.155 - badminton.FLOOR

    def offset(self, x):
        return np.interp(x, self.stations, self.offsets)

    def slabs(self):
        for a, b in pairwise(self.stations):
            yield box(a, self.south, b, self.end)

    def nets(self):
        for x in self.xs:
            yield rect(x, self.y, 6.38, 0.22)


class NorthRow(Row):
    def __init__(self, label, first, north, approaches):
        super().__init__(label, first, 5)
        self.north = north
        self.walk = box(self.left, self.end, self.right, north)
        self.gates = [
            (box(a + HALF, start, b - HALF, self.south), height)
            for (a, b), (start, height) in zip(pairwise(self.xs), approaches, strict=True)
        ]


# The first two C9 links abut the brick path in the modelled courtyard.
# The remaining approaches meet the paired generic footpath strips.
C9 = NorthRow("C9 北羽毛球场", 57774, points(57164)[0][1], [(452.78, 0.143)] * 2 + [(452.232, 0.155)] * 2)
C11 = NorthRow("C11 南羽毛球场", 57834, points(57143)[0][1] + 0.5, [(454.644, 0.155)] * 4)
ROWS = (C9, C11)


def build():
    m, wire = Mesh(LAYER), Mesh(WIRE)
    for row in ROWS:
        build_row(m, wire, row)
        approaches(m, row)
    build_courtyards()


def build_row(m, wire, row):
    centre = row.xs[len(row.xs) // 2] if len(row.xs) % 2 else float(np.mean(row.xs))
    tags[row.label] = [centre, row.y, 1.3]
    # Preserve the exclusion strip used to seed the surrounding trees.
    for x in row.xs:
        ground_keep.append(rect(x, row.y, 7.54, 15.28).buffer(0.48))
    solid_start, wire_start = len(m.v), len(wire.v)
    courts = sh.union_all([badminton.court(m, wire, x, row.y, north=True) for x in row.xs])
    for slab in row.slabs():
        a, _, b, _ = slab.bounds
        drain = box(a, row.end - 0.23, b, row.end)
        grilles(m, [drain], badminton.FLOOR)
        m.skin(slab.difference(drain).difference(courts), badminton.FLOOR, badminton.RED)

    # The grade grid is linear here. Subtract its local tilt on each
    # court, including the paint, post bases, binding and net panels.
    for mesh, start in ((m, solid_start), (wire, wire_start)):
        vertices = np.array(mesh.v[start:])
        vertices[:, 2] += row.offset(vertices[:, 0])
        mesh.v[start:] = vertices.tolist()


def approaches(m, row):
    # Match both ends of the links, including the crossfall at the posts.
    def surface(x, y):
        return badminton.FLOOR + row.offset(x)

    for a, b in pairwise(row.stations):
        span = box(a, row.end, b, row.north)
        m.skin(span, lambda x, y: 0.155 if y == row.north else surface(x, y), WALK)
    links = []
    for gate, height in row.gates:
        # Use the uphill diagonal. The steepest longitudinal and
        # transverse gradients then lie on opposite triangles.
        a, lo, b, hi = gate.bounds
        m.quad((a, lo, height), (b, lo, height), (b, hi, surface(b, hi)), (a, hi, surface(a, hi)), LINK)
        links.append(gate)

    # Close the exposed edges only. The south links meet existing paving
    # without skirts across their mouths.
    site = sh.union_all([row.pad, row.walk, *links])
    def top(x, y):
        if y == row.north:
            return 0.155
        if y < row.south:
            return next(h for gate, h in row.gates if gate.bounds[1] == y)
        return surface(x, y)

    for a, b in pairwise(sh.orient_polygons(site).exterior.coords):
        if a[1] == b[1] and a[1] < row.south:
            continue
        m.quad((*a, -0.08), (*b, -0.08), (*b, top(*b)), (*a, top(*a)), "ad9881")


# The south rows have a walk on each side. C7 meets the plaza along
# its east edge, C8 has a short spur to the brick walk by the dorm.
C7 = Row("C7 北羽毛球场", 57959, 3, slope=0.01, right=-578.028)
C8 = Row("C8 南羽毛球场", 52495, 8)
LANE = Row("C8 与 C9 间羽毛球场", 57678, 8, slope=0.02, depth=7.02)
# Ease the outer margins without changing either end court.
LANE.offsets[0], LANE.offsets[-1] = 0.02, -0.02
COURTYARDS = (C7, C8, LANE)
COURT = "sport/C7 至 C9 羽毛球场"
MESH = "net/C7 至 C9 羽毛球场"
BRICK = "bf947e"
SPUR = box(-477.7, 354.90, -475.3, 357.11625)


def walks(row):
    if row is C7:
        return [box(row.left, 334.2, row.right, row.south), box(row.left, row.end, row.right, 353.25)]
    if row is C8:
        return [box(row.left, 335.174, row.right, row.south), box(row.left, row.end, row.right, SPUR.bounds[1])]
    # The two verges are interrupted by hedge and tree beds. Keep each
    # transition inside the gap between the flat post foundations.
    return [box(a + HALF, lo, b - HALF, hi)
            for a, b in pairwise(row.xs)
            for lo, hi in ((392.60, row.south), (row.end, 411.28))]


def walk_sections(row):
    for walk in walks(row):
        a, lo, b, hi = walk.bounds
        xs = [a, *(u for u in row.stations if a < u < b), b]
        for x, u in pairwise(xs):
            yield box(x, lo, u, hi)


def build_courtyards():
    m, wire = Mesh(COURT), Mesh(MESH)
    for row in COURTYARDS:
        build_row(m, wire, row)
        # The tiled aprons pick up the crossfall of the court margins
        # at one edge and return to the local pavement at the other.
        def height(x, y):
            if row is C8 and y == SPUR.bounds[3]:
                return 0.143
            if y == row.south or y == row.end:
                return badminton.FLOOR + row.offset(x)
            if row is LANE:
                return 0.153 if y < row.y else 0.178
            return 0.155

        for slab in walk_sections(row):
            a, lo, b, hi = slab.bounds
            corners = [(x, y, height(x, y)) for x, y in ((a, lo), (b, lo), (b, hi), (a, hi))]
            # The north road is lower. Reverse the diagonal to put the
            # greater fall on the triangle with the gentler cross slope.
            if lo == row.end or row is LANE:
                corners = corners[1:] + corners[:1]
            m.quad(*corners, WALK)
        site = sh.union_all([row.pad, *walks(row)])
        if row is C8:
            m.skin(SPUR, lambda x, y: 0.155 if y == SPUR.bounds[1] else 0.143, BRICK)
            site = site.union(SPUR)
        # Retain the height breaks along exposed edges beside the hedges.
        for p, q in pairwise(sh.orient_polygons(site).exterior.coords):
            m.quad((*p, -0.08), (*q, -0.08), (*q, height(*q)), (*p, height(*p)), "ad9881")


# Hedge extents follow the paired lines on the plan. Split each hedge
# around its tree well instead of running solid foliage through the trunk.
def beds():
    for i in [56741, *range(56750, 56775, 4), *range(56778, 56807, 4)]:
        edge = points(i)
        other = points(i + (4 if i == 56741 else 3))
        yield sh.Polygon([*edge, *reversed(other)])


def by_lane(x, y):
    return -503 < x <= -438 and (abs(y - 393.72) < 0.1 or abs(y - 410.17) < 0.1)


def roadside_tree(x, y):
    """Fit the existing planted rows along the hedge segments."""
    if not by_lane(x, y):
        return None
    # The seeded 7.44 m street spacing is tighter than the court pitch.
    # The ninth tree stands beyond the last hedge.
    index = round((x + 499.32) / 7.44)
    if index == len(LANE.xs):
        return -438.0, y
    centre = LANE.xs[index]
    return max(centre - 1.9, min(x, centre + 1.9)), y


def well(x, y):
    return rect(x, y, 1.50, 1.24)


def plant_verges(m, trees):
    pits = [well(*p) for x, y, *_ in trees if (p := roadside_tree(x, y))]
    holes = sh.union_all(pits)
    for bed in beds():
        g = bed.difference(holes.buffer(0.04, join_style=2))
        m.skin(g.segmentize(0.5), 0.31, "605e42", 0.12)
        m.skin(g.buffer(-0.045).segmentize(0.5), 0.89, "678142", 0.29, "425e30")
    for pit in pits:
        soil = pit.buffer(-0.09)
        m.skin(pit.difference(soil).segmentize(0.4), 0.24, "a99f8d", 0.11)
        m.skin(soil.segmentize(0.4), 0.19, "746348", 0.11)


# Wing indices in source/residences.json. Only these two south-facing
# galleries have the projecting two-step entrance in wings.py.
DOORS = [("block/C10 宿舍", 6, C9), ("block/C11 宿舍", 5, C11)]
APRON = "entry/C10 与 C11 球场侧"
STONE = "c0b098"


def build_aprons(grid, data):
    from grades import level
    from terrain import layers3

    m = Mesh(APRON)
    for name, index, row in DOORS:
        _, datum = data["wings"][name][index]
        block = layers3[name]
        lower = np.array(block.south_steps[index])
        x, y, foot = lower.min(axis=0)
        u = lower[:, 0].max()
        points_xy = np.array([[x, row.north], [u, row.north], [u, y], [x, y]])
        heights = np.full(4, 0.155)
        heights[2:] = datum + foot - level(grid, points_xy[2:])
        top = [(a, b, h) for (a, b), h in zip(points_xy, heights)]
        m.quad(*top, STONE)
        for i, j in ((1, 2), (3, 0)):
            a, b = top[i], top[j]
            m.quad((*a[:2], -0.08), (*b[:2], -0.08), b, a, "ad9881")
