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

from terrain import border, drive, rim, water, parts, roads, disk, slip, L, xy as rotate_xy
from sports import SOUTH_OUTER, tracks
import basketball
import hotel_sports as hotel
import south_courts
import sports_garden
import stadium
import tennis
import volleyball
import west_courts
import dorm_courts
import table_tennis as tables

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


def seat_south_bridge(grid):
    """Level the gym threshold and D4 stair apron in the centimetre field."""
    from bridges import D4_APRON, southXY, south_exit_xy

    # Include the grid nodes supporting the whole apron, including the
    # roadside treads. Sample its height near the turn, not the distant road.
    for axis, corners, station in (
        (southXY, [(-0.6, -6.4), (-0.6, 6.4), (1.2, 6.4), (1.2, -6.4)], -4.5),
        (south_exit_xy, D4_APRON, 4),
    ):
        apron = Polygon([axis(u, v) for u, v in corners])
        x, y = axis(station, 0)
        z = round(float(level(grid, np.array([[x, y]]))[0]))
        i, j = np.rint((np.array([x, y]) - [X0, Y0]) / STEP).astype(int)
        patch = grid[j - 12 : j + 13, i - 12 : i + 13]
        yy, xx = np.mgrid[-12:13, -12:13] * STEP
        nodes = sh.points(xx + X0 + i * STEP, yy + Y0 + j * STEP)
        gap = sh.distance(nodes, apron)
        # Fade back into the sampled field without moving a carriageway.
        weight = (9 - gap) / 6
        if axis is southXY:
            # Keep the climb back towards the gym gradual. The opposite
            # side descends under the abutment towards the first pier.
            dx, dy = np.subtract(axis(0, 1), axis(0, 0))
            u = dy * (xx + X0 + i * STEP - axis(0, 0)[0]) - dx * (yy + Y0 + j * STEP - axis(0, 0)[1])
            z = z + 6.4 * np.maximum(u - 2.8, 0)
            weight = (15 - gap) / 12
        weight = np.minimum(weight, sh.distance(nodes, drive) / 3).clip(0, 1)
        patch[:] = np.rint(patch + (z - patch.astype(float)) * weight)


def seat_north_bridge(grid):
    """Flatten the bearing lines before fitting the ramp, keeping the court pad fixed."""
    from bridges import northXY, north_start, north_foot

    for s in (north_start, north_foot):
        x, y = northXY(s, 0)
        z = round(float(level(grid, np.array([[x, y]]))[0]))
        if s == north_start:
            # Split the approach rise between the ramp and the court fork.
            z = round(z * 0.35 + level(grid, np.array([[-156, 482]]))[0] * 0.65)
        # Work in the tangent frame of the landing. Include all four
        # interpolation nodes even at the outside corners of the deck.
        dx, dy = np.subtract(northXY(s, 1), (x, y))
        i, j = np.rint((np.array([x, y]) - [X0, Y0]) / STEP).astype(int)
        patch = grid[j - 16 : j + 17, i - 16 : i + 17]
        yy, xx = np.mgrid[-16:17, -16:17] * STEP
        xx, yy = xx + X0 + i * STEP - x, yy + Y0 + j * STEP - y
        u, v = -dy * xx + dx * yy, dx * xx + dy * yy
        along = (abs(u) - 3) / 9
        across = (abs(v) - 6.9) / 5
        if s == north_foot:
            # Keep the bearing cells flat, then blend only as far as the
            # first grid nodes of the basketball pad, behind the fence.
            across = np.where(v < 0, (-v - 6) / 3.4, across)
        if s == north_start:
            # Ease into the grey walk towards the crossing. The building on
            # the north and the level tennis approach to the south stay fixed.
            along = np.where(u < -3, (-u - 3) / 26, along)
            across = np.maximum(across, (abs(yy) - 4.5) / 7.4)
        weight = 1 - np.maximum(along, across).clip(0, 1)
        patch[:] = np.rint(patch + (z - patch.astype(float)) * weight)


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
        if width >= 19:
            # On the wide roads the two sides have separate observations.
            # Preserve the fitted crossfall at the shoulders instead of
            # projecting both sides onto the centreline elevation.
            t = np.minimum(1, d[mask] / (width / 2))
            w *= 1 - t * t * (3 - 2 * t)
        index = (j.ravel()[mask], i.ravel()[mask])
        weight[index] += w
        total[index] += w * z[k[mask]]
    shift = (total - field * weight) / np.maximum(weight, 1)
    return field + cv2.GaussianBlur(shift, (5, 5), 0.85) * 0.86


def south_track_approach(road):
    # No level samples on the R41 parking spur. Extending the regional
    # gradient to its blind end put it 1.8 m below the track just beyond
    # the sidewalk. Take up the rise along the spur, away from R06 and
    # before the measured R15 approach. The transition length is estimated.
    x, y = stadium.point(0, -tracks[0][3])
    j, i = np.ogrid[:NY, :NX]
    dx, dy = X0 + i * STEP - x, Y0 + j * STEP - y
    def ease(t):
        t = t.clip(0, 1)
        return t * t * (3 - 2 * t)

    blend = ease((90 - np.hypot(dx, dy)) / (90 - SOUTH_OUTER)) * ease(-dy / 26)
    z = level(road, np.array([[stadium.X, stadium.Y]]))[0]
    road += blend * (z - road)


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


def seat_west_courts(pads, road):
    """Keep both streets fixed. Put the largest changes under the planting."""
    centre = level(road, np.array([[west_courts.MID, 402]]))[0]
    y = np.arange(388, 418, STEP)
    for s in west_courts.SIDES:
        # Two independent terraces and a 24 cm change across the 4 m links.
        court = centre + s * 0.12
        landing = court + s * 0.14
        for offset in range(0, 25, STEP):
            i = (west_courts.MID + s * offset - X0) // STEP
            curb = road[np.array([386 - Y0, 418 - Y0]) // STEP, i]
            slab = centre if offset == 0 else court
            terrace = np.full_like(y, slab, dtype=float)
            terrace[[0, -1]] = 0.8 * curb + 0.2 * slab
            # Extend the gentle landing beyond the full width of both
            # ramps. Flare the path at each end to pass the tree wells.
            path = np.interp(y, [386, 396.5, 407.5, 418],
                             [curb[0], landing + 0.04, landing - 0.04, curb[1]])
            if offset >= 22:
                terrace = path
            elif offset == 20:
                weight = np.interp(y, [390, 396, 408, 414], [1, 0.5, 0.5, 1])
                terrace += weight * (path - terrace)
            pads[(y - Y0) // STEP, i] = terrace


def upper_xy(vertices):
    # Ignore attached paving. A fixed 5 m cutoff loses the entire shell
    # of a one-storey building such as the 5L-055 service block.
    z = vertices[:, 2]
    return vertices[z > min(5, .7 * z.max()), :2]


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
    south_track_approach(road)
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
            xy = upper_xy(xyz) if name.startswith("block/") else xyz[:, :2]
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
        pad = path.buffer(51.5)
        if (x, y) == (stadium.X, stadium.Y):
            # The south green apron overlaps the R06/R41 sidewalks if
            # treated as part of the level track. Pin just the red oval
            # and its bilinear neighbours, plus the stand and sprint side.
            red = path.buffer(SOUTH_OUTER, quad_segs=48)
            pad = stadium.PAD.buffer(2.8).union(red)
        ovals.append((pad, level(road, np.array([[x, y]]))[0]))
        paint(setback, path.buffer(64), 1)
    for outline in anchors.values():
        paint(setback, outline.buffer(3), 0)
    pads[setback > 0] = -1
    for oval, z in ovals:
        paint(pads, oval, z)
    # At the south track the residual bank must end on the walk, not
    # halfway across it. Preserve the red track's interpolation corners.
    # Every cell intersecting the red oval shares its datum. Do not
    # round a buffered polygon out by another half grid step.
    sh.prepare(red)
    j, i = np.nonzero(sh.contains_xy(red.buffer(STEP * 1.5), X0 + np.arange(NX) * STEP,
                                     Y0 + np.arange(NY)[:, None] * STEP))
    x, y = X0 + i * STEP, Y0 + j * STEP
    pin = sh.intersects(red, sh.box(x - STEP, y - STEP, x + STEP, y + STEP))
    running_nodes = j[pin], i[pin]
    paint(fixed, border.intersection(red.buffer(14)).buffer(0.6), 1)
    # The court fence at the south end almost touches the track curve.
    # Include all four interpolation corners, even at the stepped west edge.
    field = south_courts.PAD.buffer(STEP * np.sqrt(2))
    nodes = sh.contains_xy(field, X0 + np.arange(NX) * STEP, Y0 + np.arange(NY)[:, None] * STEP)
    pads[nodes] = level(road, np.array([[stadium.X, stadium.Y]]))[0]
    # Anchor both rows to the aisle opposite the first covered court. Ease
    # down around the bend before relaxing towards the bridge and road.
    tennis_z = level(road, np.array([[tennis.CENTRES[2], 436.3]]))[0]
    paint(pads, tennis.PAD, tennis_z)
    west, _, east, north = tennis.PAD.bounds
    for y in range(464, 485, STEP):
        for x in range(int(west) - 6, int(east) + 1, STEP):
            distance = np.hypot(max(west - x, 0), max(y - north, 0))
            if distance:
                pads[(y - Y0) // STEP, (x - X0) // STEP] = tennis_z - 0.055 * distance
    # Keep the four bridge-side courts on one plane, including every
    # interpolation corner. Anchor the stair toe independently to the road
    # field so the court cannot lift the entire bridge during relaxation.
    from bridges import northXY, north_foot

    court_z = level(road, np.array([northXY(basketball.CENTRES[1], basketball.MID)]))[0]
    # Select actual nodes: rounding a rotated outline first can miss the
    # outside corner of a bilinear interpolation cell.
    field = basketball.LEVEL.buffer(STEP * np.sqrt(2))
    nodes = sh.contains_xy(field, X0 + np.arange(NX) * STEP, Y0 + np.arange(NY)[:, None] * STEP)
    pads[nodes] = court_z
    toe = northXY(north_foot, 0)
    paint(pads, disk(*toe, 3), level(road, np.array([toe]))[0])
    # Balance the C6 court cut and fill across the sloping street frontage.
    ends = np.array([[volleyball.WEST, 246], [volleyball.EAST, 246]])
    court_z = level(road, ends).mean()
    paint(pads, volleyball.PAD, court_z)
    # Spread the transition across the sidewalk, leaving asphalt fixed.
    for x in range(-514, -439, STEP):
        j, i = (246 - Y0) // STEP, (x - X0) // STEP
        pads[j, i] = (road[j - 1, i] + court_z) / 2

    # Hotel recreation terrace meets the existing R12 pavement on its east.
    paint(pads, hotel.PAD, level(road, np.array([[-36, 780]]))[0])

    # A single planar support under each row avoids neighbouring
    # court masks overwriting the same interpolation corners. The mesh
    # counteracts this slope inside the sidelines. Keep whole centimetres
    # at the grid nodes so export rounding cannot reintroduce a tilt.
    for row in (*dorm_courts.ROWS, *dorm_courts.COURTYARDS):
        origin = round(float(np.mean(row.xs)) / STEP) * STEP
        base = round(float(level(road, np.array([[origin, row.y]]))[0]), 2)
        i = np.arange(np.floor((row.left - X0) / STEP), np.ceil((row.right - X0) / STEP) + 1, dtype=int)
        if row in dorm_courts.ROWS:
            south, north = min(gate.bounds[1] for gate, _ in row.gates), row.north
        elif row is dorm_courts.LANE:
            # Balance the playing surface between the two kerbs. The
            # court finish sits 5 cm higher than the pavement on the grid.
            kerbs = level(road, np.array([[origin, 392], [origin, 412]]))
            base = round(float(kerbs.mean()) - 0.05, 2)
            south, north = row.south, row.end
        else:
            walks = dorm_courts.walks(row)
            south, north = walks[0].bounds[1], walks[1].bounds[3]
        j = int((south - Y0) // STEP)
        k = int(np.ceil((north - Y0) / STEP))
        pads[j:k + 1, i] = base + (X0 + STEP * i - origin) * row.slope

    # The shorter C10 bays share a plane under the feet and runoffs.
    # Ease into the higher south walk and lower north walk one cell out.
    origin = round(float(np.mean(tables.XS)) / STEP) * STEP
    centre = round(float(level(road, np.array([[origin, tables.Y]]))[0]), 2)
    i = np.arange(np.floor((tables.LEFT - X0) / STEP), np.ceil((tables.RIGHT - X0) / STEP) + 1, dtype=int)
    j = int((tables.LOW - Y0) // STEP)
    k = int(np.ceil((tables.HIGH - Y0) / STEP))
    line_z = centre + (X0 + STEP * i - origin) * tables.GRADE
    pads[j:k + 1, i] = line_z
    pads[j - 1, i] = line_z + 0.09
    pads[k + 1, i] = line_z - 0.09

    # Carry the paths down to the lower steps. Keep C10's courtyard
    # paving (+0.152) below the first tread (+0.198) across its width.
    for name, index, row in dorm_courts.DOORS:
        lower = np.asarray(housing[name].south_steps[index])
        i = np.arange(np.floor((lower[:, 0].min() - X0) / STEP),
                      np.ceil((lower[:, 0].max() - X0) / STEP) + 1, dtype=int)
        datum = wings[name][index][1]
        pads[(476 - Y0) // STEP, i] = datum - (0.01 if row is dorm_courts.C9 else 0.07)
        pads[(478 - Y0) // STEP, i] = datum - 0.10
    # Limit the influence of level pads on lanes passing under eaves.
    cap = cv2.distanceTransform(1 - axes, cv2.DIST_L2, 5) * STEP * 0.17
    active = pads >= 0
    pads[active] = (road + (pads - road).clip(-cap, cap))[active]
    # The generic limit for building pads can otherwise tilt the
    # last two lanes. None of these nodes lies on a road axis.
    assert not axes[running_nodes].any()
    pads[running_nodes] = level(road, np.array([[stadium.X, stadium.Y]]))[0]
    seat_west_courts(pads, road)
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
    # The two terraces are less than a metre apart vertically. Interpolating
    # from the distant road alone made an artificial hollow in the short link.
    terrace = {e.key: thresholds[e.layer] + e.rise for e in entries}
    gym_z, pool_z = terrace["体育馆"], terrace["游泳场配楼"]
    for y in range(292, 325, STEP):
        for x in range(-220, -127, STEP):
            t = sports_garden.levels(x, y)
            pads[(y - Y0) // STEP, (x - X0) // STEP] = gym_z + t * (pool_z - gym_z)
    # The pool's northern extension hides the cut. Keep the tennis-side
    # walk level all the way to the three drain heads and the east stair.
    paint(pads, sh.box(-216, 392, -118, 396), tennis_z)
    paint(pads, sh.box(-126, 390, -118, 390.1), thresholds["entry/游泳场配楼"])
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
    seat_south_bridge(grid)
    seat_north_bridge(grid)
    # Eaves and arcades can project beyond a foundation or over the shore.
    # Keep the upper structure rigid even in those cells.
    metres = grid.astype("f") * 0.01
    floors = {}
    for name, m in meshes.items():
        if name.startswith("block/"):
            pts = np.asarray(m.v, "f")
            xy = upper_xy(pts)
            if len(xy):
                floors[name] = round(float(np.median(level(metres, xy))), 2)
    for e in entries:
        floors["block/" + e.key] = round(thresholds[e.layer] + e.rise, 2)
    floors.update(tower_levels)
    # Use a single datum for the long roof, tiers and arcade. The back wall
    # extends below this datum where the terrain falls away towards the road.
    thresholds[stadium.LAYER] = round(float(level(metres, np.array([[stadium.X, stadium.Y]]))[0]), 2)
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


def seat_walls(grid, vertices, faces):
    """Extend structural wall and pier feet only, leaving flat floors and openings alone."""
    # In these blocks the two low vertices of a tall vertical triangle
    # delimit a wall bottom. The other triangle has only one low vertex.
    # Do not regrade sills, floor plates or projecting gallery slabs.
    ids = faces[:, :3]
    z = vertices[:, 2][ids]
    foot = z <= .211
    ids = ids[(foot.sum(1) == 2) & (z.max(1) >= 3.2)]
    pairs = ids[vertices[ids, 2] <= .211].reshape(-1, 2)
    xy = vertices[pairs, :2]
    length = np.linalg.norm(xy[:, 1] - xy[:, 0], axis=1)
    # Ignore fine trim. Group by length to sample long facades between
    # the grade nodes without oversampling thousands of short piers.
    for lo, hi in ((.22, 2), (2, 10), (10, np.inf)):
        keep = (length >= lo) & (length < hi)
        if not keep.any():
            continue
        a, b = xy[keep].transpose(1, 0, 2)
        t = np.linspace(0, 1, int(np.ceil(length[keep].max() / .5)) + 1)[:, None]
        p = a + t[:, :, None] * (b - a)
        ground = level(grid, p.reshape(-1, 2)).reshape(len(t), -1)
        # The viewer linearly interpolates the two endpoints. Sink both
        # below the largest intervening hollow, even on a long unbroken wall.
        chord = ground[0] + t * (ground[-1] - ground[0])
        base = -.06 - (chord - ground).max(axis=0)
        np.minimum.at(vertices[:, 2], pairs[keep], base[:, None])


def conform(grid, name, vertices, faces):
    if name in ("block/A1", "block/A2", "block/A3", "block/第二冷站") or (
        name.startswith(("block/C", "block/D")) and name.endswith("宿舍")
    ):
        seat_walls(grid, vertices, faces)
        return vertices, faces
    if not name.startswith(
        ("street", "paths", "relief/", "site/", "shore/", "sport/", "gate/", "construction/", "planting/")
    ):
        return vertices, faces
    # Bisect long edges until the rendered surface follows the walking field.
    out = []
    for _ in range(32):
        tri = vertices[faces[:, :3], :2]
        edges = np.roll(tri, -1, axis=1)
        lengths = ((tri - edges) ** 2).sum(axis=2)
        size = lengths.max(axis=1)
        large = size > 3**2
        if name in ("street", "street/林带"):
            # The gym ramp and pool terrace cut sharp breaks into the planted banks.
            # Refine both the exposed base and the independently meshed turf.
            x, y = tri[:, 0].T
            bank = (x > -232) & (x < -142) & (y > 288) & (y < 395)
            bank |= (x >= -142) & (x < -120) & (y > 288) & (y < 326)
            ramp = (x > -132) & (x < -114) & (y > 240) & (y < 292)
            ramp |= (x > -130) & (x < -110) & (y > 350) & (y < 400)
            # Classroom entrance terraces and the narrow south track bank.
            bank |= (x > -105) & (x < -80) & (y > 125) & (y < 385)
            bank |= (x > -230) & (x < -144) & (y > -188) & (y < -39)
            large |= (bank | ramp) & (size > 0.18**2)
            # The full drop between the two terraces now fits under the
            # retaining slab. Allow one more subdivision scale at its edges.
            cut = (x > -232) & (x < -108) & (y > 380) & (y < 402)
            large |= cut & (size > 0.06**2)
        if name == "street/天桥桥头":
            large |= size > 2**2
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
        if name in ("street", "street/林带"):
            center = level(grid, tri.mean(axis=1))
            split |= np.abs(center - z.mean(axis=1)) > 0.009
        if name == "street/天桥桥头":
            # Adjacent faces must agree on *each edge* to avoid cracks in
            # the grey paving. Don't split a shared edge just because a
            # different edge of this triangle deviates from the terrain.
            x, y = ((tri + edges) * 0.5).transpose(2, 0, 1)
            east = (x > -175) & (x < -89) & (y > 468) & (y < 506)
            refine = np.where(
                east,
                lengths > 2**2,
                (lengths > 3**2) & ((errors > 0.009) | (lengths > 22**2)),
            )
            split = refine.any(axis=1)
            lengths = np.where(refine, lengths, 0)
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
