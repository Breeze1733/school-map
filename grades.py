"""Relative site levels, separate from the local steps, curbs and floor heights."""

import base64
import json
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import zoom, gaussian_filter1d
from scipy.spatial import cKDTree
import shapely as sh
from entrances import entries
import residence_slope as slope
import residence_fronts as fronts
from residence_site import STAIR_BASE, DOOR, CLEAR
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


def residence_field(field, rows):
    """Fit local residuals so denser samples here don't reshape the teaching district."""
    extra = json.loads(Path("source/residence-levels.json").read_text())
    samples = np.array([r[1:] for r in rows + extra])
    xy = samples[:, :2]
    residual = samples[:, 2] + 0.5 - level(field, xy)
    # The north perimeter is an independent pass. Preserve its relative
    # profile, estimating a single intercept against the previous surface.
    north = np.array([sid[16:20] == "1257" for sid, *_ in rows + extra])
    residual[north] -= residual[north].mean()
    fit = RBFInterpolator(xy, residual, smoothing=65)
    # Fade back to the campus field beyond the residence streets.
    j, i = np.mgrid[:NY, :NX]
    grid = np.column_stack([X0 + i.ravel() * STEP, Y0 + j.ravel() * STEP])
    distance = cKDTree(xy[len(rows) :]).query(grid, distance_upper_bound=120)[0]
    near = np.isfinite(distance)
    t = np.clip((120 - distance[near]) / 65, 0, 1)
    field.ravel()[near] += fit(grid[near]) * t**2 * (3 - 2 * t)
    np.clip(field, 0, 16, out=field)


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


def road_profiles(field):
    # Estimate a longitudinal profile on each alignment. Taper the correction
    # over the shoulder, normalising the weights where multiple lanes meet.
    weight, total = np.zeros_like(field), np.zeros_like(field)
    for line, width in [*roads, (slip, 9)]:
        stations = np.linspace(0, line.length, int(np.ceil(line.length)) + 1)
        pts = sh.get_coordinates(sh.line_interpolate_point(line, stations))
        z = gaussian_filter1d(level(field, pts), 3, mode="wrap" if line.is_ring else "nearest")
        left, bottom, right, top = line.buffer(width / 2 + 4).bounds
        j, i = np.mgrid[
            max(0, int((bottom - Y0) / STEP)) : min(NY, int((top - Y0) / STEP) + 1),
            max(0, int((left - X0) / STEP)) : min(NX, int((right - X0) / STEP) + 1),
        ]
        xy = np.column_stack((X0 + i.ravel() * STEP, Y0 + j.ravel() * STEP))
        d, k = cKDTree(pts).query(xy, distance_upper_bound=width / 2 + 3)
        mask = np.isfinite(d)
        w = np.clip((width / 2 + 3 - d[mask]) / 4, 0, 1)
        index = (j.ravel()[mask], i.ravel()[mask])
        weight[index] += w
        total[index] += w * z[k[mask]]
    shift = (total - field * weight) / np.maximum(weight, 1)
    return field + cv2.GaussianBlur(shift, (5, 5), 0.85) * 0.86


def approach_level(road, shape, axes):
    # A facade near a street is a better indicator than the roof centroid of
    # a deep courtyard. Limit the correction for blocks far from the sample run.
    xy = sh.get_coordinates(shape.exterior.segmentize(4))
    distance, idx = axes.query(xy)
    close = distance < min(42, np.min(distance) + 8)
    center = level(road, np.array(shape.centroid.coords))[0]
    if not np.any(close):
        return center
    edge = np.median(level(road, axes.data[idx[close]]))
    return center + 0.65 * np.clip(edge - center, -1.2, 1.2)


def build_levels(meshes):
    rows = json.loads(Path("source/road-levels.json").read_text())
    road = road_field(rows)
    residence_field(road, rows)
    # Preserve the continuous field through the two passages. Otherwise
    # the C8 landing and the level court pads tug the two edges apart.
    corridor = np.zeros_like(road, "uint8")
    paint(corridor, CLEAR.buffer(STEP / 2), 1)
    smooth = cv2.GaussianBlur(corridor.astype("f"), (5, 5), 0.9)
    road += (road_profiles(road) - road) * (1 - smooth)
    j, i = np.ogrid[:NY, :NX]
    x, y = X0 + i * STEP, Y0 + j * STEP
    stair_base = slope.fit_slope(road, rows, x, y)
    paint(corridor, slope.CLEAR.buffer(STEP / 2), 1)
    street_samples = cKDTree(
        np.vstack([sh.get_coordinates(line.segmentize(2)) for line, _ in [*roads, (slip, 9)]])
    )
    raised = {"block/" + e.key for e in entries}
    housing = {name: m for name, m in meshes.items() if hasattr(m, "wings")}
    # Keep roofs, athletics tracks and the pool horizontal. Use upper walls
    # to exclude low paving, fences and detached landscaping in block layers.
    footprints = []
    towers = {}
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
        if hasattr(m, "foundation"):
            towers[name] = m.foundation
            continue
        if name in raised or name in housing:
            continue
        if name in entrances or name.startswith("block/"):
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
        z = approach_level(road, shape, street_samples)
        for key in ("deck/一饭前阶", "deck/商铺外梯", "deck/E1北侧台阶"):
            if shape.covers(anchors[key].centroid):
                origin = (
                    nearest_points(drive, anchors[key])[0]
                    if key != "deck/E1北侧台阶"
                    else anchors[key].centroid
                )
                z = level(road, np.array(origin.coords))[0]
        paint(pads, shape, z)
    # The long residence blocks span sloping terrain. Keep separate rigid
    # storeys for each wing, and leave courtyards and open bays on grade.
    # Use the actual stepped outlines of the five towers. Their former
    # buffered hulls also flattened the verges and the recesses between bays.
    tower_levels = {}
    for name, outline in towers.items():
        edge = sh.get_coordinates(outline.exterior.segmentize(2))
        z = round(float(np.median(level(road, edge))), 2)
        tower_levels[name] = z
        paint(pads, outline.buffer(-0.75), z)
    wings = {}
    for name, m in housing.items():
        spans = []
        for start, outline, through in m.wings:
            pts = sh.get_coordinates(outline.exterior.segmentize(2))
            z = round(float(np.median(level(road, pts))), 2)
            spans.append([start, z])
            if not through:
                paint(pads, outline.buffer(-0.65), z)
        wings[name] = spans
    # Release the inferred edges of building pads where a playing field
    # or a level shore needs a transition. Keep observed landings fixed.
    # Across narrow spaces (e.g. B4/B6/B8), independently buffered pads
    # can come within a single grid cell. Interpolate through the gap instead
    # of introducing a vertical step at the arbitrary edge of the buffers.
    window = np.ones((5, 5), np.uint8)
    low = cv2.erode(np.where(pads >= 0, pads, np.inf), window)
    high = cv2.dilate(pads, window)
    conflicts = (high - low > 0.32).astype(np.uint8)
    setback = cv2.dilate(conflicts, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    for lake in water.geoms:
        if lake.area > 1:
            paint(setback, lake.buffer(13), 1)
    # The south end of the residential track almost touches the canteen.
    # Use the oval rather than the hull of the stands to keep their levels independent.
    ovals = []
    for x, y, angle, half, *_ in tracks:
        path = L([np.add([x, y], rotate_xy(0, v, angle)) for v in (-half, half)])
        ovals.append((path.buffer(51.5), level(road, np.array([[x, y]]))[0]))
        paint(setback, path.buffer(64), 1)
    for outline in anchors.values():
        paint(setback, outline.buffer(3), 0)
    pads[setback > 0] = -1
    for oval, z in ovals:
        paint(pads, oval, z)
    # The marked badminton courts are level locally. They need not share
    # the same floor height as the neighbouring dorms or each other.
    for _, x, y, _ in json.loads(Path("source/rackets.json").read_text())["badminton"]:
        if -610 < x < -420 and 330 < y < 470:
            paint(pads, sh.box(x - 3.68, y - 7.55, x + 3.68, y + 7.55), level(road, np.array([[x, y]]))[0])
    # Limit the influence of level pads on lanes passing under eaves.
    cap = cv2.distanceTransform(1 - axes, cv2.DIST_L2, 5) * STEP * 0.17
    active = pads >= 0
    pads[active] = (road + (pads - road).clip(-cap, cap))[active]
    pads[axes > 0] = -1
    # Keep the road-side apron low under each stair and return ramp. Rise
    # inside the stone retaining walls, beneath the upper landing only.
    # Tie the C8 return stair to the lower, west end of the landing.
    stair_z = round(float(level(road, np.array([[DOOR - 9.83, 375.48]]))[0]), 2)
    paint(pads, STAIR_BASE.buffer(0.98, join_style=2), stair_z)
    thresholds = {"entry/C8": stair_z, slope.STAIRS: stair_base}
    thresholds[fronts.RAMP] = round(float(level(road, np.array([[fronts.RX, 230]]))[0]), 2)
    # Keep the descent below the visible pavement. Both retaining walls
    # separate the cut from the level tower foundation beside it.
    for y in range(220, 231, STEP):
        strip = sh.box(fronts.WEST - 0.5, y - 0.25, fronts.EAST + 0.5, y + 0.25)
        paint(pads, strip, thresholds[fronts.RAMP] - (230 - y) * 0.17)
    for e in entries:
        loop = roads[6][0]
        approach = loop.interpolate(loop.project(sh.Point(-105, e.y)))
        base = round(float(level(road, np.array(approach.coords))[0]), 2)
        thresholds[e.layer] = base
        # The convex hull of A4's stair fan overlaps the NE corner of A3.
        # Relax that unobserved strip while holding the actual fan and A3 west entrance.
        if e.key == "A3":
            transition = sh.box(-46, 335, -13, 385)
            paint(pads, transition.difference(anchors["relief/A4 台地"]), -1)
            paint(pads, e.pad.difference(transition), base + e.rise)
        else:
            paint(pads, e.pad, base + e.rise)
        paint(pads, e.apron.buffer(0.55, join_style=2), base)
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
    pads[corridor > 0] = -1
    keep = (axes > 0) | (pads >= 0) | (corridor > 0)
    delta = np.where(pads >= 0, pads - road, 0)
    blend = delta.copy()
    for _ in range(55):
        blend = cv2.blur(blend, (3, 3))
        blend[fixed > 0] *= 0.7
        blend[keep] = delta[keep]
    inside = np.zeros_like(fixed)
    paint(inside, rim.buffer(20), 1)
    fade = (1 - cv2.distanceTransform(1 - inside, cv2.DIST_L2, 5) / 75).clip(0, 1)
    grid = np.rint((road + blend) * fade * 100).clip(0, 65535).astype("<u2")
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
    for e in entries:
        floors["block/" + e.key] = round(thresholds[e.layer] + e.rise, 2)
    floors.update(tower_levels)
    # Anchor the flights to the finished ground, after pad transitions.
    for name, x, y in [(fronts.C4, fronts.CX, fronts.C4_FOOT), (fronts.D5, fronts.D5_FOOT, 229.71)]:
        thresholds[name] = round(float(level(metres, np.array([[x, y]]))[0]), 2)
    meta = dict(
        wings=wings,
        thresholds=thresholds,
        floors=floors,
        x0=X0,
        y0=Y0,
        step=STEP,
        nx=NX,
        ny=NY,
        lakes=lakes,
        cm=base64.b64encode(grid).decode(),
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
