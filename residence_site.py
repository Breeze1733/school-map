"""Residence ground floors and the route below the middle wings of C8 and C9."""

from terrain import *

# Clear bay between the parallel sheet lines 55279/55278. Use the midpoint
# of the paired returns on C8 (57084/57089) to align its corresponding bay.
WEST, EAST = points(55279)[0][0], points(55278)[0][0]
CENTRES = {8: (points(57084)[0][0] + points(57089)[0][0]) / 2, 9: (WEST + EAST) / 2}
CENTRE = sum(CENTRES.values()) / 2
HALF = (EAST - WEST) / 2
# Leave room on each side for the masonry and drainage strips.
ROUTE = box(points(57084)[0][0], points(57070)[0][1], points(57109)[0][0], points(57234)[0][1])
CLEAR = ROUTE.buffer(0.85, join_style=2)
PAVING = 0.17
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


def passage():
    ground_keep.append(CLEAR)
    m = Mesh("paths/C8-C9")
    # Match the curved edges of the two existing lanes instead of running a
    # flat ribbon over them. The four approaches taper to asphalt level.
    lanes = drive.intersection(CLEAR.buffer(6))
    apron = lanes.buffer(1.65, quad_segs=8)
    middle = ROUTE.difference(apron)
    m.skin(middle.segmentize(1), PAVING, "c7c2b7", -0.08, "978f84")

    def taper(x, y):
        return -0.01 + (PAVING + 0.01) * min(1, lanes.distance(Point(x, y)) / 1.65)

    m.skin(ROUTE.intersection(apron).difference(lanes).segmentize(0.3), taper, "c7c2b7", -0.08)
    for u in (ROUTE.bounds[0] + 0.11, ROUTE.bounds[2] - 0.11):
        m.skin(rect(u, 405, 0.21, 114).intersection(middle).segmentize(1), PAVING + 0.009, "948578")
    for y in np.arange(357, 460, 1.5):
        m.skin(rect(CENTRE, y, 4.46, 0.025).intersection(middle), PAVING + 0.008, "ada395")
    for n, y in PORTAL_Y.items():
        for s in (-1, 1):
            m.cuboid(CENTRES[n], y + s * 5.24, PAVING + 0.005, 4.24, 0.135, 0.015, "505452")
