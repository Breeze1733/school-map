"""Daytime lighting and flush drainage shared by the teaching district courts."""

import itertools

import numpy as np
import shapely as sh

from terrain import faces6

STEEL = "485960"
LENS = "f2efd7"
RIM, GRATE, SLOT = "637779", "869898", "42595b"
PLINTH = "b5bbb2"
FOOT = 0.38


def floodlights(m, x, y, sides, floor):
    """Daytime fittings. The fork carries two hooded heads per court-facing side."""
    pole = "899d9d"
    z = floor + 9.5
    m.cuboid(x, y, floor, FOOT, FOOT, 0.17, PLINTH)
    m.cuboid(x, y, floor + 0.17, 0.31, 0.31, 0.052, STEEL)
    m.beam((x, y, floor + 0.222), (x, y, z - 0.3), 0.117, 0.065, pole, 10)
    m.cuboid(x, y - 0.11, floor + 0.53, 0.127, 0.028, 0.32, STEEL)
    m.cuboid(x, y, z - 0.44, 0.18, 0.18, 0.17, STEEL)
    for arm in (-1, 1):
        v = y + arm * 0.55
        m.beam((x, y, z - 0.37), (x, v, z), 0.062, 0.047, pole)
        for side in sides:
            m.beam((x, v, z), (x + side * 0.35, v, z), 0.045, 0.045, STEEL)
            # Pitch the lens down towards the court. Local axes are across
            # the face, up the face and out along the optical axis.
            def frame(depth, width, bottom, top):
                return [
                    (x + side * (0.4 + 0.8 * depth + 0.6 * h), v + side * w, z + 0.8 * h - 0.6 * depth)
                    for w, h in [(-width, bottom), (width, bottom), (width, top), (-width, top)]
                ]

            rim = frame(0, 0.32, -0.23, 0.23)
            lens = frame(-0.014, 0.276, -0.188, 0.188)
            shell = frame(-0.18, 0.195, -0.13, 0.13) + rim
            m.add(shell, [faces6[0], *faces6[2:]], "33454a")
            for k in range(4):
                m.quad(rim[k - 1], rim[k], lens[k], lens[k - 1], STEEL)
            m.quad(*lens, LENS)
            m.add(frame(0, 0.32, 0.207, 0.23) + frame(0.15, 0.32, 0.207, 0.23), faces6, STEEL)


def grilles(m, runs, floor):
    """Fill adjoining axis-aligned channel runs and return their footprint."""
    for run in runs:
        a, b, c, d = run.bounds
        horizontal = c - a > d - b
        length, width = (c - a, d - b) if horizontal else (d - b, c - a)

        def strip(u, v, start, end, tone):
            xy = [(u, start), (v, start), (v, end), (u, end)]
            if horizontal:
                xy = [(y, x) for x, y in reversed(xy)]
            m.quad(*[(a + x, b + y, floor) for x, y in xy], tone)

        strip(0, 0.052, 0, length, RIM)
        strip(width - 0.052, width, 0, length, RIM)
        stations = np.linspace(0, length, round(length / 0.145) + 1)
        for start, end in itertools.pairwise(stations):
            strip(0.052, width - 0.052, start, end - 0.048, GRATE)
            strip(0.052, width - 0.052, end - 0.048, end, SLOT)
    return sh.union_all(runs)
