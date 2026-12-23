"""Teaching district tennis courts. Court outlines from the sheet, heights and lighting layout estimated."""

import itertools
from math import ceil, hypot

import numpy as np
import shapely as sh

from court_details import STEEL, floodlights, grilles
from sheet import shape
from terrain import Mesh, box, faces6, ground_keep, points, rect, tags

LAYER = "sport/网球场"
WIRE = "net/网球场"
WHITE = "ecece1"
FENCE = "2c4843"
BLUE = "4076a0"
CANOPY = "e3ebeb"
SURROUND = "609884"
WALK = "c5c3b9"
FLOOR = 0.22
SHELTERS = [(shape(i), shape(i + 1)) for i in range(46438, 46454, 4)]
# Keep the interpolation cells at all four edges inside the level pad.
PAD = box(-206, 398, -118, 476)
WEST, EAST = -205.0, -121.846
ROWS = [(points(i)[0][1], points(i)[1][1]) for i in (43410, 43383)]
CENTRES = [-189.45, -170.07, -150.69, -131.31]
DIVIDERS = [-179.76, -160.38, -141.0]
# Jambs on either side of each door swing (46391..46425).
GATES = [(points(i)[0][0], points(i - 2)[0][0]) for i in range(46393, 46406, 3)]
TERRACES = [box(-204.85, a, -199.82, b) for a, b in ROWS]
NORTH_BED = box(-202, 474.6, -123, 475.94)


def fence_lines():
    """Court-facing gates open onto the single east-west passage."""
    for i, (lo, hi) in enumerate(ROWS):
        outside, inside = (lo, hi) if i == 0 else (hi, lo)
        yield (WEST, outside), (EAST, outside)
        start = WEST
        for left, right in GATES:
            yield (start, inside), (left, inside)
            start = right
        yield (start, inside), (EAST, inside)
        for x in (EAST, DIVIDERS[1]):
            yield (x, lo), (x, hi)
        # The divider breaks at the paired shelters (46368..46390).
        for x in (DIVIDERS[0], DIVIDERS[2]):
            yield (x, lo), (x, points((46383, 46374)[i])[0][1])
            yield (x, points((46385, 46379)[i])[0][1]), (x, hi)


def enclosures(m, net):
    posts = set()
    top = FLOOR + 4.18
    for a, b in fence_lines():
        length = hypot(b[0] - a[0], b[1] - a[1])
        n = ceil(length / 3.18)
        net.quad((*a, FLOOR), (*b, FLOOR), (*b, top), (*a, top), "304844")
        for z in (FLOOR + 0.12, top):
            m.beam((*a, z), (*b, z), 0.036, 0.036, FENCE, 5)
        for x, y in np.linspace(a, b, n + 1):
            posts.add((x, y))
    for x, y in sorted(posts):
        m.cuboid(x, y, 0.19, 0.092, 0.092, top - 0.19 + 0.06, FENCE)
    for y in (ROWS[0][1], ROWS[1][0]):
        for left, right in GATES:
            x = (left + right) / 2
            m.cuboid(x, y, 2.61, right - left, 0.11, 0.094, FENCE)
            m.beam((left, y, top), (right, y, top), 0.036, 0.036, FENCE, 5)
            net.quad((left, y, 2.7), (right, y, 2.7), (right, y, top), (left, y, top), "304844")


def court(m, net, x, y):
    # One continuous marking mask avoids coincident white strips at the corners.
    area = rect(x, y, 10.97, 23.77)
    lines = [area.difference(area.buffer(-0.07)), rect(x, y, 0.065, 12.8)]
    for side in (-1, 1):
        lines.extend(
            [
                rect(x + side * 4.115, y, 0.07, 23.74),
                rect(x, y + side * 6.4, 8.23, 0.07),
                rect(x, y + side * 11.79, 0.07, 0.15),
            ]
        )
        m.cuboid(x + side * 6.385, y, FLOOR, 0.1, 0.1, 1.14, STEEL)
    paint = sh.union_all(lines)
    m.skin(area.difference(paint), FLOOR, BLUE)
    m.skin(paint, FLOOR, WHITE)

    # Split the mesh and binding at the same stations along the sagging tape.
    def edge(t):
        return x + 6.385 * t, y, FLOOR + 0.94 + 0.16 * t * t

    for k in range(-4, 4):
        a, b = edge(k / 4), edge((k + 1) / 4)
        net.quad((a[0], y, FLOOR + 0.03), (b[0], y, FLOOR + 0.03), b, a, "7194ad")
        m.beam(a, b, 0.034, 0.034, WHITE, 6)
    m.cuboid(x, y, FLOOR, 0.051, 0.042, 0.94, WHITE)
    return area


def panel(m, a, b, length, thickness, color):
    """Extrude a sloping roof strip north, with solid fascia and soffit."""
    x, y, z = a
    u, _, h = b
    upper = [a, b, (u, y + length, h), (x, y + length, z)]
    m.add([(x, y, z - thickness) for x, y, z in upper] + upper, faces6, color)


def shelter(m, seat, roof):
    """Back-to-back seats and a common shallow vault within the two drawn outlines."""
    left, lo, right, hi = roof.bounds
    x = (left + right) / 2
    radius = (right - left) / 2
    a, b, c, d = seat.bounds
    y = (b + d) / 2

    def rim(t):
        return x + radius * t, lo, FLOOR + 2.54 - 0.24 * t * t

    for i in range(-5, 5):
        panel(m, rim(i / 5), rim((i + 1) / 5), hi - lo, 0.065, CANOPY)
    for side in (-1, 1):
        m.cuboid(x + side * (radius - 0.03), (lo + hi) / 2, FLOOR + 2.175, 0.06, hi - lo, 0.075, STEEL)
        for k in range(4):
            u = x + side * ((c - a) / 2 - 0.06 - k * 0.117)
            m.cuboid(u, y, FLOOR + 0.415, 0.106, d - b, 0.05, "99b9c5")
        for k in range(3):
            m.cuboid(x + side * 0.087, y, FLOOR + 0.56 + k * 0.115, 0.045, d - b, 0.1, "83a7b6")
    for v in (b + 0.15, d - 0.15):
        m.cuboid(x, v, FLOOR, 0.23, 0.21, 0.06, STEEL)
        m.cuboid(x, v, FLOOR + 0.06, 0.134, 0.11, 2.42, WHITE)
        m.cuboid(x, v, FLOOR + 0.34, c - a, 0.085, 0.075, STEEL)
        for side in (-1, 1):
            m.beam((x, v, FLOOR + 1.83), (x + side * 0.58, v, FLOOR + 2.32), 0.036, 0.036, WHITE)
        for i in range(-5, 5):
            u, _, z = rim(i / 5)
            w, _, h = rim((i + 1) / 5)
            m.beam((u, v, z - 0.096), (w, v, h - 0.096), 0.037, 0.037, STEEL, 5)


def mast_sites():
    """Outdoor courts only. Shared poles light both sides of the intermediate fences."""
    for row, (lo, hi) in enumerate(ROWS):
        for y in ((lo + hi) / 2 - 7.6, (lo + hi) / 2 + 7.6):
            yield -198.55, y, (1,)
            yield DIVIDERS[0] + 0.38, y, (-1, 1)
            # Keep the north pair west of the vault's edge girder and east of the drain.
            yield DIVIDERS[1] - 0.34, y, (-1,) if row else (-1, 1)
            if not row:
                yield DIVIDERS[2] + 0.38, y, (-1, 1)
                yield -122.96, y, (-1,)


def drainage(m):
    """Three channels joined by the north return. Tile the surface without overlapping paint."""
    south = points(46513)[0][1]
    north = points(46517)[0][1]
    runs = [box(points(i)[0][0], south, points(i + 1)[0][0], north) for i in (46507, 46509, 46511)]
    runs.append(box(runs[0].bounds[0], north, runs[-1].bounds[2], points(46516)[0][1]))
    return grilles(m, runs, FLOOR)


def terrace(m, row):
    # Six drawn risers. Each U-shaped mark in the drawing gives the width
    # and forward extension of the intervening half step, including end aisles.
    lo, hi = ROWS[row]
    first = (46481, 46456)[row]
    rows = [np.asarray(points(first + j)) for j in range(6)]
    rear = -204.85
    for j, pts in enumerate(rows):
        x = pts[:, 0].min()
        back = rows[j + 1][:, 0].min() if j < 5 else rear
        z = FLOOR + (j + 1) * 0.34
        m.skin(box(back, lo, x, hi), z, "c5d2d5", 0.12, "99acb5")
        for aisle in range(4):
            mark = np.asarray(points(first + j + 6 * aisle))
            a, b = mark.min(axis=0), mark.max(axis=0)
            m.skin(box(*a, *b), z - 0.17, "ddd7c9", z - 0.34 if j else 0.19)

    # A low rear guard and a light canopy over the southern seats only.
    top = FLOOR + 6 * 0.34
    for y in np.linspace(lo + 0.15, hi - 0.15, 19):
        m.cuboid(rear + 0.08, y, top, 0.07, 0.07, 1, STEEL)
    for z in (top + 0.5, top + 1):
        m.cuboid(rear + 0.08, (lo + hi) / 2, z, 0.07, hi - lo, 0.052, STEEL)
    if row:
        return
    # Keep the supports between the four stair aisles.
    for y in (400.3, 407.9, 412.1, 419.3, 423.45, 430.46, 434.1):
        for x, base, z in [(-204.55, top, 5.4), (-200.42, FLOOR + 0.34, 5.74)]:
            m.cuboid(x, y, base, 0.145, 0.145, z - base, WHITE)
            m.beam((x, y, z - 0.93), (x + (1 if x < -204 else -1), y, z - 0.23), 0.054, 0.054, WHITE)
        m.beam((-205.22, y, 5.25), (-199.61, y, 5.71), 0.12, 0.12, WHITE)
    panel(m, (-205.25, lo, 5.49), (-199.6, lo, 5.95), hi - lo, 0.18, "b37954")
    for j in range(31):
        y = lo + (hi - lo) * (j + 0.5) / 31
        m.beam((-205.25, y, 5.49), (-199.6, y, 5.95), 0.036, 0.036, "cc9973", 5)


def cover(m):
    """Two adjoining north-east vaults. Frame spacing and rise are estimates."""
    lo, hi = ROWS[1]
    # Leave a wider central bay so the spine posts miss the small shelter.
    half = np.linspace(lo + 0.82, (lo + hi) / 2 - 3.4, 4)
    frames = np.r_[half, lo + hi - half[::-1]]
    axes = [DIVIDERS[1], DIVIDERS[2], EAST]
    for x in axes:
        m.cuboid(x, (lo + hi) / 2, 7.78, 0.26, hi - lo, 0.32, WHITE)
        for y in frames:
            m.cuboid(x, y, FLOOR, 0.226, 0.24, 7.8, WHITE)
            m.cuboid(x, y, FLOOR, 0.34, 0.35, 0.46, "8b9b9e")
    for left, right in itertools.pairwise(axes):

        def arch(t, y, offset=0, left=left, right=right):
            return left + (right - left) * t, y, 8.1 + 9.48 * t * (1 - t) + offset

        for i in range(16):
            a, b = i / 16, (i + 1) / 16
            panel(m, arch(a, lo), arch(b, lo), hi - lo, 0.12, "e9e9e2")
            for y in frames:
                m.beam(arch(a, y, -0.21), arch(b, y, -0.21), 0.12, 0.12, STEEL, 6)
            for y in (lo, hi):
                m.beam(arch(a, y, -0.11), arch(b, y, -0.11), 0.145, 0.145, WHITE, 6)
        for i in range(1, 8):
            m.beam(arch(i / 8, lo, -0.12), arch(i / 8, hi, -0.12), 0.065, 0.065, WHITE, 5)
        for y in frames:
            for t, u in [(0, 0.125), (1, 0.875)]:
                m.beam(arch(t, y, -1.72), arch(u, y, -0.21), 0.084, 0.084, WHITE, 6)


def edges():
    m = Mesh("site/网球场边坡")
    # Low border behind the northern backstop, clear of the bridge walk.
    m.skin(NORTH_BED, 0.26, "a2a4a1", -0.06)
    m.skin(NORTH_BED.buffer(-0.14), 1.02, "668743", 0.25, "4f6a38")


def complex_site():
    ground_keep.append(box(-216, 396, -119, 477))
    tags["网球场"] = [-160.8, 436.2, 2]
    m = Mesh(LAYER)
    net = Mesh(WIRE)
    # One continuous surface at the court datum, including paint, grilles and walks.
    site = sh.union_all([box(WEST, ROWS[0][0], EAST, ROWS[1][1]), box(EAST, ROWS[0][0], -118.86, 477.46)])
    for a, b in itertools.pairwise(site.exterior.coords):
        m.quad((*a, 0.04), (*b, 0.04), (*b, FLOOR), (*a, FLOOR), WALK)
    drains = drainage(m)
    banks = [box(-199.94, lo, EAST, hi) for lo, hi in ROWS]
    m.skin(site.difference(sh.union_all([*banks, drains])), FLOOR, WALK)
    for row, (lo, hi) in enumerate(ROWS):
        courts = [court(m, net, x, (lo + hi) / 2) for x in CENTRES]
        m.skin(banks[row].difference(sh.union_all([*courts, drains])), FLOOR, SURROUND)
        terrace(m, row)
    for seat, roof in SHELTERS:
        shelter(m, seat, roof)
    for x, y, sides in mast_sites():
        floodlights(m, x, y, sides, FLOOR)
    enclosures(m, net)
    cover(m)
    edges()
