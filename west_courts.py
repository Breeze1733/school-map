"""West Gate 3 recreation terraces. Dimensions are model estimates.

The newer aerial shows transverse blue courts rather than the three
basketball outlines in the original plan. See study/references.md.
"""

from itertools import pairwise

import numpy as np
import shapely as sh

from badminton import BLUE, RED, WHITE, FLOOR, court
from court_details import grilles
from residence_site import graded_surface
from terrain import Mesh, border, box, ground_keep, rect, tags

LAYER, WIRE = "sport/西三门羽毛球场", "net/西三门羽毛球场"
PATH, LINK = "c7bda7", "b4ac9a"
MID = -556
COLUMNS, ROWS = (-566, -546), (394, 402, 410)
AISLES = (398, 406)
PADS = [box(x - 8, 390, x + 8, 414) for x in COLUMNS]
SIDES = (-1, 1)
# The north and south landings widen to reach the gaps between tree pits.
WALKS = [
    sh.union_all([
        rect(MID + s * 23, 402, 2, 24),
        rect(MID + s * 22, 388, 4, 4),
        rect(MID + s * 22, 416, 4, 4),
    ]).difference(border)
    for s in SIDES
]
MOUTHS = [rect(x, y, 1, 3) for x in (-576.5, -535) for y in (386.5, 417.5)]
RAMPS = [rect(MID + s * 20, y, 4, 2.4) for s in SIDES for y in AISLES]
CROSSINGS = [rect(MID, y, 4, 2.4) for y in AISLES]
# The breaks sit between the three playing areas, clear of net posts.
BEDS = [
    box(x - 2, a, x + 2, b)
    for x in (MID - 20, MID, MID + 20)
    for a, b in ((390, 396.8), (399.2, 404.8), (407.2, 414))
]
BANKS = [box(-576, 387.48, -536, 390), box(-576, 414, -536, 416.42)]


def obstacles():
    yield from BEDS
    yield from BANKS
    for x in COLUMNS:
        for y in ROWS:
            yield rect(x, y, 0.22, 6.38)


def link_z(x, y):
    return FLOOR - 0.07 * (abs(x - MID) - 18) / 4


def planting(shrub):
    for bed in BEDS:
        x = bed.centroid.x
        for i, v in enumerate(np.arange(bed.bounds[1] + 0.61, bed.bounds[3] - 0.44, 0.66)):
            for s in SIDES:
                shrub.inst(x + 1.35 * s, v, 0.36, 0.63, i * 2.39, 0.57 + 0.1 * np.sin(i))
    for bank in BANKS:
        y = bank.centroid.y
        for i, x in enumerate(np.arange(bank.bounds[0] + 0.7, bank.bounds[2] - 0.5, 0.75)):
            shrub.inst(x, y, 0.34, 0.84, i * 2.39, 0.74 + 0.14 * np.sin(i))


def planter(m, bed, base, height, top, side):
    # Split the rectangular tops on a metre grid instead of spanning
    # the banks with long skinny triangles. Only the perimeter needs walls.
    a, b, c, d = bed.bounds
    xs = [a, *range(int(np.floor(a)) + 1, int(np.ceil(c))), c]
    ys = [b, *range(int(np.floor(b)) + 1, int(np.ceil(d))), d]
    for x, u in pairwise(xs):
        for y, v in pairwise(ys):
            m.quad((x, y, height), (u, y, height), (u, v, height), (x, v, height), top)
    for p, q in pairwise(bed.exterior.segmentize(0.5).coords):
        m.quad((*p, base), (*q, base), (*q, height), (*p, height), side)


def build():
    tags["西三门羽毛球场"] = [MID, 402, 1.7]
    ground_keep.append(box(-580, 387.38, -532, 416.52))
    m, wire = Mesh(LAYER), Mesh(WIRE)
    for pad, x in zip(PADS, COLUMNS):
        courts = [court(m, wire, x, y) for y in ROWS]
        drains = [rect(x, y, 16, 0.22) for y in (390.11, 413.89)]
        channels = grilles(m, drains, FLOOR)
        m.skin(pad.difference(sh.union_all([channels, *courts])), FLOOR, RED)

    for walk in WALKS:
        graded_surface(m, walk, lambda x, y: 0.13, PATH)
    for ramp in RAMPS:
        graded_surface(m, ramp, link_z, LINK)
    for crossing in CROSSINGS:
        m.skin(crossing, FLOOR, LINK)

    # Plant the steep returns between the level fields and the roads.
    # Sample the terrain breaks under the coping and the planted cores.
    for bed in BEDS + BANKS:
        planter(m, bed, 0.01, 0.34, "ac9e86", "ac9e86")
        planter(m, bed.buffer(-0.15), 0.31, 0.39, "719352", "496535")
        if bed in BEDS:
            for s in SIDES:
                x = bed.centroid.x + 1.35 * s
                core = box(x - 0.4, bed.bounds[1] + 0.29, x + 0.4, bed.bounds[3] - 0.29)
                planter(m, core, 0.36, 0.59, "64803f", "496535")
