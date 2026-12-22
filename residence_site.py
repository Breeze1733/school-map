"""Residence ground floors and the route below the middle wings of C8 and C9."""

from terrain import *

# Read the four pairs of inner paving returns separately. The structural
# span (55279/55278) is wider than the paving and slightly off its centre.
WEST, EAST = points(55279)[0][0], points(55278)[0][0]
HALF = (EAST - WEST) / 2
RETURNS = {
    8: [(points(57084)[0], points(57089)[0]), (points(57334)[1], points(57332)[1])],
    9: [(points(57355)[1], points(57354)[1]), (points(57113)[0], points(57109)[0])],
}
CENTRES = {n: (south[0][0] + south[1][0]) / 2 for n, (south, north) in RETURNS.items()}
CENTRE = sum(CENTRES.values()) / 2
# Only use the transverse lines as limits of the modelled approaches.
# Interpolate the unseen edges between the two entrances across the courts.
SOUTH, NORTH = points(57070)[0][1], points(57234)[0][1]
EDGES = []
for side in (0, 1):
    shore = [pair[side] for n in (8, 9) for pair in RETURNS[n]]
    EDGES.append(L([(shore[0][0], SOUTH), *shore, (shore[-1][0], NORTH)]))
ROUTE = P([*EDGES[0].coords, *reversed(EDGES[1].coords)])
CLEAR = ROUTE.buffer(0.85, join_style=2)
PAVING = 0.04
# Keep the existing return stair on its own landing to the west.
DOOR = CENTRES[8] - 9
STAIR_BASE = box(DOOR - 11, 372.52, DOOR + 5, 377.07)
PORTAL_Y = {8: 368.52, 9: 435.49}


def open_bay(draw, offset, ceiling):
    """Split solids, slabs, columns and facade trim at the opening, keeping the floors above."""
    left, right = offset - HALF, offset + HALF

    def place(u, v, z, w, d, h, color, twist=0):
        a, b = u - w / 2, u + w / 2
        if z >= ceiling or b <= left or a >= right:
            draw(u, v, z, w, d, h, color, twist)
            return
        assert not twist
        if z + h > ceiling:
            draw(u, v, ceiling, w, d, z + h - ceiling, color)
        for lo, hi in ((a, left), (right, b)):
            if hi - lo > 0.001:
                draw((lo + hi) / 2, v, z, hi - lo, d, min(h, ceiling - z), color)

    return place


def portal(m, number, y, d, ceiling):
    x = CENTRES[number]
    # Exposed slab soffit and wall returns. The traffic surface below
    # belongs to the ground grid, independently of this horizontal slab.
    m.cuboid(x, y, ceiling - 0.08, 2 * HALF + 0.14, d, 0.10, "d6d4c8")
    for side in (-1, 1):
        u = x + side * (HALF + 0.13)
        m.cuboid(u, y, -0.35, 0.27, d, ceiling + 0.35, "d7d3c5")
        m.cuboid(u, y, -0.35, 0.33, d, 0.79, "92877a")
        for end in (-1, 1):
            v = y + end * (d / 2 - 0.21)
            m.cuboid(u, v, -0.35, 0.66, 0.82, ceiling + 0.35, "b66847")
            m.cuboid(u, v, -0.35, 0.71, 0.88, 0.78, "9e8b7e")
        m.cuboid(x, y + side * (d / 2 - 0.12), ceiling - 0.26, 2 * HALF + 0.96, 0.52, 0.51, "e8e6db")


def graded_surface(m, area, z, color):
    """Sample both sides of a seam on the same half-metre grid.

    Perimeter vertices alone let a long triangle bridge the curved kerb
    return. Clip on terrain grid subdivisions before evaluating the level.
    """
    for part in parts(area):
        a, b, c, d = part.bounds
        x, y = np.mgrid[floor(a * 2) : ceil(c * 2), floor(b * 2) : ceil(d * 2)] * 0.5
        cells = sh.box(x, y, x + 0.5, y + 0.5)
        # Keep even tiny corner triangles, which the usual footprint
        # area filter would discard. Only the outside edges need skirts.
        clipped = sh.intersection(part, cells)
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(clipped.ravel())):
            top = [(x, y, z(x, y) if callable(z) else z) for x, y in orient(tri).exterior.coords[:3]]
            m.add(top, [(0, 1, 2)], color)
        if callable(z):
            for ring in [part.exterior, *part.interiors]:
                points_xy = ring.segmentize(0.3).coords
                for (x, y), (u, v) in zip(points_xy, points_xy[1:]):
                    m.quad((x, y, -0.08), (u, v, -0.08), (u, v, z(u, v)), (x, y, z(x, y)), "978f84")


def passage():
    ground_keep.append(CLEAR)
    m = Mesh("paths/C8-C9")
    # The terrain carries the longitudinal slope. Ease the surface into
    # the asphalt without introducing four artificial kerb-height drops.
    lanes = drive.intersection(CLEAR.buffer(6))
    apron = lanes.buffer(3.8, quad_segs=8)
    core = box(CLEAR.bounds[0], SOUTH + 3.8, CLEAR.bounds[2], NORTH - 3.8)
    middle = ROUTE.intersection(core).difference(apron)
    m.skin(middle.segmentize(0.65), PAVING, "c7c2b7", -0.08, "978f84")

    def taper(x, y):
        road = lanes.distance(Point(x, y))
        end = min(y - SOUTH, NORTH - y)
        base = -0.012 if road < end else -0.058
        t = min(1, min(road, end) / 3.8)
        return base + (PAVING - base) * t * t * (3 - 2 * t)

    ramps = ROUTE.difference(lanes).difference(middle)
    graded_surface(m, ramps, taper, "c7c2b7")
    for edge in EDGES:
        m.skin(edge.buffer(0.21).intersection(middle).segmentize(0.65), PAVING + 0.009, "948578")
    for y in np.arange(ceil(SOUTH), NORTH, 1.5):
        m.skin(rect(CENTRE, y, 7, 0.025).intersection(middle), PAVING + 0.008, "ada395")
    for n, y in PORTAL_Y.items():
        for s in (-1, 1):
            m.cuboid(CENTRES[n], y + s * 5.24, PAVING + 0.005, 4.24, 0.135, 0.015, "505452")
