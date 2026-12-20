import xml.etree.ElementTree as et
import numpy as np

root = et.parse("data/labels.osm")


def tags(o):
    return {el.get("k"): el.get("v") for el in o.findall("tag")}


def local(x, y):
    return ((float(x) - 113.4) * 102485, (float(y) - 23.049) * 110745)


nodes = {n.get("id"): (local(n.get("lon"), n.get("lat")), tags(n)) for n in root.findall("node")}
ways = [
    (
        w.get("id"),
        np.array([nodes[p.get("ref")][0] for p in w.findall("nd") if p.get("ref") in nodes]),
        tags(w),
    )
    for w in root.findall("way")
]
