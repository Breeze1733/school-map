"""Relative site levels, separate from the local steps, curbs and floor heights."""

import base64
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import zoom
from shapely import Polygon, union_all
from shapely.ops import nearest_points

from terrain import drive, rim, water, parts, roads, disk, slip, L, xy as rotate_xy
from sports import tracks

X0, Y0 = -896, -832
STEP = 2
NX, NY = 833, 961


def road_field(rows):
    # One capture run and camera height. Only differences in Z are meaningful.
    samples = np.array([r[1:] for r in rows])
    fit = RBFInterpolator(samples[:, :2], samples[:, 2] + 0.5, smoothing=150)
    y, x = np.mgrid[: (NY - 1) // 4 + 1, : (NX - 1) // 4 + 1]
    xy = np.column_stack((X0 + x.ravel() * 8, Y0 + y.ravel() * 8))
    coarse = fit(xy).reshape(x.shape)
    return zoom(coarse, (NY / y.shape[0], NX / x.shape[1]), order=3).clip(0, 16).astype("f")


def paint(grid, shape, value):
    for p in parts(shape):
        contours = [
            np.rint((np.asarray(r.coords) - [X0, Y0]) / STEP).astype("i") for r in (p.exterior, *p.interiors)
        ]
        cv2.fillPoly(grid, contours, float(value))


def level(grid, xy):
    u, v = ((xy - [X0, Y0]) / STEP).T
    i, j = u.astype(int).clip(0, NX - 2), v.astype(int).clip(0, NY - 2)
    a, b = u - i, v - j
    return (1 - b) * ((1 - a) * grid[j, i] + a * grid[j, i + 1]) + b * (
        (1 - a) * grid[j + 1, i] + a * grid[j + 1, i + 1]
    )


def build_levels(meshes):
    road = road_field(json.loads(Path("source/road-levels.json").read_text()))
    # Keep roofs, athletics tracks and the pool horizontal. Use upper walls
    # to exclude low paving, fences and detached landscaping in block layers.
    footprints = []
    entrances = {
        "deck/一饭前阶",
        "deck/商铺外梯",
        "deck/E1北侧台阶",
        "deck/B2台阶",
        "relief/A4 台地",
        "relief/音乐厅南阶",
        "relief/B11露天剧场",
        "relief/B3内庭平台",
    }
    anchors = {}
    # The two flights flank the circular library forecourt.
    footprints.append(disk(0, 0, 58, 64))

    for name, m in meshes.items():
        if name in entrances or name.startswith(("block/", "sport/游泳场")):
            xyz = np.asarray(m.v, "f")
            xy = xyz[xyz[:, 2] > 5, :2] if name.startswith("block/") else xyz[:, :2]
            if len(xy) >= 3:
                outline = Polygon(cv2.convexHull(np.ascontiguousarray(xy))[:, 0])
                footprints.append(outline.buffer(2.9))
                if name in entrances:
                    anchors[name] = outline
    fixed = np.zeros_like(road, "uint8")
    paint(fixed, drive.buffer(1.5), 1)
    axes = np.zeros_like(fixed)
    for line, width in [*roads, (slip, 9)]:
        paint(axes, line.buffer(max(2.4, width / 2 - 0.6)), 1)
    pads = np.full_like(road, -1)
    for shape in parts(union_all(footprints)):
        # At tight thresholds tie the base to the approach instead of the back wall.
        origin = shape.centroid
        for key in ("deck/一饭前阶", "deck/商铺外梯", "deck/E1北侧台阶"):
            if shape.covers(anchors[key].centroid):
                origin = (
                    nearest_points(drive, anchors[key])[0]
                    if key != "deck/E1北侧台阶"
                    else anchors[key].centroid
                )
        paint(pads, shape, level(road, np.array(origin.coords))[0])
    # The south end of the residential track almost touches the canteen.
    # Use the oval rather than the hull of the stands to keep their levels independent.
    for x, y, angle, half, *_ in tracks:
        path = L([np.add([x, y], rotate_xy(0, v, angle)) for v in (-half, half)])
        paint(pads, path.buffer(51.5), level(road, np.array([[x, y]]))[0])
    # Limit the influence of level pads on lanes passing under eaves.
    cap = cv2.distanceTransform(1 - axes, cv2.DIST_L2, 5) * STEP * 0.17
    active = pads >= 0
    pads[active] = (road + (pads - road).clip(-cap, cap))[active]
    pads[axes > 0] = -1
    lakes = []
    for lake in water.geoms:
        if lake.area < 1:
            continue
        z = round(float(level(road, np.array(lake.centroid.coords))[0]), 2)
        # Four corners of every shore cell must agree, including on islands.
        paint(pads, lake.buffer(1.65), z)
        for ring in [lake.exterior, *lake.interiors]:
            points = np.asarray(ring.segmentize(0.3).coords)
            i, j = np.floor((points - [X0, Y0]) / STEP).astype(int).T
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
                pads[j + b, i + a] = z
        lakes.append([*lake.centroid.coords[0], z])
    # Relax just the difference from the road field. The carriageways are
    # Dirichlet boundaries, so a nearby level floor cannot pull a road up.
    keep = (axes > 0) | (pads >= 0)
    delta = np.where(pads >= 0, pads - road, 0)
    blend = delta.copy()
    for _ in range(55):
        blend = cv2.blur(blend, (3, 3))
        blend[fixed > 0] *= 0.7
        blend[keep] = delta[keep]
    inside = np.zeros_like(fixed)
    paint(inside, rim.buffer(20), 1)
    fade = (1 - cv2.distanceTransform(1 - inside, cv2.DIST_L2, 5) / 75).clip(0, 1)
    grid = np.rint((road + blend) * fade * 100).astype("<u2")
    # Eaves and arcades can project beyond a foundation or over the shore.
    # Keep the upper structure rigid even in those cells.
    metres = grid.astype("f") * 0.01
    floors = {}
    for name, m in meshes.items():
        if name.startswith("block/"):
            pts = np.asarray(m.v, "f")
            xy = pts[pts[:, 2] > 5, :2]
            if len(xy):
                floors[name] = round(float(np.median(level(metres, xy))), 2)
    meta = dict(
        floors=floors, x0=X0, y0=Y0, step=STEP, nx=NX, ny=NY, lakes=lakes, cm=base64.b64encode(grid).decode()
    )
    return metres, meta


def conform(grid, name, vertices, faces):
    if not name.startswith(
        ("street", "paths", "relief/", "site/", "shore/", "sport/", "gate/", "construction/", "planting/")
    ):
        return vertices, faces
    # Bisect long edges until the rendered surface follows the walking field.
    out = []
    for _ in range(27):
        tri = vertices[faces[:, :3], :2]
        edges = np.roll(tri, -1, axis=1)
        lengths = ((tri - edges) ** 2).sum(axis=2)
        size = lengths.max(axis=1)
        large = size > 3**2
        if name == "street":
            # Refine even short fragments of asphalt and paint at the foot of a bank.
            z0 = vertices[faces[:, 0], 2]
            large |= (size > 0.36**2) & (z0 >= -0.0121) & (z0 <= 0.023) & (z0 != np.float32(0.012))
        out.append(faces[~large])
        if not large.any():
            break
        tri, edges, faces, lengths = (a[large] for a in (tri, edges, faces, lengths))
        z = level(grid, tri.reshape(-1, 2)).reshape(-1, 3)
        mid = level(grid, ((tri + edges) * 0.5).reshape(-1, 2)).reshape(-1, 3)
        errors = np.abs(mid - 0.5 * (z + np.roll(z, -1, axis=1)))
        split = (errors.max(axis=1) > 0.009) | (lengths.max(axis=1) > 22**2)
        if name == "street":
            center = level(grid, tri.mean(axis=1))
            split |= np.abs(center - z.mean(axis=1)) > 0.009
        out.append(faces[~split])
        if not split.any():
            break
        f = faces[split]
        i = lengths[split].argmax(axis=1)
        idx = np.arange(len(f))
        a, b, c = (f[idx, (i + k) % 3] for k in range(3))
        pair, inv = np.unique(np.sort(np.column_stack((a, b)), axis=1), axis=0, return_inverse=True)
        m = inv.ravel().astype("<u4") + len(vertices)
        vertices = np.vstack((vertices, vertices[pair].mean(axis=1)))
        faces = np.vstack((np.column_stack((a, m, c, f[:, 3])), np.column_stack((m, b, c, f[:, 3]))))
    else:
        out.append(faces)
    return vertices, np.vstack(out)
