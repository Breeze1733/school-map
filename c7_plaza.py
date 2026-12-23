"""C7 garden court. Interpret the grouped outlines on the planning sheet.

Heights, planting and finishes are estimates. See study/references.md.
"""

from itertools import pairwise

import numpy as np
import shapely as sh

from dorm_courts import C7
from residence_site import graded_surface
from terrain import Mesh, P, box, layers3, points

LAYER = "site/C7 北侧庭院"
FLOOR, SOIL = 0.155, 0.17
PAVERS, BANDS, TRIM, WALK = "c7bda7", "bc9079", "ae9e8f", "c7c2b7"
INLAY, SLAT = "e4d9bd", "a6653f"

# Match the snapped footpath at the southeast corner. The separate arc
# on the sheet sits slightly outside the two straight tangent lines.
WEST, SOUTH = points(57015)[0]
EAST = round(points(56968)[0][0] / 0.012) * 0.012
NORTH = points(56975)[0][1]
arc = np.array(points(57319))
arc = (arc - arc[0]) / (arc[-1] - arc[0])
arc = [EAST, points(56968)[0][1]] + arc * [points(56975)[0][0] - EAST, NORTH - points(56968)[0][1]]
CORE = P([(WEST, SOUTH), (EAST, SOUTH), *arc, *points(56979)])
RETURN = box(C7.right, points(56852)[0][1], *points(56835)[0])
# Keep the existing clipped limits of the eastern footpath. Use a
# common perimeter so there is no vertical face across its entrance.
PATH = box(EAST, 293.412, -534.228, 330.216)
SITE = CORE.union(RETURN).union(PATH)
# Include the stepped corners of the old polygonized walk.
CUT = box(C7.right, SOUTH, EAST, RETURN.bounds[3]).union(PATH).buffer(0.02)

XS = [WEST, *(points(i)[0][0] for i in (57026, 57025, 57021, 57022, 57023, 57024)), EAST]
YS = [*(points(i)[0][1] for i in range(57015, 57021)), NORTH]
BAYS = [box(x, y, u, v).intersection(CORE)
        for x, u in zip(XS[::2], XS[1::2]) for y, v in zip(YS[1::2], YS[2::2])]
WELLS = [P(points(i)) for i in range(57242, 57266)]
# Use the outer outline of each piece. The first group has a different
# drawing order. Three bays have only the paired squares.
SETTINGS = [(P(points(i)), P(points(i + 3)), P(points(i + 2 if i == 57266 else i - 1)))
            for i in range(57266, 57315, 6)]


def furniture(m, grid, outline, table):
    from grades import level

    x, y = outline.centroid.coords[0]
    a, b, c, d = outline.bounds
    w, depth = c - a, d - b
    top = FLOOR + (0.76 if table else 0.45)
    start = len(m.v)
    for sign in (-1, 1):
        u = x + sign * 0.30 * w
        m.cuboid(u, y, FLOOR, 0.19, depth * 0.74, top - FLOOR - 0.11, "a2998b")
    m.cuboid(x, y, top - 0.11, w - 0.09, depth - 0.06, 0.055, "686155")
    if table:
        inner = outline.buffer(-0.07, join_style="mitre")
        m.skin(outline.difference(inner), top, "aa876b", top - 0.055)
        m.skin(inner, top, INLAY)
    else:
        for j in range(4):
            m.cuboid(x, y + (j - 1.5) * depth / 4, top - 0.055, w, depth / 4 - 0.014, 0.055,
                     SLAT if j % 2 else "b4774d")

    # The renderer adds terrain per vertex. Keep only the bottoms of
    # the pedestals on grade and put the whole top on one datum.
    v = np.asarray(m.v[start:])
    rigid = v[:, 2] > FLOOR
    v[rigid, 2] += level(grid, np.array([[x, y]]))[0] - level(grid, v[rigid, :2])
    m.v[start:] = v.tolist()


def build(grid):
    m = Mesh(LAYER)
    pits = sh.union_all(WELLS)
    graded_surface(m, SITE.difference(CORE), FLOOR, WALK)
    graded_surface(m, CORE.difference(sh.union_all(BAYS)), FLOOR, BANDS)
    for bay in BAYS:
        inner = bay.buffer(-0.11, join_style="mitre")
        graded_surface(m, bay.difference(inner), FLOOR, TRIM)
        graded_surface(m, inner.difference(pits), FLOOR, PAVERS)

    # Leave the interface with the badminton court open.
    for (x, y), (u, v) in pairwise(sh.orient_polygons(SITE).exterior.segmentize(0.5).coords):
        if x == u == C7.right:
            continue
        m.quad((x, y, 0), (u, v, 0), (u, v, FLOOR), (x, y, FLOOR), "978f84")

    for i, well in enumerate(WELLS):
        soil = well.buffer(-0.12, join_style="mitre")
        m.skin(well.difference(soil), 0.275, "c5baa5", FLOOR, "918573")
        m.skin(soil, SOIL, "746348")
        x, y = well.centroid.coords[0]
        tree = layers3["trees/" + str((0, 1, 3)[i % 3])]
        tree.inst(x, y, SOIL, 1.85 + 0.09 * (i % 5), i * 2.4, 4.4 + 0.13 * (i % 7))
    for setting in SETTINGS:
        for j, footprint in enumerate(setting):
            furniture(m, grid, footprint, j == 0)
