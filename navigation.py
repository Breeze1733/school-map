"""Ground contact shade and offline geometry checks. Only shade ships with the map."""

from terrain import *
from library import PORTICO
from field_details import second_xy
from bridges import court_fence, court_row, north_foot, northXY, southXY, south_exit_xy
from teaching import WELL, CENTER, BAY, NORTH, SOUTH
import cv2

N = 3600
scale = 2


def coord(x, y):
    return np.array([x * scale + N / 2, N / 2 + (135 - y) * scale])


def px(pts):
    return np.rint(np.asarray(pts) * [scale, -scale] + [N / 2, N / 2 + 135 * scale]).astype("int32")


def fill(mat, geom, value):
    for g in parts(geom):
        cv2.fillPoly(mat, [px(ring.coords) for ring in (g.exterior, *g.interiors)], value)


nav = np.zeros((N, N), np.uint8)
height = np.full((N, N), 5, np.uint8)
walls = np.full((N, N), 255, np.uint8)
fill(nav, water, 98)
fill(height, border, 3)  # 13 cm paving, quantized to the nearest 5 cm
fill(height, drive, 0)
fill(height, disk(0, 0, 55.8, 90), 39)
fill(height, arc(0, 0, 55.6, 67, radians(97), radians(223)), 39)
fill(height, arc(0, 0, 55.7, 75.1, A - 0.458, A + 0.458), 21)
for j in range(6):
    fill(height, arc(0, 0, 55.72 + j * 0.68, 56.4 + j * 0.68, A - 0.458, A + 0.458), round(39 - j * 3.14))
for j in range(6):
    fill(height, axial(rect(75.1 + j * 0.65, 0, 0.65, 24)), round(20.6 - 2.92 * j))
for j in range(28):
    s = 54.1 + j * 0.36 + (1.69 if j >= 14 else 0)
    fill(height, axial(rect(-s, 0, 0.41, 22)), round(38.1 + 3.08 * j))
fill(height, axial(rect(-59.84, 0, 1.82, 22)), 78)
fill(height, axial(rect(-68.47, 0, 5.77, 22)), 122)
fill(height, axial(rect(22.7, 0, 3.5, 11)), 47)
short_bridge = line(L([(36, 25), (68, 46)]), 6)
fill(height, short_bridge, 8)
fill(nav, short_bridge, 0)
# Reserve the exposed flights even where a canopy, landing or tree crown
# projects over them. Keep obstacles at the four actual portico columns.
flights = np.zeros_like(nav)
fill(flights, axial(box(-69.2, -10.6, -51, 10.6)), 1)
for column in PORTICO:
    fill(flights, disk(*column, 0.63), 0)


# Draw the elevated walk layer directly from the same triangles as the renderer.
def surface_triangles(tris, deck, flight=False, replace=False):
    for tri in tris:
        a, b, c = tri
        u = b - a
        v = c - a
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 0.0001:
            continue
        I, J = px(tri[:, :2]).min(0) - 1
        K, M = px(tri[:, :2]).max(0) + 2
        Y, X = np.ogrid[J:M, I:K]
        dx = (X - N / 2) / scale - a[0]
        dy = 135 + (N / 2 - Y) / scale - a[1]
        U = (dx * v[1] - dy * v[0]) / det
        V = (dy * u[0] - dx * u[1]) / det
        mask = (U >= -0.002) & (V >= -0.002) & (U + V <= 1.002)
        grid = height[J:M, I:K]
        levels = np.rint((a[2] + U * u[2] + V * v[2])[mask] * 20)
        grid[mask] = levels if replace else np.maximum(grid[mask], levels)
        if deck:
            nav[J:M, I:K][mask] = 24
        elif flight:
            flights[J:M, I:K][mask] = 1


for j in range(8):
    fill(height, axial(rect(316.7 + j * 0.59, 0, 0.6, 62)), round(3.4 + 2.26 * (7 - j)))
for j in range(47):
    fill(height, axial(rect(293.25 + j * 0.5, 0, 0.51, 62)), round(3.8 + 0.335 * j))
for j in range(4):
    fill(height, axial(rect(363.91 - j * 1.52, -0.56, 1.53, 11.95)), round(4.4 + j * 3.52))
fill(height, axial(rect(355.9, -0.56, 6.71, 11.95)), 15)
for path in ["web/region.gz", "web/campus.gz"]:
    with gzip.open(path, "rb") as fin:
        meta = json.loads(fin.read(int.from_bytes(fin.read(4), "little")))
        for name, n, f in meta["mesh"]:
            pts = np.frombuffer(fin.read(n * 12), "<f4").reshape((-1, 3))
            face = np.frombuffer(fin.read(f * 16), "<u4").reshape((-1, 4))[:, :3]
            # Use just the sloped kerbs. Paint, drains and roadside barriers
            # share the apron mesh and are not part of the walking surface.
            if name == "street/天桥坡口":
                surface_triangles(pts[face], False, replace=True)
            if name.startswith(("deck/", "relief/")):
                surface_triangles(
                    pts[face],
                    name.startswith("deck/"),
                    name in {"relief/音乐厅南阶", "relief/韵湖西岸台阶", "relief/A4 台地"},
                )
            if not name.startswith(("city/", "block/")):
                continue
            xyz = pts[face]
            xyz = xyz[(xyz[:, :, 2].min(1) > 3.1) & (np.abs(xyz[:, :, :2]).max((1, 2)) < 1040)]
            # Ignore the vertical faces for top projection.
            diff = xyz[:, 1:, :2] - xyz[:, :1, :2]
            a = np.abs(diff[:, 0, 0] * diff[:, 1, 1] - diff[:, 0, 1] * diff[:, 1, 0])
            for tri in px(xyz[a > 0.06, :, :2]):
                cv2.fillConvexPoly(walls, tri, 0)
# The usual tree buffer spans several metres and seals the gaps between
# the court trees. Reserve their actual square pits below instead.
court_centres = [northXY(s, 3.25) for s in court_row]
for name, rows in meta["instances"].items():
    if name == "trees/shrub":
        continue
    for x, y, z, w, a, b in rows:
        if any(hypot(x - u, y - v) < 0.01 for u, v in court_centres):
            continue
        cv2.circle(walls, tuple(np.rint(coord(x, y)).astype(int)), 2, 0, -1)
nav[(nav != 24) & (cv2.erode(walls, np.ones((11, 11), np.uint8)) == 0)] = 255
# The south entrance is sheltered by the canteen balcony, 5 m above
# the forecourt. Exclude the exterior stair and stop short of the glazing.
forecourt = P([second_xy(u, v) for u, v in [(1.1, -13.7), (19, -13.7), (19, -3.1), (1.1, -3.1)]])
fill(flights, forecourt, 1)
# Tree clearance around the two small planter beds should not block the
# gym ramp mouth. Keep the D4 through path open to the end of its slope.
for axis, a, b in [(southXY, -3.6, 0.6), (south_exit_xy, 0, 4), (south_exit_xy, 4, 11.5)]:
    fill(flights, P([axis(u, t) for u, t in [(a, -3.5), (b, -3.5), (b, 3.5), (a, 3.5)]]), 1)
nav[(flights == 1) & (nav != 24)] = 0
for centre in court_centres:
    # Select cell centres inside the pit. Rounding its four corners first
    # can extend the blocked area by a full cell into the stair lane.
    pit = rect(*centre, 1.26, 1.26, -0.3454)
    i, j = np.rint(coord(*pit.centroid.coords[0])).astype(int)
    for u in range(i - 2, i + 3):
        for v in range(j - 2, j + 3):
            if pit.covers(Point((u - N / 2) / scale, 135 + (N / 2 - v) / scale)):
                nav[v, u] = 255
fill(nav, line(L([northXY(s, court_fence) for s in (107.5, 182.2)]), 0.38), 255)
# Leave the raised landings open, excluding the atrium cutout and actual masonry.
fill(nav, WELL.buffer(0.34, join_style=2), 255)
for index in range(39427, 39436):
    fill(nav, shape(index).buffer(0.13, join_style=2), 255)
fill(nav, line(north_shore.offset_curve(0.78), 1.51), 255)
for y in (NORTH, SOUTH):
    for i in (-3, -2, -1, 1, 2, 3):
        fill(nav, rect(CENTER + i * BAY, y, 1.03, 1.88), 255)
# Add indirect contact shade beneath the actual crowns. Do not change nav or deck height.
foliage = np.zeros_like(nav)
for name, rows in meta["instances"].items():
    if not name.startswith("trees/") or name == "trees/shrub":
        continue
    for x, y, z, a, r, h in rows:
        u, v = np.rint(coord(x, y)).astype(int)
        cv2.circle(foliage, (u, v), max(1, round(r * 1.82)), 68, -1)
canopy = cv2.GaussianBlur(foliage, (21, 21), 4.1)
ambient = cv2.distanceTransform(walls, cv2.DIST_L2, 3)
ambient = np.rint(255 - 95 * np.exp(-ambient / 6)).astype(np.uint8)
ambient = cv2.subtract(ambient, canopy)
if __name__ == "__main__":
    cv2.imwrite("web/ground.png", ambient, [cv2.IMWRITE_PNG_COMPRESSION, 8])
