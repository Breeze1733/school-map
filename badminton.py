"""Shared court paint, post hardware and bound nets for outdoor badminton."""

from itertools import pairwise

import numpy as np
import shapely as sh

from terrain import rect

BLUE, RED, WHITE = "446da1", "bf776c", "f4f0e4"
POST, CORD = "266073", "7194ad"
FLOOR = 0.20
SIDES = (-1, 1)


def court(m, wire, x, y, *, north=False):
    """One doubles court with a single flush paint mask."""
    solid_start, wire_start = len(m.v), len(wire.v)
    area = rect(x, y, 13.4, 6.1)
    lines = [area.difference(area.buffer(-0.045))]
    for s in SIDES:
        lines.append(rect(x, y + s * 2.59, 13.4, 0.045))
        for dx in (1.98, 5.94):
            lines.append(rect(x + s * dx, y, 0.045, 6.1))
        lines.append(rect(x + s * 4.34, y, 4.72, 0.045))
    paint = sh.union_all(lines)
    m.skin(area.difference(paint), FLOOR, BLUE)
    m.skin(paint, FLOOR, WHITE)
    for s in SIDES:
        v = y + s * 3.1
        m.cuboid(x, v, FLOOR, 0.18, 0.15, 0.052, "546a71")
        m.beam((x, v, FLOOR), (x, v, FLOOR + 1.55), 0.042, 0.037, POST, 8)
        m.cuboid(x, v, FLOOR + 1.55, 0.08, 0.08, 0.018, WHITE)
        m.cuboid(x, v, FLOOR + 1.42, 0.09, 0.09, 0.06, "a9bbbc")

    # The white binding follows the sag of the net, including at the posts.
    def edge(t, drop=0):
        return x, y + 3.1 * t, FLOOR + 1.524 + 0.026 * t * t - drop

    for a, b in pairwise(np.linspace(-1, 1, 9)):
        wire.quad(edge(a, 0.76), edge(b, 0.76), edge(b), edge(a), CORD)
        m.beam(edge(a, 0.018), edge(b, 0.018), 0.018, 0.018, WHITE, 6)
        m.beam(edge(a, 0.755), edge(b, 0.755), 0.008, 0.008, POST, 4)
    if north:
        # Rotate the whole fitting about its centre, including the net.
        for mesh, start in ((m, solid_start), (wire, wire_start)):
            mesh.v[start:] = [(x - (v - y), y + (u - x), z) for u, v, z in mesh.v[start:]]
        return rect(x, y, 6.1, 13.4)
    return area
