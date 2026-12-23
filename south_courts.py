"""Southern basketball courts, drawn in the adjoining track's local axes.

The sheet gives the centre lines, stepped boundary and drains. The two pairs
of short lines on the east are interpreted as entrances. See study/references.md.
"""

from itertools import pairwise
from math import ceil, cos, pi, sin

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform, translate

import basketball
import court_details as fittings
from sheet import points
from stadium import ANGLE, X, Y
from terrain import L, Mesh, P, box, ground_keep, instances, layers3, rect, tags

LAYER = "sport/篮球场"
GLASS = "glazing/南区篮板"
WIRE = "net/南区篮球场"
NETS = "fine/南区篮网"
FLOOR = basketball.FLOOR
GREEN, RED, APRON = "489a8c", "bd6556", "548e7e"
FENCE, CURB = "294e44", "a59f91"
POST = 14.64
ROWS = ((45362, 45278, 45026, 45110, 45194), (44173, 43669, 43753, 43837), (44089, 44005, 43921))
C, S = cos(ANGLE), sin(ANGLE)
ROTATION = np.array([[C, -S], [S, C]])


def local(index):
    return (np.array(points(index)) - [X, Y]) @ ROTATION


def world(g):
    return affine_transform(g, [C, -S, S, C, X, Y])


def point(u, v):
    return X + C * u - S * v, Y + S * u + C * v


CENTRES = [local(i).mean(axis=0) for row in ROWS for i in row]
INNER, OUTER = P(local(46307)), P(local(46308))
SITE = world(OUTER)
GATES = [(local(i)[0, 1], local(i - 1)[0, 1]) for i in (46312, 46310)]
THROATS = sh.union_all([box(39, a, 45.15, b) for a, b in GATES])
PAVING = "d3c5ad"
LANDING, EDGE, BASE = 40.5, 45.15, -0.058
WALK = box(40, 94.35, EDGE, GATES[-1][1]).difference(OUTER)
COMPOUND = OUTER.union(box(40, 94.35, EDGE, GATES[-1][1]))
PAD = world(COMPOUND)
SILL = OUTER.difference(INNER).difference(THROATS)

# The shared baselines leave only about two metres for two posts. Keep
# the floodlight plinths instead in the aisles and clear of drain covers.
MASTS = []
for row in ROWS:
    centres = [local(i).mean(axis=0) for i in row]
    for j in range(len(row) + 1):
        if j == 0:
            x = centres[0][0] - 8.06
        elif j == len(row):
            x = centres[-1][0] + 8.06
        else:
            x = (centres[j - 1][0] + centres[j][0]) / 2
            if abs(x - 4.3) < 0.3 or abs(x + 30) < 0.3:
                x += 0.59
        sides = (1,) if j == 0 else (-1,) if j == len(row) else (-1, 1)
        for dy in (-7.4, 7.4):
            MASTS.append((x, centres[0][1] + dy, sides))


def obstacles():
    yield world(SILL)
    for x, y in CENTRES:
        for sign in (-1, 1):
            yield world(rect(x, y + sign * POST, 0.38, 0.38))
    for x, y, _ in MASTS:
        yield world(rect(x, y, fittings.FOOT, fittings.FOOT))


def drainage(m):
    # Straighten small drafting offsets at the T-junctions. The western
    # arm stops at the second step, while the other two reach the north.
    west, middle, east = [
        sorted(local(i)[:, 0].mean() for i in pair) for pair in ((46519, 46520), (46521, 46522), (46523, 46524))
    ]
    south = local(46525)[:, 1].mean()
    bottom = np.mean([local(i)[:, 1].mean() for i in (46526, 46527)])
    top = local(46530)[:, 1].mean()
    north = local(46529)[:, 1].mean()
    runs = [
        box(west[0], south, east[1], bottom),
        box(west[0], bottom, west[1], local(46528)[:, 1].mean()),
        box(middle[0], bottom, middle[1], top),
        box(east[0], bottom, east[1], top),
        box(middle[0], top, east[1], north),
    ]
    return fittings.grilles(m, runs, FLOOR)


def goal(m, glass, nets, x, y, sign):
    B = m.frame(x, y, 0 if sign == 1 else pi)

    def at(u, v, h):
        return x + sign * u, y + sign * v, FLOOR + h

    steel = basketball.FRAME
    B(0, POST, FLOOR, 0.38, 0.38, 0.065, steel)
    m.beam(at(0, POST, 0.065), at(0, POST, 3.88), 0.112, 0.091, steel)
    B(0, POST, FLOOR + 3.88, 0.23, 0.23, 0.045, steel)
    B(0, (POST + 12.85) / 2, FLOOR + 2.96, 0.14, POST - 12.85, 0.15, steel)
    m.beam(at(0, POST, 3.84), at(0, 13.72, 3.08), 0.036, 0.036, steel)
    for side in (-1, 1):
        corner = at(side * 0.67, 13.02, 3.92)
        m.beam(at(0, 13.72, 3.08), corner, 0.028, 0.028, steel)
        m.beam(corner, at(side * 0.67, 12.85, 3.92), 0.028, 0.028, steel)
    basketball.backboard(m, glass, nets, B, at)


def enclosure(m, wire):
    m.skin(SILL, FLOOR + 0.14, CURB, FLOOR - 0.04)
    # Use the midline of the two outlines. Stop the high net and its
    # lower rail at both gate jambs, including the north-east corner.
    corners = (local(46307) + local(46308)) / 2
    corners[7, 1] = min(corners[7, 1], GATES[-1][1])
    east = L([corners[0], corners[7]]).difference(THROATS)
    posts = set()
    for a, b in [*pairwise(corners[:8]), *(g.coords for g in sh.get_parts(east))]:
        n = ceil(L([a, b]).length / 3.15)
        pts = np.linspace(a, b, n + 1)
        posts.update(map(tuple, pts))
        for p, q in pairwise(pts):
            for z in (0.41, 3.98):
                m.beam((*p, z), (*q, z), 0.041, 0.041, FENCE, 6)
            wire.quad((*p, 0.41), (*q, 0.41), (*q, 3.98), (*p, 3.98), "304844")
    for x, y in sorted(posts):
        m.cuboid(x, y, FLOOR, 0.104, 0.104, 3.86, FENCE)


def walk_height(u, v):
    return FLOOR + (BASE - FLOOR) * np.maximum(0, u - LANDING) / (EDGE - LANDING)


def clear_crowns():
    """Limit only crowns reaching the fence, without reseeding the forest."""
    x0, y0, x1, y1 = SITE.bounds
    for name, rows in instances.items():
        if not name.startswith("trees/") or name == "trees/shrub":
            continue
        detail = name.replace("trees/", "detail/")
        radius = max(np.linalg.norm(np.asarray(layers3[key].v)[:, :2], axis=1).max() for key in (name, detail))
        for i, (x, y, z, angle, size, height) in enumerate(rows):
            reach = size * radius + 0.2
            if x0 - reach < x < x1 + reach and y0 - reach < y < y1 + reach:
                clearance = SITE.distance(sh.Point(x, y))
                if clearance < reach:
                    rows[i] = x, y, z, angle, max(0.1, (clearance - 0.2) / radius), height


def build():
    ground_keep.append(PAD.buffer(1.5))
    tags["南区篮球场"] = [*point(-4.28, 139.49), 2]
    m, glass, nets, wire = Mesh(LAYER), Mesh(GLASS), Mesh(NETS), Mesh(WIRE)
    area, paint = basketball.markings()
    keys = sh.union_all([rect(0, sign * 11.1, 4.9, 5.8) for sign in (-1, 1)])
    color = area.difference(paint)
    parts = [(color.difference(keys), GREEN), (color.intersection(keys), RED), (paint, basketball.WHITE)]
    outlines = []
    for x, y in CENTRES:
        outlines.append(translate(area, x, y))
        for surface, tone in parts:
            m.skin(translate(surface, x, y), FLOOR, tone)
        for sign in (-1, 1):
            goal(m, glass, nets, x, y, sign)

    drains = drainage(m)
    m.skin(OUTER.difference(sh.union_all([*outlines, drains])), FLOOR, APRON)
    # Keep the gate thresholds level. Use the remaining sidewalk width to
    # meet the surrounding plaza without the former 26 cm vertical edge.
    m.skin(WALK.intersection(box(39, 90, LANDING, 190)), FLOOR, PAVING)
    m.skin(box(LANDING, 94.35, EDGE, GATES[-1][1]), walk_height, PAVING)
    # Skirt only around the exposed edges. Paint and drains meet edge to edge.
    boundary = sh.orient_polygons(COMPOUND).exterior
    for a, b in pairwise(boundary.coords):
        if a[0] == b[0] == EDGE:
            continue
        # Split the two short side returns at the same crease as the paving.
        edge = [a, b]
        if min(a[0], b[0]) < LANDING < max(a[0], b[0]):
            edge.insert(1, (LANDING, a[1]))
        for p, q in pairwise(edge):
            m.quad((*p, BASE - 0.02), (*q, BASE - 0.02), (*q, walk_height(*q)), (*p, walk_height(*p)), CURB)
    for x, y, sides in MASTS:
        fittings.floodlights(m, x, y, sides, FLOOR)
    enclosure(m, wire)
    for mesh in (m, glass, nets, wire):
        vertices = np.asarray(mesh.v)
        vertices[:, :2] = vertices[:, :2] @ ROTATION.T + [X, Y]
        mesh.v = vertices.tolist()
