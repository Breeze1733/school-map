from pathlib import Path
import sys, json

if Path("tools/deps").is_dir():
    sys.path.insert(0, "tools/deps")
import shapely as sh  # noqa: F401 - re-exported to geometry modules
from shapely.geometry import Point, Polygon as P, LineString as L, box  # noqa: F401 - re-exported to geometry modules
from shapely.affinity import rotate, translate  # noqa: F401 - re-exported to geometry modules
import numpy as np  # noqa: F401 - re-exported to geometry modules
from math import *

layers = json.loads(Path("source/lines.json").read_text(encoding="utf8"))
routes = {idx: paths for entries in layers.values() for idx, mode, paths in entries}


def points(a, b=None):
    return [v for i in range(a, (b or a) + 1) for s in routes[i] for v in s]


def shape(*ids):
    return P(points(*ids)).buffer(0).simplify(0.15)


def chains(k):
    for i, t, paths in layers[k]:
        for path in paths:
            if len(path) > 1:
                yield i, L(path)
