"""C10 south table-tennis court. Plan axes and estimated fittings, see study/references.md."""

from itertools import pairwise

import numpy as np
import shapely as sh

from court_details import grilles
from dorm_courts import C9
from terrain import Mesh, P, border, box, ground_keep, points, rect, tags

LAYER = "sport/C10 南乒乓球区"
NET = "net/C10 南乒乓球区"
AXES = range(57360, 57396, 6)
XS = sorted(points(i)[0][0] for i in AXES)
Y = points(57364)[0][1]
GRADE = 0.02
FLOOR = 0.155
TOP = FLOOR + 0.76
WIDTH, LENGTH = 1.525, 2.74
BLUE, WHITE = "315f91", "f3f3e9"
FRAME, STEEL = "235761", "879aa0"
RUBBER, AISLE, WALK = "bd7e67", "ab6957", "c7bda7"

# Flat under the players and the trestles. Pick up the site slope in
# the aisles between them, with a continuous flush drain on the low side.
HALF = 1.35
LEFT, RIGHT = XS[0] - 2, XS[-1] + 2
LOW, HIGH = Y - 3.55, Y + 3.55
PAD = box(LEFT, LOW, RIGHT, HIGH)
STATIONS = [LEFT, *(x + s * HALF for x in XS for s in (-1, 1)), RIGHT]
OFFSETS = [0, *([GRADE * HALF, -GRADE * HALF] * len(XS)), 0]
DRAIN = box(LEFT, HIGH - 0.22, RIGHT, HIGH)

# Meet the existing south footpath at its exported edge (12 mm union
# grid). Snap the two curved returns to the straight east boundary.
SOUTH = round(points(64010)[0][1] / 0.012) * 0.012
NORTH = points(57183)[0][1]
END = points(57192)[0][0]
WEST = box(C9.right, SOUTH, LEFT, NORTH)
EAST = P([(RIGHT, SOUTH), (points(57185)[0][0], SOUTH), *points(57185)[1:-1],
          *points(57192), *points(57193)[1:], (RIGHT, NORTH)])
LINK = box(END, 464.1, -410, 466.6).difference(border)
SITE = sh.union_all([WEST, box(LEFT, SOUTH, RIGHT, NORTH), EAST, LINK])


def offset(x):
    return np.interp(x, STATIONS, OFFSETS)


def table(m, net, x):
    """One rigid table with a single paint mask and a separate translucent net."""
    B = m.frame(x, Y, 0)
    face = rect(x, Y, WIDTH, LENGTH)
    inner = face.buffer(-0.02)
    playing = inner.difference(rect(x, Y, 0.006, LENGTH))
    m.skin(playing, TOP, BLUE)
    m.skin(face.difference(playing), TOP, WHITE)

    # Exposed edge band and underside only. A second top underneath the
    # paint would shimmer once the depth buffer loses precision.
    for p, q in pairwise(face.exterior.coords):
        m.quad((*p, TOP - 0.052), (*q, TOP - 0.052), (*q, TOP), (*p, TOP), "203f5a")
    m.quad(*[(*p, TOP - 0.052) for p in reversed(face.exterior.coords[:4])], "394d57")

    for s in (-1, 1):
        B(0.635 * s, 0, TOP - 0.109, 0.046, 2.52, 0.057, FRAME)
        B(0, s * 0.86, TOP - 0.109, 1.224, 0.068, 0.057, FRAME)
        B(0, s * 0.86, FLOOR + 0.14, 0.94, 0.048, 0.04, FRAME)
        for t in (-1, 1):
            u, v = t * 0.50, s * 0.86
            B(u, v, FLOOR, 0.17, 0.21, 0.024, STEEL)
            B(u, v, FLOOR + 0.024, 0.072, 0.076, 0.627, FRAME)
            B(u, v, FLOOR + 0.024, 0.094, 0.094, 0.065, "2a4248")
            m.beam((x + u, Y + v, FLOOR + 0.24),
                   (x + u, Y + s * 0.39, TOP - 0.08), 0.024, 0.024, FRAME, 6)
            B(u, s * 0.395, TOP - 0.109, 0.24, 0.055, 0.057, FRAME)
            for end in (-1, 1):
                B(u, v + end * 0.077, FLOOR + 0.024, 0.025, 0.025, 0.012, "4c555a")

        # Clamp the net to the rail below the rim. Leave both halves
        # clear of the posts and wrap the binding around the mesh.
        B(0.79 * s, 0, TOP - 0.10, 0.27, 0.069, 0.037, STEEL)
        B(0.912 * s, 0, TOP - 0.063, 0.028, 0.031, 0.224, FRAME)
        B(0.912 * s, 0, TOP + 0.161, 0.032, 0.036, 0.009, STEEL)
        B(0.892 * s, 0, TOP + 0.004, 0.012, 0.01, 0.1355, WHITE)
    B(0, 0, TOP + 0.1395, 1.796, 0.014, 0.013, WHITE)
    B(0, 0, TOP + 0.002, 1.772, 0.009, 0.006, FRAME)
    net.quad((x - 0.886, Y, TOP + 0.008), (x + 0.886, Y, TOP + 0.008),
             (x + 0.886, Y, TOP + 0.1395), (x - 0.886, Y, TOP + 0.1395), "7194ad")


def apron(m, area, height):
    # Split on the terrain nodes, including the curved returns and
    # the oblique edge against the sidewalk.
    a, b, c, d = area.bounds
    u, v = np.mgrid[np.floor(a):np.ceil(c), np.floor(b):np.ceil(d)]
    clipped = sh.intersection(area, sh.box(u, v, u + 1, v + 1))
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(clipped.ravel())):
        xyz = [(x, y, height(x, y)) for x, y in sh.orient_polygons(tri).exterior.coords[:3]]
        m.add(xyz, [(0, 1, 2)], WALK)


def paving_height(x, y):
    if x < LEFT:
        # Taper to the east edge of the adjacent badminton apron.
        edge = np.interp(y, [C9.end, C9.north], [0.20, FLOOR])
        return np.interp(x, [C9.right, LEFT], [edge, FLOOR])
    if x > END:
        return 0.13 + 0.025 * border.distance(sh.Point(x, y)) / border.distance(sh.Point(END, y))
    return FLOOR


def build():
    m, net = Mesh(LAYER), Mesh(NET)
    tags["C10 南乒乓球区"] = [float(np.mean(XS)), Y, 1.1]
    for x in XS:
        ground_keep.append(rect(x, Y, 3.98, 7.1).buffer(0.3))
        table(m, net, x)
    for j, (a, b) in enumerate(pairwise(STATIONS)):
        run = box(a, LOW, b, HIGH)
        drain = grilles(m, [run.intersection(DRAIN)], FLOOR)
        m.skin(run.difference(drain), FLOOR, RUBBER if j % 2 else AISLE)
    # Compensate the same grade for every fitting, including the cloth.
    for mesh in (m, net):
        verts = np.asarray(mesh.v)
        verts[:, 2] += offset(verts[:, 0])
        mesh.v[:] = verts.tolist()

    # Finish the crossfall transition before the grade grid starts to
    # drop. A single diagonal spanning both slopes creates a steep kink.
    apron_start = len(m.f)
    for a, b in pairwise(STATIONS):
        for y, seam, edge in [(LOW, 462, SOUTH), (HIGH, 472, NORTH)]:
            m.skin(box(a, min(y, seam), b, max(y, seam)),
                   lambda x, v: FLOOR + (offset(x) if v == y else 0), WALK)
            m.skin(box(a, min(seam, edge), b, max(seam, edge)), FLOOR, WALK)
    west_halves = [box(C9.right, a, LEFT, b) for a, b in pairwise((SOUTH, C9.end, NORTH))]
    for shape in (*west_halves, EAST, LINK):
        apron(m, shape, paving_height)
    # Follow the actual apron vertices along the rim, so skirts and
    # paving bend at the same grid crossings.
    vertices = np.asarray(m.v)
    faces = np.asarray(m.f[apron_start:])[:, :3]
    rim = sh.union_all(sh.polygons(vertices[faces, :2])).exterior
    for p, q in pairwise(sh.orient_polygons(P(rim)).exterior.coords):
        if p[0] == q[0] == C9.right or all(border.distance(sh.Point(a)) < 0.001 for a in (p, q)):
            continue
        m.quad((*p, -0.09), (*q, -0.09), (*q, paving_height(*q)), (*p, paving_height(*p)), "a38e77")
