"""Render regional GIS land cover and generate buildings in the same ENU system as the campus."""

from terrain import *
from yunlake import deck as yun_bridge
from bridges import bridge_axes
from bridgeheads import paving as bridge_aprons
from collections import Counter
import cv2
from shapely.geometry import shape as decode
from osm import ways, nodes

if Path("tools/mvt").is_dir():
    sys.path.append("tools/mvt")
import mapbox_vector_tile as mvt

offset = [68.6, -28.2]
lon = 113.4 + offset[0] / 102485
lat = 23.049 + offset[1] / 110745
tx = (lon + 180) * 16384 / 360
ty = (1 - asinh(tan(radians(lat))) / pi) * 8192
dx = 360 * 102485 / 16384
dy = 360 * cos(radians(lat)) * 110745 / 16384


def multi(g):
    if g.is_empty:
        return
    if hasattr(g, "geoms"):
        for v in g.geoms:
            yield from multi(v)
    else:
        yield g


span = 13200
N = 8192
im = np.empty((N, N, 3), np.uint8)
im[:] = [186, 201, 204]


def color(s):
    return tuple(bytes.fromhex(s)[::-1])


def px(p):
    return np.rint(np.asarray(p) * [N / span, -N / span] + N * 0.5).astype(np.int32)


def paintland(g, c):
    for p in parts(g):
        cv2.fillPoly(im, [px(r.coords) for r in [p.exterior, *p.interiors]], color(c), lineType=cv2.LINE_AA)


def stroke(g, c, w):
    for l in multi(g):
        if l.geom_type == "LineString":
            cv2.polylines(im, [px(l.coords)], False, color(c), max(1, round(w * N / span)), cv2.LINE_AA)


ground = defaultdict(list)
roaddata = []
towns = {}
labels = []
lots = []
waters = []
widths = {
    "motorway": 13,
    "primary": 10,
    "trunk": 12,
    "secondary": 8.5,
    "tertiary": 7.7,
    "minor": 6.5,
    "service": 4.3,
    "path": 2.1,
    "footway": 2.1,
    "track": 3.5,
    "residential": 6.5,
    "bridge": 6,
    "pier": 4,
}
for path in sorted(Path("data").glob("*.pbf")):
    i, j = map(int, path.stem.split("-"))
    d = mvt.decode(path.read_bytes())
    tile = box((i - tx) * dx, (ty - j - 1) * dy, (i - tx + 1) * dx, (ty - j) * dy)
    for layer in (
        "landcover",
        "landuse",
        "building",
        "water",
        "waterway",
        "transportation",
        "transportation_name",
        "poi",
        "place",
    ):
        if layer not in d:
            continue
        s = d[layer]["extent"]

        def tolocal(xy):
            XY = np.asarray(xy)
            return (XY / s + [i - tx, ty - j - 1]) * [dx, dy]

        for f in d[layer]["features"]:
            t = f["properties"]
            c = t.get("class", "")
            name = t.get("name:zh-Hans", t.get("name:zh", t.get("name", "")))
            if layer == "poi" and c not in (
                "railway",
                "bus",
                "hospital",
                "college",
                "university",
                "school",
                "subway",
                "ferry_terminal",
                "station",
                "stadium",
            ):
                continue
            if layer == "transportation_name" and c not in (
                "motorway",
                "primary",
                "secondary",
                "trunk",
                "tertiary",
            ):
                continue
            if layer in ("poi", "place", "transportation_name") and not name:
                continue
            geo = f["geometry"]
            if not geo["coordinates"]:
                continue
            if layer in ("poi", "place"):
                if geo["type"] != "Point":
                    continue
                x, y = tolocal(geo["coordinates"])
                if max(abs(x), abs(y)) < 6200 and tile.contains(Point(x, y)):
                    labels.append([name, round(x, 1), round(y, 1), c, layer])
                continue
            if layer == "transportation" and (c not in widths or t.get("brunnel") == "tunnel"):
                continue
            geom = decode(geo)
            if geom.is_empty:
                continue
            geom = sh.transform(geom, tolocal)
            if layer == "transportation_name":
                for line0 in multi(geom):
                    if line0.length < 95 or line0.geom_type != "LineString":
                        continue
                    if name not in towns or towns[name].length < line0.length:
                        towns[name] = line0
                continue
            if layer == "transportation":
                roaddata.append((geom, c, t.get("brunnel") == "bridge"))
                continue
            if layer == "waterway":
                if c in ("river", "stream", "canal"):
                    ground["stream"].append(geom)
                continue
            if layer == "building":
                h = t.get("render_height", 6)
                if t.get("hide_3d"):
                    continue
                for p in multi(geom):
                    if p.geom_type != "Polygon" or p.area < 22 or not tile.covers(p.centroid):
                        continue
                    if not p.is_valid:
                        p = p.buffer(0)
                    lots.append((p, h))
            elif layer == "water":
                waters.append(geom)
            else:
                ground[c].append(geom)
print("regional", len(lots), len(roaddata), len(labels), flush=True)
for k, c in [
    ("residential", "d6cfc1"),
    ("school", "dad2c3"),
    ("college", "d9d4c7"),
    ("university", "d4d1c1"),
    ("commercial", "d4c9b7"),
    ("farmland", "a4be85"),
    ("stadium", "bcc1a2"),
    ("industrial", "cbc6bd"),
    ("hospital", "ecd7c8"),
    ("park", "87b584"),
    ("wood", "619368"),
    ("grass", "96b77e"),
    ("track", "be8871"),
    ("pitch", "72a980"),
]:
    for g in ground[k]:
        paintland(g, c)
for p in ground["stream"]:
    stroke(p, "6bafb6", 7)
for p in waters:
    paintland(p, "519fae")
for w in [3.1, 0]:
    for g, c, bridge in roaddata:
        stroke(
            g,
            ("aeaba1" if w else "f3eee1" if widths[c] < 7 else "f5f2ea" if widths[c] < 10 else "fad58e"),
            widths[c] + w,
        )
for g, c, b in roaddata:
    if b:
        stroke(g, "e3dfcd", widths[c])
# Keep mainland and city geometry separate from the campus boundary.
inside = rim.buffer(4)
sh.prepare(inside)
city = defaultdict(list)
for p, h in lots:
    if inside.intersects(p):
        continue
    x, y = p.centroid.coords[0]
    r = hypot(x, y)
    if r > 6900:
        continue
    paintland(p, "b6afa1")
    if r > 4800 or p.area < 40:
        continue
    cell = (floor(x / 500), floor(y / 500))
    city[cell].append((p, h))
for (x, y), items in city.items():
    obj = Mesh(f"city/{x}/{y}")
    for p, h in items:
        if not p.is_valid or p.area < 45:
            continue
        g = p.simplify(0.55)
        if h <= 6 and p.area > 200:
            h = 9 + (int(p.area) % 5) * 3
        c = rng.choice(["cec6b6", "e1dace", "ccd2d1", "c4bcb0", "d3c9be", "c3c4ba"])
        obj.skin(g, float(h), rng.choice(["c0bab0", "d0c8be", "bec6c6", "9baab2"]), -0.52, c)
# Plan road outlines are used in the precinct.
paintland(rim, "d4d2bf")
for a in landscape.geoms if hasattr(landscape, "geoms") else [landscape]:
    paintland(a, "8ead75")
paintland(water, "4e9da8")
paintland(yun_bridge, "c8c4b8")
paintland(bridge_aprons(), "ccc4b9")
paintland(drive, "838789")
bridge_paths = bridge_axes()
paintland(line(bridge_paths, 8.5), "788588")
paintland(line(bridge_paths, 6.3), "d6d2c6")

for i, g, t in ways:
    if "name" not in t or "highway" not in t or len(g) < 2 or len(t["name"]) < 3:
        continue
    l = L(g - offset)
    name = t["name"]
    if l.length < 80:
        continue
    if name not in towns or towns[name].length < l.length:
        towns[name] = l
for name, l in towns.items():
    if l.length < 170:
        continue
    x, y = l.interpolate(0.5, normalized=True).coords[0]
    labels.append([name, round(x, 1), round(y, 1), "street", "road"])
for p, t in nodes.values():
    if t.get("highway") == "bus_stop" and "name" in t:
        x, y = np.array(p) - offset
        labels.append([t["name"], round(x, 1), round(y, 1), "bus", "poi"])
major = []
for i, g, t in ways:
    if len(g) < 3 or "building" not in t:
        continue
    name = t.get("name", "")
    if name and name.startswith(("B", "C", "A", "T", "D")):
        major.append([name, *np.mean(g - offset, axis=0).round(2).tolist()])
print(Counter(x[3] for x in labels).most_common(18), len(city), flush=True)
cv2.imwrite("web/land.webp", im, [cv2.IMWRITE_WEBP_QUALITY, 93])
meta = {"lon": lon, "lat": lat, "span": span, "places": labels, "campus": major}
Path("web/places.json").write_text(
    json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf8"
)
save("web/region.gz")
