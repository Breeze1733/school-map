from pathlib import Path
import concurrent.futures as cf, sys

if Path("tools/deps").is_dir():
    sys.path.insert(0, "tools/deps")
if Path("tools/mvt").is_dir():
    sys.path.append("tools/mvt")
import cv2, math, numpy as np, mapbox_vector_tile as mvt, json


def load(index):
    x, y = index
    p = Path(f"data/far/{x}-{y}.pbf")
    return x, y, mvt.decode(p.read_bytes())


t = json.loads(Path("web/places.json").read_text("utf8"))
tx = (t["lon"] + 180) / 360 * 2048
ty = (1 - math.asinh(math.tan(math.radians(t["lat"]))) / math.pi) * 1024
N = 4096
im = np.full((N, N, 3), (180, 200, 196), np.uint8)
with cf.ThreadPoolExecutor(4) as pool:
    for x, y, d in pool.map(
        load, [(i, j) for i in range(int(tx) - 2, int(tx) + 3) for j in range(int(ty) - 2, int(ty) + 3)]
    ):
        for layer in ["landuse", "landcover", "water", "transportation"]:
            for o in d.get(layer, {}).get("features", []):
                k = o["properties"].get("class")
                g = o["geometry"]
                typ = g["type"]
                clr = {
                    "grass": (131, 178, 150),
                    "wood": (108, 149, 105),
                    "farmland": (139, 178, 163),
                    "residential": (188, 203, 207),
                }.get(k, (170, 153, 84) if layer == "water" else None)
                for ring in g["coordinates"] if typ.startswith("Multi") else [g["coordinates"]]:

                    def xy(points):
                        u = np.asarray(points) / 4096 + [x - tx, ty - y - 1]
                        return np.rint((u * [18017, -17902] / 73500 + 0.5) * N).astype("int32")

                    if "LineString" in typ and k in ("motorway", "trunk", "primary", "secondary"):
                        cv2.polylines(im, [xy(ring)], False, (215, 231, 236), 1, cv2.LINE_AA)
                    elif "Polygon" in typ and clr:
                        cv2.fillPoly(im, [xy(q) for q in ring], clr)
cv2.imwrite("web/horizon.webp", im, [cv2.IMWRITE_WEBP_QUALITY, 87])
