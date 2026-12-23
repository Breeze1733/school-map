"""Ground contact shade and offline geometry checks. Only shade ships with the map."""

from terrain import *
from grades import level
from bridgeheads import D4_WELL, GYM_TILES, WELLS, WALL_RUNS, TENNIS_WALK
import base64
import basketball
import gymnasium
import lecture_hall as lecture
from library import PORTICO, stair_slabs
from field_details import second_xy
from bridges import NORTH_DECK, SOUTH_DECK, SOUTH_EXIT, court_row, north_foot, northXY, southXY, south_exit_xy
from teaching import WELL, CENTER, BAY, NORTH, SOUTH
import sports_garden
import sports_terrace as terrace
import stadium
import swimming
import tennis
import volleyball
import west_courts
import dorm_courts
import c7_plaza as plaza
import table_tennis as tables
import court_details as fittings
import hotel_sports as hotel
import south_courts as south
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
fill(height, line(TENNIS_WALK, 7.2), 4)
fill(height, GYM_TILES, 4)
fill(height, disk(0, 0, 55.8, 90), 39)
fill(height, arc(0, 0, 55.6, 67, radians(97), radians(223)), 39)
fill(height, arc(0, 0, 55.7, 75.1, A - 0.458, A + 0.458), 21)
for j in range(6):
    fill(height, arc(0, 0, 55.72 + j * 0.68, 56.4 + j * 0.68, A - 0.458, A + 0.458), round(39 - j * 3.14))
for j in range(6):
    fill(height, axial(rect(75.1 + j * 0.65, 0, 0.65, 24)), round(20.6 - 2.92 * j))
for a, b, top in stair_slabs():
    fill(height, axial(rect(-(a + b) / 2, 0, b - a, 22)), round(top * 20))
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
def surface_triangles(tris, deck, flight=False, replace=False, threshold=None):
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
        z = (a[2] + U * u[2] + V * v[2])[mask]
        if threshold is not None:
            # A rigid entry spans several terrain cells. Convert at each
            # pixel rather than interpolating offsets from its four corners.
            terrain, datum = threshold
            rows, cols = np.nonzero(mask)
            sample = np.column_stack(((cols + I - N / 2) / scale, 135 + (N / 2 - J - rows) / scale))
            z += datum - level(terrain, sample)
        levels = np.rint(z * 20)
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
court_aprons = []
for path in ["web/region.gz", "web/campus.gz"]:
    with gzip.open(path, "rb") as fin:
        meta = json.loads(fin.read(int.from_bytes(fin.read(4), "little")))
        if "grade" in meta:
            grade = meta["grade"]
            entry_grid = (
                np.frombuffer(base64.b64decode(grade["cm"]), "<u2").reshape(grade["ny"], grade["nx"]) * 0.01
            )
        for name, n, f in meta["mesh"]:
            pts = np.frombuffer(fin.read(n * 12), "<f4").reshape((-1, 3))
            records = np.frombuffer(fin.read(f * 16), "<u4").reshape((-1, 4))
            face, tones = records[:, :3], records[:, 3]
            if name == lecture.LAYER:
                # Draw only the walking surfaces under the overhanging hall.
                entry = grade["lectureEntry"]
                mask = (face.min(axis=1) >= entry["start"]) & np.isin(
                    tones, [meta["colors"].index(c) for c in lecture.DECK]
                )
                tri = pts[face[mask]]
                up = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
                surface_triangles(tri[up], False, flight=True, replace=True, threshold=(entry_grid, entry["base"]))
            if name == tables.LAYER:
                # Walk the exported apron and bay triangles, including
                # the drain, without projecting tables onto the ground.
                surfaces = (tables.RUBBER, tables.AISLE, tables.WALK, fittings.RIM, fittings.GRATE, fittings.SLOT)
                tops = pts[face[np.isin(tones, [meta["colors"].index(c) for c in surfaces])]]
                tops[:, :, 2] += level(entry_grid, tops[:, :, :2].reshape(-1, 2)).reshape(-1, 3)
                surface_triangles(tops, False, replace=True, threshold=(entry_grid, 0))
            if name == dorm_courts.APRON:
                tops = pts[face[tones == meta["colors"].index(dorm_courts.STONE)]]
                tops[:, :, 2] += level(entry_grid, tops[:, :, :2].reshape(-1, 2)).reshape(-1, 3)
                surface_triangles(tops, False, replace=True, threshold=(entry_grid, 0))
                court_aprons.extend(sh.polygons(tops[:, :, :2]))
            if name in (dorm_courts.LAYER, dorm_courts.COURT):
                # Sample the same varying offsets as the renderer. Cover the
                # paint and apron seams, omitting the posts and binding.
                tri = pts[face]
                top = (tri[:, :, 2].min(1) > 0.13) & (tri[:, :, 2].max(1) < 0.27)
                if name == dorm_courts.COURT:
                    # The verge crosses the break between the road and
                    # court grades. Use the rendered triangle in world Z.
                    surface = tri[top]
                    surface[:, :, 2] += level(entry_grid, surface[:, :, :2].reshape(-1, 2)).reshape(-1, 3)
                    surface_triangles(surface, False, replace=True, threshold=(entry_grid, 0))
                else:
                    surface_triangles(tri[top], False, replace=True)
            if name == terrace.LAYER:
                colors = [meta["colors"].index(c) for c in (terrace.PAVE, terrace.TREAD, "dbd3c2", "ad9580")]
                steps = pts[face[np.isin(tones, colors)]]
                surfaces = steps[steps[:, :, 2].min(1) > 0]
                surface_triangles(
                    surfaces,
                    False,
                    flight=True,
                    replace=True,
                    threshold=(entry_grid, meta["grade"]["thresholds"][name]),
                )
            if name == sports_garden.LAYER:
                # Include the sloping approach to the gate, omitting curbs and trim.
                paving = [meta["colors"].index(c) for c in sports_garden.WALK_COLORS]
                tri = pts[face[np.isin(tones, paving)]]
                surface_triangles(tri[tri[:, :, 2].min(1) > 0], False, flight=True, replace=True)
            if name in ("entry/体育馆", "entry/游泳场配楼"):
                tri = pts[face]
                # Omit soffits, risers, the planted bank and the guardrails.
                allowed = [meta["colors"].index(c) for c in ("bdbab2", "b7b6b1", "c5c2b9")]
                upward = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
                tops = tri[np.isin(tones, allowed) & upward]
                surface_triangles(
                    tops, False, flight=True, replace=True, threshold=(entry_grid, grade["thresholds"][name])
                )
            # Use just the sloped kerbs. Paint, drains and roadside barriers
            # share the apron mesh and are not part of the walking surface.
            if name == "street/天桥坡口":
                surface_triangles(pts[face], False, replace=True)
            if name.startswith(("deck/", "relief/")):
                surface_triangles(
                    pts[face],
                    name.startswith("deck/"),
                    name in {"relief/音乐厅南阶", "relief/韵湖西岸台阶", "relief/A4 台地"},
                    # The gym end starts 20 cm above grade, below the
                    # generic 25 cm fallback. Use the deck surface directly.
                    replace=name in (SOUTH_DECK, SOUTH_EXIT),
                    threshold=(entry_grid, grade["thresholds"][name])
                    if name in (NORTH_DECK, SOUTH_DECK, SOUTH_EXIT)
                    else None,
                )
            if name == lecture.LAYER:
                # Use the ground plan for the obstruction buffer. Projecting
                # the cantilever would seal the open strip under the north edge.
                fill(walls, chain(22228, 22234), 0)
                continue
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
well_centres = court_centres + [p.centroid.coords[0] for p in (*WELLS, D4_WELL, *plaza.WELLS)]
for name, rows in meta["instances"].items():
    if name == "trees/shrub":
        continue
    for x, y, z, w, a, b in rows:
        if any(hypot(x - u, y - v) < 0.01 for u, v in well_centres):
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
# Preserve the forecourt up to the recessed east doors, without opening
# the support feet or the grass islands to through traffic.
fill(height, gymnasium.EAST.intersection(gymnasium.PAVING), round(20 * gymnasium.FLOOR))
fill(flights, gymnasium.EAST.difference(gymnasium.PLAN.buffer(0.4)), 1)
# The generic 2.5 m clearance around the annex reaches the centre of the
# covered pool walk. Stay west of its louvres and apply the posts below.
fill(flights, box(-151.5, 351, -147.3, 387.5), 1)
nav[(flights == 1) & (nav != 24)] = 0
# The shore path just beyond the apron is the unraised street surface.
fill(height, box(45.5, lecture.SHORE + 0.5, 53, 99), 0)
# Keep the rails, landing doors and side wall solid beneath the canopy.
fill(nav, box(lecture.WEST, lecture.BACK, lecture.LEFT + 0.1, lecture.FOOT), 255)
fill(nav, box(lecture.RIGHT - 0.1, lecture.BACK, lecture.EAST, 92.03), 255)
fill(nav, box(lecture.LEFT, lecture.BACK, lecture.RIGHT, lecture.BACK + 0.5), 255)
# Only the northwest stair has a raised walking surface here.
under = chain(63801, 63807).difference(chain(22228, 22234)).intersection(box(56, 87, 113, 93))
fill(nav, under.buffer(-0.55), 0)
fill(height, under, 0)
for edge in [D4_WELL, *WELLS, *(line(run, 0.49) for run in WALL_RUNS)]:
    fill(nav, edge, 255)
    fill(walls, edge, 0)
for bed in gymnasium.BEDS:
    fill(nav, bed, 255)
fill(nav, gymnasium.PLAN, 255)
cv2.line(nav, *px([(-120.13, 269.32), (-120.13, 283.31)]), 255)
fill(nav, box(-126.71, 266.8, -123, 282.8), 255)
for centre in court_centres:
    # Select cell centres inside the pit. Rounding its four corners first
    # can extend the blocked area by a full cell into the stair lane.
    pit = rect(*centre, 1.26, 1.26, -0.3454)
    i, j = np.rint(coord(*pit.centroid.coords[0])).astype(int)
    for u in range(i - 2, i + 3):
        for v in range(j - 2, j + 3):
            if pit.covers(Point((u - N / 2) / scale, 135 + (N / 2 - v) / scale)):
                nav[v, u] = 255
fill(height, basketball.strip(basketball.EAST, basketball.WEST, basketball.SOUTH, -3.15), round(20 * basketball.FLOOR))
for obstacle in basketball.obstacles():
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)
# Leave the raised landings open, excluding the atrium cutout and actual masonry.
fill(nav, WELL.buffer(0.34, join_style=2), 255)
for index in range(39427, 39436):
    fill(nav, shape(index).buffer(0.13, join_style=2), 255)
fill(nav, line(north_shore.offset_curve(0.78), 1.51), 255)
for y in (NORTH, SOUTH):
    for i in (-3, -2, -1, 1, 2, 3):
        fill(nav, rect(CENTER + i * BAY, y, 1.03, 1.88), 255)
# The annex upper landing turns west before joining the stair. Keep the
# divider, stair cheek and planted wedge closed despite the footprint mask.
cv2.line(nav, *px([(-119.15, 359.92), (-119.15, 376.25)]), 255)
cv2.line(nav, *px([(-120.93, 376.23), (-117.37, 376.23)]), 255)
fill(nav, box(-126.43, 384.5, -117.37, 388.24), 255)
fill(walls, box(-126.43, 384.25, -120.93, 388.24), 0)
fill(nav, box(-117.37, 358.085, -116.32, 374.25), 255)
fill(height, box(-116.32, 358.085, -112, 374.25), 3)
fill(nav, box(-126.45, 358.085, -120.93, 374.25), 255)
fill(nav, box(-126.45, 374.25, -123.2, 376.32), 255)
# Use the paved openings between the two hedgerows instead of broad
# canopy buffers. Keep the full planting strips and net feet impassable.
for row in dorm_courts.COURTYARDS:
    for surface in [row.pad, *dorm_courts.walks(row)]:
        fill(nav, surface, 0)
    # Round inward across the net. Rounding the post ends outward
    # would close a cell of C7's narrow aisle on either side.
    j = round(coord(0, row.y)[1])
    for net in row.nets():
        left, _, right, _ = net.bounds
        i = ceil(coord(left, row.y)[0])
        k = floor(coord(right, row.y)[0]) + 1
        nav[j, i:k] = 255
        walls[j, i:k] = 0
fill(nav, dorm_courts.SPUR, 0)
for bed in dorm_courts.beds():
    fill(nav, bed, 255)
    fill(walls, bed, 0)
for key, trees in meta["instances"].items():
    for x, y, *_ in trees:
        if dorm_courts.by_lane(x, y):
            pit = dorm_courts.well(x, y)
            fill(nav, pit, 255)
            fill(walls, pit, 0)

# Keep the three unoccupied bays open. The narrow gaps between a
# bench and its table are smaller than one navigation cell.
fill(nav, plaza.SITE, 0)
fill(height, plaza.SITE, round(20 * plaza.FLOOR))
for obstacle in plaza.WELLS + [sh.union_all(group).envelope for group in plaza.SETTINGS]:
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)

# Carry the link across the sidewalk between the two tree wells. Their
# canopy buffers otherwise close the last metre at the angled joint.
west, south_edge, east, north_edge = tables.LINK.bounds
mouth = box(west, south_edge, east + 2, north_edge).intersection(border).difference(drive.buffer(0.3))
fill(nav, tables.SITE.union(mouth), 0)
for x in tables.XS:
    for obstacle in (rect(x, tables.Y, tables.WIDTH, tables.LENGTH), rect(x, tables.Y, 1.86, 0.08)):
        fill(nav, obstacle, 255)
        fill(walls, obstacle, 0)

for apron in court_aprons:
    fill(nav, apron, 0)

# The C9 courtyard tree buffers overlap the short paved links. Use the
# actual planting gaps and close only the nets on the playing surfaces.
for row in dorm_courts.ROWS:
    for path in [row.pad, row.walk, *(gate for gate, _ in row.gates)]:
        fill(nav, path, 0)
    for net in row.nets():
        fill(nav, net, 255)
        fill(walls, net, 0)

# West Gate 3. Clear the generic crown buffer only on the paved routes.
for surface in (west_courts.PADS + west_courts.CROSSINGS + west_courts.WALKS
                + west_courts.RAMPS + west_courts.MOUTHS):
    fill(nav, surface, 0)
for surface in [*west_courts.PADS, *west_courts.CROSSINGS]:
    fill(height, surface, round(20 * west_courts.FLOOR))
for walk in west_courts.WALKS:
    fill(height, walk, 3)
for ramp in west_courts.RAMPS:
    a, b, c, d = ramp.bounds
    (i, j), (k, l) = px([(a, d), (c, b)])
    x = (np.arange(i, k + 1) - N / 2) / scale
    height[j:l + 1, i:k + 1] = np.rint(20 * west_courts.link_z(x, 0))
for obstacle in west_courts.obstacles():
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)

# The five C6 openings lead down to the dormitory path.
# Remove the broad crown buffer from the paved routes only. The
# eastern leg bends around the tree pit. Restore actual obstacles below.
for area in (volleyball.WALK, volleyball.SITE, *volleyball.THRESHOLDS):
    fill(nav, area, 0)
fill(height, volleyball.SITE, round(20 * volleyball.FLOOR))
fill(height, volleyball.WALK, round(20 * volleyball.WALK_Z))
for gate in volleyball.THRESHOLDS:
    fill(height, gate, 4)
    a, _, b, _ = gate.bounds
    fill(height, box(a, 262.5, b, volleyball.INNER), 3)
for obstacle in volleyball.obstacles():
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)

# Hotel terrace, shallow approach from the R12 pavement and pool recess.
fill(height, hotel.SITE, round(20 * hotel.FLOOR))
west, bottom, east, top = hotel.LINK.bounds
(i, j), (k, l) = px([(west, top), (east, bottom)])
x = (np.arange(i, k + 1) - N / 2) / scale
height[j:l + 1, i:k + 1] = np.rint(20 * hotel.link_height(x, 0))
fill(height, hotel.BASIN, round(20 * hotel.WATER))
fill(nav, hotel.BASIN, 98)
for obstacle in hotel.obstacles():
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)

# At the stand the raster represents the ground beneath the tiers. Project
# only the rear wall, piers and stairs as obstacles, not the entire roof.
fill(height, south.SITE, round(20 * south.FLOOR))
# Quantize the crossfall at cell centres. The unsigned height raster
# represents the adjacent plaza's small negative offset as zero.
west, bottom, east, top = south.PAD.bounds
i, j = px([(west, top)])[0]
k, l = px([(east + 2, bottom)])[0]
yy, xx = np.mgrid[j:l, i:k]
world_xy = np.stack([(xx - N / 2) / scale, 135 - (yy - N / 2) / scale], axis=-1)
u, v = np.moveaxis((world_xy - [stadium.X, stadium.Y]) @ south.ROTATION, -1, 0)
walk = (u >= 40.2) & (u < south.EDGE + 1) & (v >= 94.35) & (v <= south.GATES[-1][1])
height[yy[walk], xx[walk]] = np.rint(20 * south.walk_height(u[walk], v[walk])).clip(0)
for obstacle in south.obstacles():
    fill(nav, obstacle, 255)
    fill(walls, obstacle, 0)
fill(height, stadium.PAVING, round(stadium.APRON * 20))
for solid in [stadium.CORE, *stadium.PIERS]:
    fill(nav, solid, 255)
    fill(walls, solid, 0)
for side, foot, edge in stadium.FLIGHTS:
    fill(nav, stadium.strip(edge - 1.95, edge, side * foot, side * (foot - stadium.RUN)), 255)
for solid in sports_garden.SOLIDS:
    fill(nav, solid, 255)
    fill(walls, solid, 0)
fill(nav, sports_garden.LAWN, 255)
# Distinguish the basins from the walks under the three long roofs.
for step, z in swimming.GATE:
    fill(height, step, round(20 * z))
fill(height, swimming.DECK, round(20 * swimming.FLOOR))
for pool in swimming.BASINS:
    fill(nav, pool, 98)
    fill(height, pool, round(20 * swimming.WATER))
for a, b in swimming.FENCES:
    cv2.line(nav, *px([a, b]), 255)
fill(nav, swimming.STAND, 255)
fill(walls, swimming.STAND, 0)
for solid in swimming.obstacles():
    fill(nav, solid, 255)
# The upper fence has framed closed bays. Reserve the open side passage
# behind the annex, the covered walk and the eastern stair.
for x, y in (swimming.WEST_JOIN, (-126.55, 388.24)):
    cv2.line(nav, *px([(x, y), (x, terrace.EDGE)]), 255)
for a, b in ((388, 388.819), (390.998, terrace.EDGE)):
    cv2.line(nav, *px([(-146.39, a), (-146.39, b)]), 255)
for a, b in ((-216, terrace.LEFT), (terrace.RIGHT, terrace.EAST)):
    cv2.line(nav, *px([(a, terrace.EDGE), (b, terrace.EDGE)]), 255)
    cv2.line(walls, *px([(a, 393.29), (b, 393.29)]), 0)
fill(nav, box(-216, 393.39, -146.5, 395.54), 255)
for x in (terrace.LEFT, terrace.RIGHT):
    cv2.line(nav, *px([(x, 393.29), (x, terrace.END)]), 255)
for a, b in terrace.STREET_RUNS:
    cv2.line(nav, *px([(terrace.EAST, a), (terrace.EAST, b)]), 255)
    cv2.line(walls, *px([(terrace.EAST, a), (terrace.EAST, b)]), 0)
    fill(nav, box(terrace.EAST, a, -115.61, b), 255)
for x, y in terrace.COLUMNS:
    fill(nav, rect(x, y, 0.34, 0.34), 255)
    fill(walls, rect(x, y, 0.34, 0.34), 0)
# Trace the gaps in the court fences, not the horizontal canopy projection.
fill(height, box(tennis.WEST, tennis.ROWS[0][0], -118.86, tennis.ROWS[1][1]), round(20 * tennis.FLOOR))
for a, b in tennis.fence_lines():
    cv2.line(nav, *px([a, b]), 255)
fill(nav, tennis.NORTH_BED, 255)
for stand in tennis.TERRACES:
    fill(nav, stand, 255)
    fill(walls, stand, 0)
for lo, hi in tennis.ROWS:
    for x in tennis.CENTRES:
        cv2.line(nav, *px([(x - 6.385, (lo + hi) / 2), (x + 6.385, (lo + hi) / 2)]), 255)
for seat, _ in tennis.SHELTERS:
    fill(nav, seat, 255)
    fill(walls, seat, 0)
for x, y, _ in tennis.mast_sites():
    base = rect(x, y, fittings.FOOT, fittings.FOOT)
    fill(nav, base, 255)
    fill(walls, base, 0)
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
