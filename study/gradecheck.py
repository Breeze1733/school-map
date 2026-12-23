"""Check the delivered grade grid and the surfaces that use it, in metres."""

import base64
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.interpolate import RBFInterpolator

sys.path.insert(0, ".")
from grades import level, X0, Y0, NX, NY, STEP
from terrain import border, roads, slip, water, drive
from residence_site import CLEAR, ROUTE, PORTAL_Y, PAVING, DOOR, RETURNS, CENTRES, EDGES, SOUTH, NORTH
from entrances import entries, CURB
import bridges
import concert
import gymnasium
import lecture_hall as lecture
import sports_garden as garden
import sports_terrace as terrace
import stadium
import swimming
import tennis
import volleyball as volley
import west_courts as west
import badminton
import table_tennis as tables
import c7_plaza
import dorm_courts as dorm
import hotel_sports as hotel
import court_details as fittings
import south_courts as south
import basketball
from sheet import shape, points as sheet_points
import residence_slope as slope
import residence_fronts as fronts
import shapely as sh


def check_lecture_entry(v, faces, colors, data, grid):
    entry = data["lectureEntry"]
    tones = np.asarray(colors)[faces[:, 3]]
    tri = v[faces[:, :3]]
    added = faces[:, 0] >= entry["start"]
    assert np.array_equal(added, (faces[:, :3] >= entry["start"]).all(axis=1))
    up = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
    treads = tri[added & up & (tones == lecture.TREAD)]
    assert len(treads) == 2 * lecture.COUNT
    for i, pair in enumerate(treads.reshape(-1, 6, 3)):
        y = lecture.FOOT - i * lecture.RUN
        assert np.allclose(pair[:, 2], (i + 1) * lecture.RISE)
        assert np.allclose([pair[:, 1].min(), pair[:, 1].max()], [y - lecture.RUN, y])
        assert np.isclose(np.ptp(pair[:, 0]), lecture.RIGHT - lecture.LEFT)
    deck = tri[added & up & np.isin(tones, lecture.DECK)]
    assert np.min(deck[:, :, 2].ravel() + entry["base"] - level(grid, deck[:, :, :2].reshape(-1, 2))) > 0
    assert np.allclose(tri[added & up & (tones == lecture.LANDING), :, 2], lecture.TOP)
    lights = tri[added & (tones == lecture.LIGHT) & (tri[:, :, 0].max(axis=1) < lecture.EAST)]
    assert len(lights) == 16 * 12 and lights[:, :, 2].min() - lecture.TOP > 3.5
    # No lower shell, ribbon or mullion may cross the occupied stair volume.
    cavity = sh.box(43.35, 78.1, 54.55, 92.4)
    low = tri[~added & (tri[:, :, 2].min(axis=1) < 7.70)]
    assert not sh.intersects(sh.polygons(low[:, :, :2]), cavity).any()
    print("Lecture entrance: 21 level treads, upper landing, clear recess and 16 lights")
    # Compare both delivered wall plans with independent sheet chains.
    # Exclude the northwest stair where the entrance photo takes precedence.
    section = sh.box(56, 86, 112, 94)
    for ref, z in [(22234, 7.71), (63807, 16.65)]:
        caps = tri[~added & up & (tones == "975e4a") & np.isclose(tri[:, :, 2], z).all(axis=1)]
        shell = sh.union_all(sh.polygons(caps[:, :, :2]))
        actual = shell.boundary.intersection(section)
        expected = sh.LineString(sheet_points(ref)).intersection(section)
        error = sh.hausdorff_distance(actual, expected, densify=0.05)
        assert error < 0.001, (ref, error)
        print(f"Lecture hall north wall vs {ref}: {error:.6f} m")
    assert not sh.intersects(sh.polygons(low[:, :, :2]), sh.box(56, 88.55, 112.9, 92)).any()
    assert tri[added, :, 0].max() < 56
    # The renderer samples terrain at the wall endpoints only. A long
    # wall chord can bridge a depression even when both feet are buried.
    wall = tri[~added & (tones == lecture.PANEL)]
    bottom = wall[:, :, 2].min()
    edges = wall[(wall[:, :, 2] == bottom).sum(axis=1) == 2]
    feet = edges[edges[:, :, 2] == bottom].reshape(-1, 2, 3).astype(float)
    feet[:, :, 2] += level(grid, feet[:, :, :2].reshape(-1, 2)).reshape(-1, 2)
    samples = np.linspace(feet[:, 0], feet[:, 1], 201).reshape(-1, 3)
    assert np.max(samples[:, 2] - level(grid, samples[:, :2])) < -0.06


def check_lecture_hall(v, faces, colors):
    # The old free-standing slots missed the local wall plane on the curve.
    # Each pane must straddle its own drawing chord, including at both ends.
    from terrain import chain

    outline = chain(63801, 63807)
    tones = np.asarray(colors)[faces[:, 3]]
    ids = np.unique(faces[tones == lecture.SLIT, :3])
    slots = v[ids].reshape(-1, 8, 3)
    curved = slots[slots[:, :, 0].max(axis=1) < 78.76]
    vents = curved[curved[:, :, 2].max(axis=1) < 2.33]
    assert len(curved) == 10 and len(vents) == 8
    chords = list(outline.exterior.coords)
    for i, pane in enumerate(vents, 4):
        chord = sh.LineString(chords[i : i + 2])
        assert sh.distance(chord, sh.points(pane[:, :2])).max() < 0.05
    for pane in curved:
        pts = sh.points(pane[:, :2])
        assert sh.contains(outline, pts).sum() == 4
        assert sh.distance(outline.exterior, pts).max() < 0.05

    # Only the narrow stair screen should reach above the ribbon on the
    # east wing. Keep the horizontal rails off its opaque wall and louvres.
    ribbon = v[faces[tones == lecture.RIBBON, :3]]
    assert not ((ribbon[:, :, 0] > 84) & (ribbon[:, :, 1] < 53.84)).any()
    glass = v[faces[tones == lecture.GLASS, :3]]
    east = glass[glass[:, :, 0].min(axis=1) > 94]
    assert np.ptp(east[:, :, 2]) > 15.9
    blades = v[faces[tones == "a6b4b1", :3]]
    assert len(np.unique(blades[:, :, 2])) == 16 and blades[:, :, 1].max() < 53.842
    print("Lecture hall: 8 chord vents, 2 upper slots, east stair glass and 8 louvres")


# Independent building boundaries, including the courts. Test high roof
# equipment against the source, not the hull of the generated mesh.
LAB_PLANS = dict(zip(("block/B" + str(i) for i in range(3, 9)), (63797, 63838, 63798, 63839, 63799, 63840)))


def check_lab_roof(name, v):
    from terrain import chain

    if name == "block/B12":
        plan = chain(22268, 22270)
        parapet = 23.06
    else:
        plan = shape(LAB_PLANS[name])
        parapet = 22.14
    above = v[v[:, 2] > parapet + 0.001]
    offsets = sh.distance(sh.points(above[:, :2]), plan)
    worst = offsets.max(initial=0)
    assert worst < 0.002, (name, worst, above[offsets.argmax()])
    print(name, "vertices above parapet outside sheet", np.sum(offsets > 0.002))


def check_south_bridge(name, v, faces, meta, grid):
    from bridges import southXY, south_exit_xy, SOUTH_STATIONS
    from bridgeheads import GYM_TILES

    base = meta["grade"]["thresholds"][bridges.SOUTH_DECK]
    tones = np.asarray(meta["colors"])[faces[:, 3]]

    def triangles(*colors):
        return v[faces[np.isin(tones, colors), :3]]

    if name == "street/天桥桥头":
        # The tiled gym approach should replace the grey paving. Even a
        # tiny gap in height between overlapping patches can flicker.
        tile = triangles("d4cabc")[:, :, :2]
        plan = sh.union_all(sh.polygons(tile))
        mask = GYM_TILES.buffer(-0.04)
        assert mask.difference(plan).area < 0.002
        grey = triangles("c9c6bc")[:, :, :2]
        assert not sh.intersects(sh.polygons(grey), mask).any()
        err = level(grid, tile.reshape(-1, 2)).reshape(-1, 3).mean(1) - level(grid, tile.mean(1))
        assert abs(err).max() < 0.01
        print(f"Gym bridge entrance: separate tiles, peak centroid error {abs(err).max():.4f} m")
        return

    if name == bridges.SOUTH_EXIT:
        assert abs(level(grid, v[:, :2]) - base).max() < 0.002
        apron = triangles("c8c0b2")
        assert np.isclose(apron[:, :, 2].max(), 0.65) and np.isclose(apron[:, :, 2].min(), 0.188)
        stairs = triangles("c6beb1")
        assert len(stairs) == 6 and np.ptp(stairs[:, :, 2], axis=1).max() < 0.001
        assert np.allclose(np.unique(stairs[:, :, 2]), np.linspace(0.188, 0.65, 4)[1:])
        for u in (1, 2, 3):
            assert all(
                sh.intersects(sh.polygons(stairs[:, :, :2]), sh.Point(south_exit_xy(u, t))).any()
                for t in (4.2, 4.6, 5.1)
            )
        return

    if name == bridges.SOUTH_FRAME:
        # Two overlapping roof leaves at every frame. Verify their projecting
        # edges independently of the truss and seam battens beneath them.
        roof = triangles("315984", "345e8d").reshape(-1, 3)
        assert len(roof) == 30 * 2 * 3 * 6
        lips = np.array([[southXY(s, t) for t in (0.55, -0.32)] for s in SOUTH_STATIONS])
        dist = np.linalg.norm(lips[:, :, None] - roof[:, :2], axis=-1)
        assert dist.min(2).max() < 0.001
        z = roof[dist.argmin(2), 2]
        assert np.all((z[:, 0] - z[:, 1]) > 0.5)
        assert np.ptp(z[SOUTH_STATIONS >= 46], axis=0).max() < 0.001
        feet = triangles("9e9f99").reshape(-1, 3)
        for s in (17, 32, 48, 90, 106, 124.82):
            pier = feet[np.linalg.norm(feet[:, :2] - southXY(s, 0), axis=1) < 1.5]
            delta = pier[:, 2] + base - level(grid, pier[:, :2])
            assert delta.min() < -0.1 and delta.max() > 0.25
        print("South canopy: 31 overlapping roof sections and six embedded pier bases")
        return

    ramp = triangles("c5c3b9").reshape(-1, 3)
    edge = np.array([[southXY(s, t) for t in (-4, 4)] for s in SOUTH_STATIONS])
    dist = np.linalg.norm(edge[:, :, None] - ramp[:, :2], axis=-1)
    assert dist.min(2).max() < 0.001
    z = ramp[dist.argmin(2), 2]
    assert np.max(np.ptp(z, axis=1)) < 0.001
    assert np.allclose(z[SOUTH_STATIONS >= 46], 6.1)
    rise = np.diff(z, axis=0) / np.linalg.norm(np.diff(edge, axis=0), axis=2)
    assert rise.min() >= 0 and rise.max() < 0.07
    across = np.array([southXY(0, t) for t in np.linspace(-4, 4, 41)])
    assert abs(level(grid, across) + 0.2 - base - z[0, 0]).max() < 0.002
    print(f"South span: level, flush gym threshold, peak ramp edge grade {rise.max():.2%}")


def check_north_bridge(name, v, faces, meta, grid):
    from bridgeheads import TENNIS_WALK, WELLS

    colors = meta["colors"]
    datum = meta["grade"]["thresholds"][bridges.NORTH_DECK]
    if name == "street/天桥桥头":
        # Check the delivered pavement, including long chords across the
        # transition from level abutment to sloping ground.
        tri = v[faces[faces[:, 3] == colors.index("bcbab4"), :3], :2]
        # Preserve the shared float32 vertices of thin boundary triangles.
        # Snapping them independently to millimetres introduces false gaps.
        cover = sh.union_all(sh.polygons(tri))
        assert TENNIS_WALK.buffer(3.5, cap_style="flat").buffer(-0.01).difference(cover).area < 0.002
        err = abs(level(grid, tri.reshape(-1, 2)).reshape(-1, 3).mean(1) - level(grid, tri.mean(1)))
        assert err.max() < 0.01, err.max()
        trees = sh.points(
            [p[:2] for k, rows in meta["instances"].items() if k.startswith("trees/") for p in rows]
        )
        assert len(WELLS) == 6 and all(sh.contains(pit, trees).sum() == 1 for pit in WELLS)
        for lane in (-2, 0, 2):
            path = TENNIS_WALK.offset_curve(lane) if lane else TENNIS_WALK
            p = sh.get_coordinates(path.segmentize(0.25))
            slope = np.diff(level(grid, p)) / np.linalg.norm(np.diff(p, axis=0), axis=1)
            assert abs(slope).max() < 0.06
        print(f"North walk: six tree wells, peak paving centroid error {err.max():.4f} m")
        return

    if name == bridges.NORTH_GLASS:
        # All ridge panes sit on one plane and both eaves stay level.
        for color in ("d8e4e4", "c4d8df"):
            strips = v[faces[faces[:, 3] == colors.index(color), :3]]
            assert len(strips) == 72
            assert np.ptp(strips[:, :, 2].max(1)) < 0.001
            assert np.ptp(strips[:, :, 2].min(1)) < 0.001
        return

    # Each ramp cross section must be level even across the steep bank.
    ramp = v[faces[faces[:, 3] == colors.index("bcb7ae"), :3]]
    sections = np.array([[bridges.northXY(s, t) for t in (-4.2, 4.2)] for s in bridges.NORTH_STATIONS])
    assert len(ramp) == 2 * (len(sections) - 1)
    xyz = ramp.reshape(-1, 3)
    dist = np.linalg.norm(sections[:, :, None] - xyz[:, :2], axis=-1)
    assert dist.min(2).max() < 0.001
    z = xyz[dist.argmin(2), 2] + datum
    assert np.max(np.ptp(z, axis=1)) < 0.001
    assert np.allclose(z[bridges.NORTH_STATIONS >= 37.8], datum + 6.08)
    grade = np.diff(z, axis=0) / np.linalg.norm(np.diff(sections, axis=0), axis=2)
    assert grade.min() >= 0 and grade.max() < 0.10
    for station, h in ((bridges.north_start, z[0, 0]), (bridges.north_foot, datum + 0.2)):
        edge = np.array([bridges.northXY(station, t) for t in np.linspace(-4.2, 4.2, 43)])
        assert abs(level(grid, edge) + 0.2 - h).max() < 0.002
    print(f"North span: level deck, flush landings, peak ramp edge grade {grade.max():.2%}")


def check_south_courts(name, v, faces, colors, grid, datum):
    tri = v[faces[:, :3]]
    tones = np.asarray(colors)[faces[:, 3]]
    local = (tri[:, :, :2] - [stadium.X, stadium.Y]) @ south.ROTATION
    # A zero-width fence plane can span the gate even with no vertices
    # inside it. Test the projections of the low geometry in court axes.
    low = (tri[:, :, 2].min(1) < 2.5) & (tri[:, :, 2].max(1) > south.FLOOR + 0.03)
    lo, hi = local[low].min(1), local[low].max(1)
    for a, b in south.GATES:
        hit = ((hi > [39, a + 0.35]) & (lo < [41, b - 0.55])).all(1)
        assert not hit.any(), (name, a)
    if name == south.WIRE:
        assert np.ptp(local[:, :, 0]) > 88 and np.ptp(local[:, :, 1]) > 92
        return

    centres = local.mean(1)
    for x, y in south.CENTRES:
        for side in (-1, 1):
            near = (abs(centres - [x, y + side * 12.425]) < [1, 0.6]).all(1)
            if name == south.GLASS:
                assert near.sum() == 2 and np.ptp(tri[near, :, 2]) > 0.94
            elif name == south.NETS:
                assert near.any() and np.ptp(tri[near, :, 2]) > 0.4
            else:
                rim = tri[near & (tones == basketball.ORANGE)].reshape(-1, 3)
                top = (rim[:, 2] + level(grid, rim[:, :2])).max()
                assert abs(top - datum - south.FLOOR - 3.05) < 0.005, (x, y, side)
    if name != south.LAYER:
        return

    # Verify the playing masks, key paint and lines together against the
    # drawing. Check every interpolation node inside and around the slab.
    flat = np.isclose(tri[:, :, 2], south.FLOOR).all(1)
    playing = np.isin(tones, [south.GREEN, south.RED, basketball.WHITE]) & flat
    courts = sh.union_all(sh.polygons(tri[playing, :, :2]))
    areas = sh.area(sh.get_parts(courts))
    assert len(areas) == 12 and np.allclose(areas, 420, atol=0.01), areas
    ends = sh.points([p for row in south.ROWS for i in row for p in sheet_points(i)])
    error = sh.distance(ends, courts.boundary).max()
    assert error < 0.18, error
    channels = np.isin(tones, [fittings.RIM, fittings.GRATE, fittings.SLOT])
    ground = playing | channels | (tones == south.APRON)
    assert flat[ground].all()
    patches = sh.polygons(tri[ground, :, :2])
    paved = sh.union_all(patches)
    assert sh.area(patches).sum() - paved.area < 0.025
    assert paved.symmetric_difference(shape(46308)).area < 0.025
    nodes = sh.contains_xy(south.PAD, X0 + np.arange(NX) * STEP, Y0 + np.arange(NY)[:, None] * STEP)
    assert abs(grid[nodes] - datum).max() < 0.001
    assert abs(level(grid, v[:, :2]) - datum).max() < 0.001

    # The five-metre east walk has a level gate lip and falls to plaza
    # height. Check the actual exported triangles and both end elevations.
    walk = tri[tones == south.PAVING]
    run = local[tones == south.PAVING, :, 0]
    assert abs(walk[:, :, 2] - south.walk_height(run, None)).max() < 0.0001
    assert np.allclose([walk[:, :, 2].min(), walk[:, :, 2].max()], [-0.058, 0.20])
    assert sh.union_all(sh.polygons(walk[:, :, :2])).symmetric_difference(south.world(south.WALK)).area < 0.01
    crossfall = np.ptp(walk[:, :, 2]) / (south.EDGE - south.LANDING)
    assert crossfall < 0.06

    # Float32 export introduces sub-millimetre seams along the rotated
    # grate rails. Require all five runs to meet and follow the sheet.
    grilles = sh.union_all(sh.polygons(tri[channels, :, :2]))
    assert grilles.buffer(0.001).geom_type == "Polygon"
    ends = sh.points([p for i in range(46519, 46531) for p in sheet_points(i)])
    assert sh.distance(ends, grilles.boundary).max() < 0.08
    feet = sh.union_all(sh.polygons(tri[flat & (tones == fittings.PLINTH), :, :2]))
    assert len(sh.get_parts(feet)) == 30 and feet.disjoint(grilles) and feet.disjoint(courts)
    print(f"South courts: 12 level courts, 24 rims, five linked grilles, centre-line end error {error:.3f} m, walk crossfall {crossfall:.2%}")


def check_basketball(name, v, faces, colors, grid):
    tri = v[faces[:, :3]]
    # Look for both solid objects and zero-thickness wire planes across
    # the entries. Transform the actual vertices back to bridge stations.
    origin = bridges.northXY(145, 0)
    axes = np.subtract([bridges.northXY(146, 0), bridges.northXY(145, 1)], origin)
    local = (tri[:, :, :2] - origin) @ np.linalg.inv(axes) + [145, 0]
    low = (tri[:, :, 2].min(1) < 2.5) & (tri[:, :, 2].max(1) > 0.25)
    lower, upper = local[low].min(1), local[low].max(1)
    for s in basketball.GATES:
        hit = ((upper > [s - 1, -11]) & (lower < [s + 1, -5])).all(1)
        assert not hit.any(), (name, s)
    if name == basketball.WIRE:
        assert np.ptp(local[:, :, 1]) > 40 and np.ptp(local[:, :, 0]) > 26
        return

    # Check each end independently, including the physical height of the
    # rim over the finished floor, after adding terrain to both.
    tones = np.asarray(colors)[faces[:, 3]]
    for s in basketball.CENTRES:
        for side in (-1, 1):
            t = basketball.MID + side * 12.425
            near = (abs(local.mean(1) - [s, t]) < [1, 0.6]).all(1)
            if name == basketball.GLASS:
                assert near.sum() == 2 and np.ptp(tri[near, :, 2]) > 0.94
            elif name == basketball.NETS:
                assert near.any() and np.ptp(tri[near, :, 2]) > 0.4
            else:
                rim = tri[near & (tones == basketball.ORANGE)].reshape(-1, 3)
                ground = level(grid, np.array([bridges.northXY(s, t)]))[0] + basketball.FLOOR
                top = (rim[:, 2] + level(grid, rim[:, :2])).max()
                assert abs(top - ground - 3.05) < 0.005, (s, t, top, ground)
    if name != basketball.LAYER:
        return

    # White markings are part of the playing surface. No grass gaps,
    # sloped courts or buried slabs beneath the paint. Allow for rounding
    # of the rotated edges when exporting positions as float32.
    flat = np.isclose(tri[:, :, 2], basketball.FLOOR).all(1)
    playing = flat & np.isin(tones, [basketball.GREEN, basketball.WHITE])
    courts = sh.get_parts(sh.union_all(sh.polygons(tri[playing, :, :2])))
    assert len(courts) == 4 and np.allclose(sh.area(courts), 420, atol=0.01)
    floor = tri[playing | (flat & (tones == basketball.RED))]
    patches = sh.polygons(floor[:, :, :2])
    cover = sh.union_all(patches)
    assert cover.symmetric_difference(basketball.SITE).area < 0.015
    assert sh.area(patches).sum() - cover.area < 0.015
    xy = tri[playing, :, :2].reshape(-1, 2)
    ij = np.floor((xy - [X0, Y0]) / STEP).astype(int)
    j, i = np.where(sh.contains_xy(basketball.LEVEL, X0 + np.arange(NX) * STEP, Y0 + np.arange(NY)[:, None] * STEP))
    levels = [grid[j, i]]
    for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)):
        levels.append(grid[ij[:, 1] + y, ij[:, 0] + x])
    assert np.ptp(np.concatenate(levels)) < 0.001
    worst = 0
    for s in basketball.GATES:
        for lane in (-0.5, 0, 0.5):
            path = [bridges.northXY(s + lane, t) for t in np.arange(-14, 0, 0.125)]
            worst = max(worst, abs(np.diff(level(grid, np.array(path)))).max() / 0.125)
    assert worst < 0.08, worst
    print(f"Basketball: four level courts, eight rim heights, peak entrance grade {worst:.2%}")


def check_plaza(v, faces, meta, grid):
    tones = np.asarray(meta["colors"])[faces[:, 3]]
    tri = v[faces[:, :3]].astype(float)
    xy = tri[:, :, :2]
    floor = np.isin(tones, [c7_plaza.WALK, c7_plaza.BANDS, c7_plaza.PAVERS, c7_plaza.TRIM])
    assert np.allclose(tri[floor, :, 2], c7_plaza.FLOOR)
    pieces = sh.polygons(xy[floor])
    paved = sh.union_all(pieces)
    assert paved.symmetric_difference(c7_plaza.SITE.difference(sh.union_all(c7_plaza.WELLS))).area < 0.005
    assert sh.area(pieces).sum() - paved.area < 0.001
    assert len(sh.get_parts(sh.union_all(sh.polygons(xy[tones == c7_plaza.PAVERS])))) == 12
    tri[:, :, 2] += level(grid, xy.reshape(-1, 2)).reshape(-1, 3)
    a, b, c = tri[floor].transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    assert np.all(normal[:, 2] > 0)
    peak = (np.linalg.norm(normal[:, :2], axis=1) / normal[:, 2]).max()
    assert peak < 0.08, peak

    trees = np.array([row[:3] for key, rows in meta["instances"].items()
                      if key.startswith("trees/") for row in rows])
    bases = trees[sh.contains_xy(c7_plaza.SITE, *trees[:, :2].T)]
    soil = sh.union_all(sh.polygons(xy[tones == "746348"]))
    assert len(bases) == len(c7_plaza.WELLS) == len(sh.get_parts(soil)) == 24
    for well in c7_plaza.WELLS:
        tree = bases[sh.contains_xy(well, *bases[:, :2].T)]
        assert len(tree) == 1 and sh.contains_xy(soil, *tree[0, :2])
        assert np.allclose(tree[0], [*well.centroid.coords[0], c7_plaza.SOIL], atol=0.001, rtol=0)

    # Evaluate level tops in world space, pedestal bottoms in local space.
    assert len(c7_plaza.SETTINGS) == 9
    centres = xy.mean(axis=1)
    for group in c7_plaza.SETTINGS:
        for i, footprint in enumerate(group):
            inside = sh.contains_xy(footprint, *centres.T)
            top = inside & (tones == c7_plaza.INLAY if i == 0 else np.isin(tones, [c7_plaza.SLAT, "b4774d"]))
            z = level(grid, np.array(footprint.centroid.coords))[0] + c7_plaza.FLOOR + (0.76 if i == 0 else 0.45)
            caps = tri[top, :, 2].min(axis=1) > z - 0.025
            assert caps.sum() == (2 if i == 0 else 8)
            assert np.allclose(tri[top, :, 2][caps], z, atol=0.0001)
            feet = v[faces[inside & (tones == "a2998b"), :3]]
            assert np.isclose(feet[:, :, 2], c7_plaza.FLOOR).all(axis=1).sum() == 4
    print(f"C7 plaza: 12 bays, 24 planted wells, 27 level tops, 54 supports, peak grade {peak:.2%}")


def check_tables(name, v, faces, colors, grid):
    tri = v[faces[:, :3]].astype(float)
    xy = tri[:, :, :2]
    tri[:, :, 2] += level(grid, xy.reshape(-1, 2)).reshape(-1, 3)
    tones = np.asarray(colors)[faces[:, 3]]

    if name == tables.NET:
        assert len(tri) == 12
        for x in tables.XS:
            cloth = tri[abs(xy[:, 0, 0] - x) < 1].reshape(-1, 3)
            z = level(grid, np.array([[x, tables.Y]]))[0] + tables.TOP
            assert len(cloth) == 6 and np.ptp(cloth[:, 1]) == 0
            assert abs(np.ptp(cloth[:, 0]) - 1.772) < 0.001
            assert np.allclose(np.sort(cloth[:, 2]), np.repeat([z + 0.008, z + 0.1395], 3), atol=0.001)
        return

    drains = np.isin(tones, [fittings.RIM, fittings.GRATE, fittings.SLOT])
    floor = drains | np.isin(tones, [tables.WALK, tables.RUBBER, tables.AISLE])
    pieces = sh.polygons(xy[floor])
    site = sh.union_all(pieces)
    assert site.symmetric_difference(tables.SITE).area < 0.004
    assert sh.area(pieces).sum() - site.area < 0.001
    assert sh.union_all(sh.polygons(xy[drains])).symmetric_difference(tables.DRAIN).area < 0.001
    bays = sh.get_parts(sh.union_all(sh.polygons(xy[tones == tables.RUBBER])))
    assert len(bays) == 6 and np.allclose(sh.area(bays), 2.7 * (7.1 - 0.22), atol=0.001)
    # Check both ties against the adjacent models, independently from
    # the internal heights. No lip at the road or the badminton apron.
    walk = v[faces[tones == tables.WALK, :3]].reshape(-1, 3)
    west = walk[abs(walk[:, 0] - dorm.C9.right) < 0.001]
    assert len(west) and np.allclose(west[:, 2], np.interp(west[:, 1], [dorm.C9.end, dorm.C9.north], [0.2, 0.155]))
    # The link flares into an oblique sidewalk. Only the shared edge
    # reaches sidewalk height, not the two side returns.
    edge = walk[sh.distance(sh.points(walk[:, :2]), border) < 0.001]
    assert len(edge) and np.allclose(edge[:, 2], 0.13, atol=0.001)
    assert np.allclose([edge[:, 1].min(), edge[:, 1].max()], tables.LINK.bounds[1::2], atol=0.001)
    a, b, c = tri[floor].transpose(1, 0, 2)
    normals = np.cross(b - a, c - a)
    slopes = np.linalg.norm(normals[:, :2], axis=1) / abs(normals[:, 2])
    x, y = xy[floor].mean(axis=1).T
    north = (y > tables.HIGH) & (x > tables.LEFT) & (x < tables.RIGHT)
    assert slopes[north].max() < 0.07, slopes[north].max()
    assert slopes.max() < 0.08, slopes.max()

    # Check the delivered paint and the actual plate contact surfaces
    # against each playing bay, independently of the support grid slope.
    spans = []
    for i in range(57360, 57396, 6):
        x, y = np.mean(sheet_points(i), axis=0)
        near = abs(xy[:, :, 0].mean(1) - x) < 1.4
        bay = tri[near & (tones == tables.RUBBER)]
        datum = bay[:, :, 2].mean()
        spans.append(np.ptp(bay[:, :, 2]))
        local = tri[:, :, 2] - datum
        plates = near & (tones == tables.STEEL) & (local.max(1) < 0.01)
        assert plates.sum() == 8 and abs(local[plates]).max() < 0.001
        paint = (tones == tables.WHITE) & (local.max(1) < 0.761)
        top = near & (paint | (tones == tables.BLUE))
        assert abs(local[top] - 0.76).max() < 0.001
        panels = sh.polygons(xy[top])
        face = sh.union_all(panels)
        assert np.allclose(face.bounds, [x - 0.7625, y - 1.37, x + 0.7625, y + 1.37], rtol=0, atol=0.001)
        assert abs(face.area - 1.525 * 2.74) < 0.001
        assert sh.area(panels).sum() - face.area < 0.0001
        binding = tri[near & (tones == tables.WHITE) & (local.min(1) > 0.91)]
        assert abs(np.ptp(binding[:, :, 0]) - 1.796) < 0.001
        assert abs(binding[:, :, 2] - datum - 0.9125).max() < 0.001
    assert max(spans) < 0.001
    print(f"C10 tables: 6 level bays, 24 feet, 6 bindings, peak paving grade {slopes.max():.2%}, "
          f"north walk {slopes[north].max():.2%}")


def check_dorm_courts(name, v, faces, colors, grid):
    north = name in (dorm.LAYER, dorm.WIRE)
    rows = dorm.ROWS if north else dorm.COURTYARDS
    count, label = (10, "C9/C11") if north else (19, "C7–C9")
    tri = v[faces[:, :3]].astype(float)
    xy = tri[:, :, :2]
    local = tri[:, :, 2].copy()
    tri[:, :, 2] += level(grid, xy.reshape(-1, 2)).reshape(-1, 3)
    tones = np.asarray(colors)[faces[:, 3]]
    if name in (dorm.WIRE, dorm.MESH):
        for row in rows:
            for x in row.xs:
                cloth = tri[(abs(xy[:, 0, 0] - x) < 3.2) & (abs(xy[:, 0, 1] - row.y) < 0.01)].reshape(-1, 3)
                datum = level(grid, np.array([[x, row.y]]))[0] + badminton.FLOOR
                assert abs(np.ptp(cloth[:, 0]) - 6.2) < 0.001
                assert abs(cloth[:, 2].max() - datum - 1.55) < 0.001
                mid = cloth[abs(cloth[:, 0] - x) < 0.001, 2]
                assert abs(mid.max() - datum - 1.524) < 0.001
        return

    paint = (tones == badminton.WHITE) & (local.max(1) < 0.27)
    play = paint | (tones == badminton.BLUE)
    drains = np.isin(tones, [fittings.GRATE, fittings.SLOT, fittings.RIM])
    field = play | drains | (tones == badminton.RED)
    paved = field | np.isin(tones, [dorm.WALK, dorm.LINK, dorm.BRICK])
    parts = sh.polygons(xy[paved])
    surface = sh.union_all(parts)
    if north:
        plan = sh.union_all([p for r in rows for p in [r.pad, r.walk, *(g for g, _ in r.gates)]])
    else:
        plan = sh.union_all([dorm.SPUR, *(p for r in rows for p in [r.pad, *dorm.walks(r)])])
        for bed in dorm.beds():
            assert bed.disjoint(surface)
    assert surface.symmetric_difference(plan).area < 0.01
    assert sh.area(parts).sum() - surface.area < 0.001
    assert len(sh.get_parts(sh.union_all(sh.polygons(xy[drains])))) == len(rows)
    courts = sh.union_all(sh.polygons(xy[play]))
    assert len(sh.get_parts(courts)) == count
    assert np.allclose(sh.area(sh.get_parts(courts)), 13.4 * 6.1, atol=0.001)
    # Use sheet endpoints independently from the nominal court dimensions.
    ends = sh.points([p for row in rows for i in row.axes for j in (i + 2, i + 7) for p in sheet_points(j)])
    error = sh.distance(ends, courts.boundary).max()
    assert error < 0.09, error
    spans = []
    for row in rows:
        for x in row.xs:
            on_court = play & (abs(xy[:, :, 0].mean(1) - x) < 3.1) & (abs(xy[:, 0, 1] - row.y) < 7)
            spans.append(np.ptp(tri[on_court, :, 2]))
    assert max(spans) < 0.001, spans
    # Include both the terrain and the mesh correction at the sloping
    # joints. Check even the narrow triangles around each approach.
    tops = tri[paved]
    normals = np.cross(tops[:, 1] - tops[:, 0], tops[:, 2] - tops[:, 0])
    grades = np.linalg.norm(normals[:, :2], axis=1) / np.abs(normals[:, 2])
    # The court-to-kerb links cross the two road grades. Check their
    # slope and clearance separately from the flatter courtyard walks.
    links = (tones[paved] == dorm.WALK) & (abs(tops[:, 0, 1] - dorm.LANE.y) < 10)
    assert grades[~links].max() < 0.10, grades[~links].max()
    if not north:
        assert links.sum() == 28 and grades[links].max() < 0.115, grades[links]
        for t in np.linspace(0, 1, 21):
            edge = tops[links] * t + np.roll(tops[links], 1, axis=1) * (1 - t)
            samples = edge.reshape(-1, 3)
            assert (samples[:, 2] - level(grid, samples[:, :2])).min() > 0
    print(f"{label}: {count} courts, peak relief %.5f m, plan error %.3f m, peak grade %.3f" %
          (max(spans), error, grades.max()))


def check_west_courts(name, v, faces, colors, grid):
    tri = v[faces[:, :3]]
    xy, z = tri[:, :, :2], tri[:, :, 2]
    if name == west.WIRE:
        for x in west.COLUMNS:
            for y in west.ROWS:
                panel = v[np.isclose(v[:, 0], x) & (abs(v[:, 1] - y) < 3.2)]
                assert np.isclose(np.ptp(panel[:, 1]), 6.2)
                top = panel[np.isclose(panel[:, 1], y), 2].max()
                assert np.isclose(top - west.FLOOR, 1.524)
                assert np.isclose(panel[:, 2].max() - top, 0.026)
        return

    # Count the actual paint and underfoot surfaces once. Reject a solid
    # underlay below the lines or cracks left between adjacent rows.
    tones = np.asarray(colors)[faces[:, 3]]
    paint = (tones == west.WHITE) & np.isclose(z, west.FLOOR).all(1)
    playing = paint | (tones == west.BLUE)
    drains = np.isin(tones, [fittings.GRATE, fittings.SLOT, fittings.RIM])
    flat = playing | drains | (tones == west.RED)
    assert np.allclose(z[flat], west.FLOOR)
    pieces = sh.polygons(xy[flat])
    surface = sh.union_all(pieces)
    assert sh.area(pieces).sum() - surface.area < 0.001
    assert surface.symmetric_difference(sh.union_all(west.PADS)).area < 0.01
    courts = sh.get_parts(sh.union_all(sh.polygons(xy[playing])))
    assert len(courts) == 6 and np.allclose(sh.area(courts), 13.4 * 6.1, atol=0.001)
    assert len(sh.get_parts(sh.union_all(sh.polygons(xy[drains])))) == 4
    lines = sh.union_all(sh.polygons(xy[paint]))
    for x in west.COLUMNS:
        for y in west.ROWS:
            for s in (-1, 1):
                for d in (1.98, 5.94):
                    assert lines.covers(sh.LineString([(x + s * d, y - 3), (x + s * d, y + 3)]))
                assert lines.covers(sh.LineString([(x - 6.69, y + s * 2.59), (x + 6.69, y + s * 2.59)]))

    # Test every interpolation cell, including those between paint vertices.
    for x in west.COLUMNS:
        nodes = np.stack(np.meshgrid(np.arange(x - 8, x + 9, 2), np.arange(390, 415, 2)), axis=-1)
        assert np.ptp(level(grid, nodes.reshape(-1, 2))) < 0.001
    routes = sh.union_all([*west.RAMPS, *west.CROSSINGS, *west.WALKS])
    links = np.isin(tones, [west.PATH, west.LINK])
    assert sh.union_all(sh.polygons(xy[links])).symmetric_difference(routes).area < 0.01
    # Use the delivered elevations to include both the site slope and
    # the transition from the street curb to the court surface.
    paved = tri[links].copy().astype(float)
    paved[:, :, 2] += level(grid, paved[:, :, :2].reshape(-1, 2)).reshape(-1, 3)
    normals = np.cross(paved[:, 1] - paved[:, 0], paved[:, 2] - paved[:, 0])
    grades = np.linalg.norm(normals[:, :2], axis=1) / np.abs(normals[:, 2])
    assert grades.max() < 0.09, grades.max()
    # Check the height of each shared seam, not just the plan footprint.
    for side in (-1, 1):
        for offset, height in ((2, west.FLOOR), (18, west.FLOOR), (22, 0.13)):
            seam = np.isclose(xy[links, :, 0], west.MID + side * offset)
            assert seam.any() and np.allclose(z[links][seam], height, atol=0.001)
    print("West Gate 3: 6 level courts and nets, 4 drains, peak path grade", round(grades.max(), 3))


def check_volleyball(name, v, faces, colors, grid):
    tri = v[faces[:, :3]]
    xy, z = tri[:, :, :2], tri[:, :, 2]
    tones = np.asarray(colors)[faces[:, 3]]
    # Project the full triangles including the vertical mesh across each
    # approach. A fence can span a gate without a vertex in the opening.
    low = (z.min(1) < 2.5) & (z.max(1) > 0.24)
    lower, upper = xy[low].min(1), xy[low].max(1)
    for a, b in volley.GATES:
        hit = ((upper > [a + 0.1, 260]) & (lower < [b - 0.1, 264])).all(1)
        assert not hit.any(), (name, a)
    if name == volley.WIRE:
        cloth = tri[tones == "7194ad"]
        for x, y in volley.CENTRES:
            panel = cloth[np.isclose(cloth[:, 0, 0], x)].reshape(-1, 3)
            assert np.isclose(np.ptp(panel[:, 1]), 9.9)
            assert np.isclose(panel[:, 2].max() - volley.FLOOR, 2.45)
            assert np.isclose(panel[np.isclose(panel[:, 1], y), 2].max() - volley.FLOOR, 2.43)
        return

    nodes = np.stack(np.meshgrid(np.arange(-514, -439, 2), np.arange(248, 263, 2)), axis=-1)
    relief = np.ptp(level(grid, nodes.reshape(-1, 2)))
    assert relief < 0.001, relief
    # The shoulder should absorb the change over two full cells, without
    # concentrating the drop at the kerb or moving the road centreline.
    shoulder = np.stack(np.meshgrid(np.arange(-514, -439, 2), [244, 246, 248]), axis=-1)
    samples = level(grid, shoulder.reshape(-1, 2)).reshape(3, -1)
    crossfall = np.abs(np.diff(samples, axis=0)).max() / STEP
    assert crossfall < 0.07, crossfall
    assert np.abs(np.diff(samples, n=2, axis=0)).max() < 0.021
    flat = np.isclose(z, volley.FLOOR).all(1)
    paint = (tones == volley.WHITE) & flat
    play = paint | (tones == volley.GREEN)
    surface = play | (tones == volley.RED)
    assert flat[surface].all()
    pieces = sh.polygons(xy[surface])
    slab = sh.union_all(pieces)
    assert sh.area(pieces).sum() - slab.area < 0.001
    assert slab.symmetric_difference(volley.SITE).area < 0.005
    courts = sh.union_all(sh.polygons(xy[play]))
    assert len(sh.get_parts(courts)) == 3
    ends = sh.points([p for i in (57949, 57950, 57926, 57927, 57932, 57933) for p in sheet_points(i)])
    error = sh.distance(ends, courts.boundary).max()
    assert error < 0.09, error
    stripes = sh.union_all(sh.polygons(xy[paint]))
    for x, y in volley.CENTRES:
        for dx in (-3, 0, 3):
            assert stripes.covers(sh.LineString([(x + dx, y - 4.49), (x + dx, y + 4.49)]))
    seats = sh.union_all(sh.polygons(xy[(tones == "b98159") & np.isclose(z, volley.FLOOR + 0.449).all(1)]))
    for bench in volley.BENCHES:
        assert seats.intersection(bench).area > bench.area * 0.48
    walk = sh.union_all(sh.polygons(xy[(tones == volley.PAVING) & (z.min(1) > 0.12)]))
    assert walk.symmetric_difference(volley.WALK).area < 0.01
    ramps = tri[tones == volley.SILL].reshape(-1, 3)
    heights = np.interp(ramps[:, 1], [volley.NORTH, volley.INNER], [volley.FLOOR, volley.WALK_Z])
    assert np.allclose(ramps[:, 2], heights)
    links = sh.union_all(sh.polygons(xy[tones == volley.SILL]))
    assert links.symmetric_difference(sh.union_all(volley.THRESHOLDS)).area < 0.01
    print("C6 volleyball: 3 level courts, 5 openings, 6 benches, sideline difference",
          round(error, 3), "m, peak shoulder grade", round(crossfall, 3))


def check_hotel(name, v, faces, colors, grid):
    tri = v[faces[:, :3]]
    tones = np.asarray(colors)[faces[:, 3]]
    if name == hotel.PALMS:
        trunks = tri[tones == "756455"].reshape(-1, 3)
        for well in hotel.WELLS:
            foot = trunks[sh.contains_xy(well, trunks[:, 0], trunks[:, 1])]
            assert 1.2 < foot[:, 2].min() < 1.42 and foot[:, 2].max() > 4
        return

    # Include vertical screens, whose projected area is zero.
    low = (tri[:, :, 2].min(1) < 2.5) & (tri[:, :, 2].max(1) > 0.28)
    lower, upper = tri[low, :, :2].min(1), tri[low, :, :2].max(1)
    y = hotel.BASELINE
    for a, b in hotel.GATES:
        crossing = ((upper > [a + 0.08, y - 0.4]) & (lower < [b - 0.08, y + 0.4])).all(1)
        assert not crossing.any(), (name, a)
    if name == hotel.WIRE:
        return

    # Check the interpolation cells, including those between mesh vertices.
    xy = np.stack(np.meshgrid(np.arange(-74, -35, 2), np.arange(744, 821, 2)), axis=-1)
    assert np.ptp(level(grid, xy.reshape(-1, 2))) < 0.001
    z = tri[:, :, 2]
    water = tones == hotel.BLUE
    assert np.allclose(z[water], hotel.WATER) and 0.10 < hotel.RIM - hotel.WATER < 0.15
    basin = sh.union_all(sh.polygons(tri[water, :, :2]))
    assert basin.symmetric_difference(hotel.BASIN).area < 0.005
    rim = (tones == hotel.COPING) & np.isclose(z, hotel.RIM).all(1)
    wells = (tones == "d3c5ab") & np.isclose(z, 1.10).all(1)
    assert len(sh.get_parts(sh.union_all(sh.polygons(tri[wells, :, :2])))) == 4

    flat = np.isclose(z, hotel.FLOOR).all(1)
    upward = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
    paint = flat & upward & (tones == tennis.WHITE)
    play = paint | (tones == tennis.BLUE)
    courts = sh.get_parts(sh.union_all(sh.polygons(tri[play, :, :2])))
    assert len(courts) == 2 and np.allclose(sh.area(courts), 10.97 * 23.77, atol=0.01)
    deck = play | np.isin(tones, [hotel.FINISH, tennis.SURROUND, fittings.GRATE, fittings.SLOT, fittings.RIM])
    assert flat[deck].all()
    ramp = tones == "c9c6bc"
    approach = tri[ramp].reshape(-1, 3)
    assert np.allclose(approach[:, 2], hotel.link_height(*approach[:, :2].T))
    assert abs(approach[:, 2].min() - 0.13) < 0.001
    # Count each footprint once, including drains and planter walls. A
    # hidden slab spanning the pool would pass a union-only test.
    parts = sh.polygons(tri[deck | water | wells | rim | ramp, :, :2])
    footprint = sh.union_all(parts)
    assert sh.area(parts).sum() - footprint.area < 0.01
    assert footprint.symmetric_difference(hotel.SITE.union(hotel.LINK)).area < 0.01
    print("Hotel: level terrace, 2 tennis courts, both gates, recessed basin, 4 palms and R12 slope")


def check_tennis(name, v, faces, colors, grid):
    tri = v[faces[:, :3]]
    # Include the wire planes. A screen spanning an open gate has no
    # vertices inside the opening, and its plan projection has zero area.
    low = (tri[:, :, 2].min(1) < 2.5) & (tri[:, :, 2].max(1) > 0.28)
    lower, upper = tri[low, :, :2].min(1), tri[low, :, :2].max(1)
    for y in (434.805, 437.787):
        for left, right in tennis.GATES:
            crossing = ((upper > [left + 0.08, y - 0.4]) & (lower < [right - 0.08, y + 0.4])).all(1)
            assert not crossing.any(), (name, left, y)
    # Check both full-width side passages, including the wire planes. Only
    # the seats in the inner outline should obstruct the centre of each gap.
    for first in range(46438, 46454, 4):
        a, lo, b, hi = shape(first + 1).bounds
        start, end = (46374, 46379) if lo > 436 else (46383, 46385)
        gaps = [(sheet_points(start)[0][1] + 0.08, lo - 0.001), (hi + 0.001, sheet_points(end)[0][1] - 0.08)]
        if name == tennis.WIRE:
            gaps.append((lo, hi))
        for s, t in gaps:
            crossing = ((upper > [a, s]) & (lower < [b, t])).all(1)
            assert not crossing.any(), (name, first, s)
    if name == tennis.WIRE:
        assert np.ptp(level(grid, v[:, :2])) < 0.01
        return

    tones = np.asarray(colors)[faces[:, 3]]
    roof = tri[tones == tennis.CANOPY]
    roofs = sh.union_all(sh.polygons(roof[:, :, :2]))
    expected = sh.union_all([shape(i) for i in range(46439, 46454, 4)])
    assert roofs.symmetric_difference(expected).area < 0.001
    assert roof[:, :, 2].min() > tennis.FLOOR + 2.2

    # Every outdoor sideline needs two pairs, pitched down and into the
    # court. Group by projected position, independent of mesh face order.
    lenses = tri[tones == fittings.LENS]
    assert len(lenses) == 2 * 48
    normals = np.cross(lenses[:, 1] - lenses[:, 0], lenses[:, 2] - lenses[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    assert (normals[:, 2] < -0.5).all()
    assert (lenses[:, :, 2] > tennis.FLOOR + 9).all()
    centres = lenses.mean(1)
    for row, (a, b) in enumerate(tennis.ROWS):
        for x in tennis.CENTRES[:2 if row else 4]:
            for side in (-1, 1):
                for y in ((a + b) / 2 - 7.6, (a + b) / 2 + 7.6):
                    dx = (centres[:, 0] - x) * side
                    pair = (dx > 7.5) & (dx < 10) & (abs(centres[:, 1] - y) < 1)
                    pair &= normals[:, 0] * side < -0.7
                    assert pair.sum() == 4, (x, y, side)
                    assert (centres[pair, 1] < y).sum() == 2

    # A single flush surface from edge to edge. Compare summed and union
    # areas to detect both layered strips and cracks along paint or drains.
    flat = np.isclose(tri[:, :, 2], tennis.FLOOR).all(1)
    # White is also used for the undersides of the posts and net straps.
    upward = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[:, 2] > 0
    paint = flat & upward & (tones == tennis.WHITE)
    channels = np.isin(tones, [fittings.GRATE, fittings.SLOT, fittings.RIM])
    walk = (tones == tennis.WALK) & flat  # omit the vertical edge of the slab
    ground = channels | paint | walk | np.isin(tones, [tennis.BLUE, tennis.SURROUND])
    assert flat[ground].all()
    paving = sh.polygons(tri[ground, :, :2])
    footprint = sh.union_all([sh.box(-205, 398.223, -121.846, 474.369), sh.box(-121.846, 398.223, -118.86, 477.46)])
    paved = sh.union_all(paving)
    assert sh.area(paving).sum() - paved.area < 0.001
    assert footprint.symmetric_difference(paved).area < 0.01
    drains = sh.union_all(sh.polygons(tri[channels, :, :2]))
    assert drains.geom_type == "Polygon"
    pts = sh.points([p for i in range(46507, 46519) for p in sheet_points(i)])
    assert sh.distance(pts, drains.boundary).max() < 0.001

    feet = sh.union_all(sh.polygons(tri[flat & (tones == fittings.PLINTH), :, :2]))
    assert len(sh.get_parts(feet)) == 16 and feet.disjoint(drains)
    for x, y, _ in tennis.mast_sites():
        assert feet.contains(sh.Point(x, y)), (x, y)

    # Test the delivered playing polygons against both doubles sidelines
    # on the sheet. Count separate courts so a shared slab cannot pass.
    blue = tri[(tones == tennis.BLUE) | paint]
    courts = sh.union_all(sh.polygons(blue[:, :, :2]))
    assert len(sh.get_parts(courts)) == 8
    ids = (43392, 43419, 43446, 43473, 43500, 43527, 43554, 43581)
    lines = sh.multilinestrings([sheet_points(i + j) for i in ids for j in (0, 1)])
    error = sh.distance(sh.points(sh.get_coordinates(lines)), courts.boundary).max()
    assert error < 0.1, error
    z = blue.reshape(-1, 3)
    assert np.ptp(z[:, 2] + level(grid, z[:, :2])) < 0.01
    # All grid corners beneath the court, including cells between paint
    # vertices, must agree. Also check the two edges of the east walk.
    xy = np.stack(np.meshgrid(np.arange(-206, -117, 2), np.arange(398, 477, 2)), axis=-1)
    assert np.ptp(level(grid, xy.reshape(-1, 2))) < 0.01

    steps = tri[faces[:, 3] == colors.index("ddd7c9")]
    tops = steps[np.ptp(steps[:, :, 2], axis=1) < 1e-5]
    for first in (46456, 46481):
        for i in range(4):
            y = np.mean(sheet_points(first + 6 * i), axis=0)[1]
            row = tops[np.abs(tops[:, :, 1].mean(1) - y) < 0.6]
            heights = np.unique(row[:, 0, 2])
            assert len(heights) == 12
            assert np.allclose(heights[1::2], tennis.FLOOR + 0.17 + np.arange(6) * 0.34)

    paths = [
        [(-121, 436), (-121, 480), (-132, 482), (-162, 482), (-182, 481), (-202, 482), (-209, 470)],
        [(-146, 489), (-156, 482)],
    ]
    worst = 0
    for path in paths:
        route = sh.LineString(path)
        p = sh.get_coordinates(sh.line_interpolate_point(route, np.arange(0, route.length, 0.25)))
        worst = max(worst, np.abs(np.diff(level(grid, p))).max() / 0.25)
    print("Tennis: 8 flush courts, linked drains, 4 shelters, 48 lenses, sideline difference", round(error, 3), "m, peak approach grade", round(worst, 3))
    assert worst < 0.08


def stair_profiles(tri):
    # Sample the highest upward horizontal face below the roof. This also
    # catches seating slabs accidentally continuing across the stair aisles.
    u, w = (tri[:, 1:] - tri[:, :1]).transpose(1, 0, 2)
    flat = tri[(np.cross(u, w)[:, 2] > 0) & (np.ptp(tri[:, :, 2], axis=1) < 1e-5)]
    tree = sh.STRtree(sh.polygons(flat[:, :, :2]))

    def profile(samples, expected):
        i, j = tree.query(sh.points(samples), predicate="intersects")
        z = np.full(len(samples), -np.inf)
        np.maximum.at(z, i, flat[j, 0, 2])
        assert np.allclose(z, expected, atol=0.002), (samples[0], z)

    return profile


def check_gym(v, faces, colors, grid, datum):
    tri = v[faces[:, :3]]
    tones = np.array(colors)[faces[:, 3]]
    # Distinguish the roof skin from its cap and trim. Count edge incidences
    # in 3D so a vertical split along a shared ridge also fails the check.
    roof = tri[np.isin(tones, ["dedfdc", "e1e2df", "e3e4e0", "dfe1df"])]
    xyz, index = np.unique(roof.reshape(-1, 3), axis=0, return_inverse=True)
    ids = index.reshape(-1, 3)
    pairs = np.stack((ids, np.roll(ids, 1, axis=1)), axis=2).reshape(-1, 2)
    edges, counts = np.unique(np.sort(pairs, axis=1), axis=0, return_counts=True)
    assert counts.max() == 2
    edge = sh.multilinestrings(xyz[edges[counts == 1], :2])
    assert edge.hausdorff_distance(gymnasium.HALL.boundary) < 0.002
    crown = xyz[xyz[:, 2].argmax(), :2]
    assert sh.Point(crown).distance(shape(46550).centroid) < 0.1

    lights = tri[tones == gymnasium.LIGHT]
    light_plan = sh.union_all(sh.polygons(lights[:, :, :2]))
    assert len(sh.get_parts(light_plan)) == 4
    error = 0
    for i in (46692, 46705, 46722, 46735):
        target = shape(i)
        matches = [p for p in sh.get_parts(light_plan) if p.contains(target.centroid)]
        assert len(matches) == 1, i
        error = max(error, target.boundary.hausdorff_distance(matches[0].boundary))
    assert error < 0.25, error

    feet = tri[tones == "bab7ad"]
    pads = sh.union_all(sh.polygons(feet[np.all(np.isclose(feet[:, :, 2], gymnasium.FLOOR), 1), :, :2]))
    assert len(sh.get_parts(pads)) == 8
    for point in gymnasium.FEET:
        assert sum(g.distance(sh.Point(point)) < 1 for g in sh.get_parts(pads)) == 2
    # Plinth, brace shoes and the east apron sit on one terrace.
    ground = v[np.isclose(v[:, 2], gymnasium.FLOOR), :2]
    assert np.max(abs(level(grid, ground) - datum)) < 0.01
    print("Gym: continuous saddle roof, 8 footings, skylight plan difference", round(error, 3), "m")


def check_gym_ramp(v, faces, colors, rise):
    paving = v[faces[faces[:, 3] == colors.index("bdbab2"), :3]]
    tops = paving[paving[:, :, 2].min(1) > 0]
    # Check both edges of each exported flight, including the direction of rise.
    for x, y, end, z in [(-118.75, 269.32, 283.31, CURB), (-121.56, 283.31, 266.8, CURB + rise / 2)]:
        run = tops[(abs(tops[:, :, 0].mean(1) - x) < 1) & (np.ptp(tops[:, :, 2], axis=1) > 0.1)]
        assert len(run) == 2
        assert np.allclose(run[:, :, 2], z + (run[:, :, 1] - y) / (end - y) * rise / 2, atol=0.0001)
    profile = stair_profiles(tops)
    profile([(-120, 284.6), (-121, 265), (-125, 265), (-125, 255)], CURB + rise * np.array([0.5, 1, 1, 1]))
    assert abs(tops[:, :, 0].min() - gymnasium.EAST.bounds[2]) < 0.001
    approach = v[faces[faces[:, 3] == colors.index("c5c2b9"), :3]]
    toe = approach[np.all(np.isclose(approach[:, :, 2], CURB), 1)]
    walk = sh.union_all(sh.polygons(toe[:, :, :2]))
    assert sh.box(-120.12, 263.5, -112.1, 269.319).difference(walk).area < 0.001
    print("Gym: two ramp runs, turn, upper landings and flush sidewalk approach")


def check_annex(v, faces, colors):
    tri = v[faces[:, :3]]
    tones = np.asarray(colors)[faces[:, 3]]
    # The complete roof-light projection must fill the inner frame, with
    # the short end panels retained. Verify the slope and frame lines.
    panes = tri[tones == "395665"]
    west, east = sheet_points(48567)[1][0], sheet_points(48575)[0][0]
    plan = sh.union_all(sh.polygons(panes[:, :, :2]))
    assert plan.symmetric_difference(sh.box(west, 376.433, east, 384.002)).area < 0.001
    assert np.allclose(panes[:, :, 2], 5.41 + 0.47 * (east - panes[:, :, 0]) / (east - west))
    edges = np.unique(panes[:, :, 1])
    assert len(edges) == 14 and np.diff(edges).max() < 0.7
    bars = tri[(tones == swimming.SILVER) & (tri[:, :, 2].min(1) > 5.35)]
    spans = bars[np.ptp(bars[:, :, 0], axis=1) > 0.9]
    for y in edges:
        assert np.any(np.max(abs(spans[:, :, 1] - y), axis=1) < 0.05), y
    openings = sh.union_all(sh.polygons(tri[tones == swimming.SLOTS, :, :2]))
    assert len(sh.get_parts(openings)) == 13
    print("Pool annex: 13 curved-wall windows and 13 framed roof panes")


def check_pool_ramp(v, faces, colors, rise, grid, datum):
    tri = v[faces[:, :3]]
    tones = np.asarray(colors)[faces[:, 3]]
    paving = tri[np.isin(tones, ["bdbab2", "c5c2b9"]) & (tri[:, :, 2].min(1) > 0)]
    runs = paving[np.ptp(paving[:, :, 2], axis=1) > 0.1]
    assert len(runs) == 4
    for x, start, end, z in [(-118.26, 374.25, 359.92, CURB), (-120.04, 359.92, 374.25, CURB + rise / 2)]:
        run = runs[abs(runs[:, :, 0].mean(1) - x) < 0.8]
        plan = sh.union_all(sh.polygons(run[:, :, :2]))
        assert plan.symmetric_difference(sh.box(x - 0.89, 359.92, x + 0.89, 374.25)).area < 0.001
        assert np.allclose(run[:, :, 2], z + (run[:, :, 1] - start) * rise / (2 * (end - start)), atol=0.0001)
        assert np.max(level(grid, sh.get_coordinates(plan.segmentize(0.25))) - datum) < 0.01
    profile = stair_profiles(paving)
    profile([(-118.3, 375), (-115, 375)], CURB)
    profile([(-118.3, 359), (-119.15, 359), (-120, 359)], CURB + rise / 2)
    profile([(-120, 375), (-122, 375), (-122, 376.4), (-126, 380)], CURB + rise)
    print(f"Pool annex: two opposing runs at {rise / (2 * 14.33):.2%}, turn and both landings")


def check_garden(v, faces, colors, grid, floors):
    tri = v[faces[:, :3]].astype(float)
    tones = np.asarray(colors)[faces[:, 3]]
    # Grates and light-well rims are narrow rings. Compare the actual
    # exterior traces with the drawing, including the corners.
    for color, z, ids in [("dbd9ce", 0.49, range(46822, 46831, 2)), ("686e6a", 0.164, range(48517, 48520))]:
        mask = (tones == color) & np.isclose(tri[:, :, 2], z).all(1)
        rings = sh.get_parts(sh.union_all(sh.polygons(tri[mask, :, :2])))
        assert len(rings) == len(ids) and all(len(p.interiors) == 1 for p in rings)
        for i in ids:
            assert min(p.exterior.hausdorff_distance(shape(i).boundary) for p in rings) < 0.002, i
    for base in garden.SOLIDS:
        assert np.ptp(level(grid, sh.get_coordinates(base.segmentize(0.5)))) < 0.002, base.bounds

    # Recover the rendered elevations from the delivered triangles. Sampling
    # the grade grid alone misses gaps and long chords across slope breaks.
    paving = tri[np.isin(tones, garden.WALK_COLORS) & (tri[:, :, 2].min(1) > 0)]
    surface = sh.polygons(paving[:, :, :2])
    # Count every inlay exactly once. Recessed grates have separate top faces.
    paved = sh.union_all(surface)
    expected = garden.WALK.difference(sh.union_all(garden.DRAINS))
    assert paved.symmetric_difference(expected).area < 0.01
    assert abs(sh.area(surface).sum() - expected.area) < 0.01
    paving[:, :, 2] += level(grid, paving[:, :, :2].reshape(-1, 2)).reshape(-1, 3)
    index = sh.STRtree(surface)
    route = sh.LineString(
        [(-158.5, 282.851), (-158.5, 296.5), (-164, 296.5), (-164.04, 298.34),
         (-160.78, 317.83), (-160.78, 320), (-214.9, 320), (-214.9, 325.5)]
    )
    distances = np.linspace(0, route.length, int(route.length * 5) + 1)
    samples = sh.line_interpolate_point(route, distances)
    i, j = index.query(samples, predicate="intersects")
    missing = np.bincount(i, minlength=len(samples)) == 0
    assert not missing.any(), sh.get_coordinates(samples[missing])
    a, b, c = paving[j].transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    xy = sh.get_coordinates(samples)[i]
    z = a[:, 2] - ((xy - a[:, :2]) * normal[:, :2]).sum(1) / normal[:, 2]
    profile = np.empty(len(samples))
    profile[i] = z
    assert np.allclose(z, profile[i], atol=0.001)
    assert abs(profile[0] - floors[gymnasium.LAYER] - gymnasium.FLOOR) < 0.002
    assert abs(profile[-1] - floors["block/游泳场配楼"] - swimming.GATE[0][1]) < 0.002
    slope = -np.diff(profile) / np.diff(distances)
    assert slope.min() > -0.001 and slope.max() < 0.05, (slope.min(), slope.max())
    print(f"Garden: 5 wells, 3 drains, {len(profile)} points, peak descent {slope.max():.2%}")


def check_terrace(name, v, faces, colors, data, grid):
    base = data["thresholds"][name]
    high, landing = terrace.datums(data)
    tri = v[faces[:, :3]]
    if name == terrace.WIRE:
        # The old north screen must be gone. Test the mesh itself, since
        # a fence across the street gate has no area in plan.
        assert base == data["thresholds"][terrace.LAYER]
        x, y = tri[:, :, :2].transpose(2, 0, 1)
        north = np.all(abs(y - 393.062) < 0.001, axis=1)
        assert abs(x[north].min() + 215.88) < 0.002 and abs(x[north].max() + 118.865) < 0.002
        assert not ((y.min(1) < 435.24) & (y.max(1) > 434.25)).any()
        assert not (north & (x.min(1) < -119.22) & (x.max(1) > -121.37)).any()
        return

    tones = np.asarray(colors)[faces[:, 3]]
    # Check the full walk including beneath the shelter, and the plated
    # grates where the three traced longitudinal drains reach its edge.
    flat = tri[(tones == terrace.PAVE) & np.isclose(tri[:, :, 2], terrace.FLOOR).all(1)]
    pavement = sh.union_all(sh.polygons(flat[:, :, :2]))
    grates = tri[(tones == fittings.STEEL) & np.isclose(tri[:, :, 2], terrace.FLOOR + 0.004).all(1)]
    frames = sh.get_parts(sh.union_all(sh.polygons(grates[:, :, :2])))
    assert len(frames) == 3
    for i in range(46513, 46516):
        lo, hi = sorted(p[0] for p in sheet_points(i))
        assert any(
            abs(g.bounds[0] - lo) + abs(g.bounds[2] - hi) < 0.001 and len(g.interiors) == 1 for g in frames
        )
    strip = sh.box(-205.44, 395.701, -121.85, 398.22).difference(sh.union_all(terrace.DRAINS))
    assert strip.difference(pavement).area < 0.003
    assert abs(level(grid, sh.get_coordinates(strip.segmentize(0.5))) - base).max() < 0.01
    aisle = sh.box(-146.35, 395.85, -122.12, 397.21)
    obstacles = tri[(tri[:, :, 2].max(1) > 0.26) & (tri[:, :, 2].min(1) < 2.55)]
    assert not sh.intersects(sh.polygons(obstacles[:, :, :2]), aisle).any()
    roof = tri[tones == terrace.ROOF]
    cover = sh.union_all(sh.polygons(roof[:, :, :2]))
    assert cover.covers(sh.box(-145.6, 393.54, -123, 398)) and roof[:, :, 2].min() > 3.5

    treads = tri[(tones == terrace.TREAD) & (tri[:, :, 2].min(1) > 0)]
    assert len(treads) == 24
    ends = np.linspace(393.29, 396.044, 13)
    profile = stair_profiles(tri[np.isin(tones, [terrace.TREAD, terrace.PAVE, "ad9580", "dbd3c2"])])
    profile([(-120.3, y) for y in (ends[:-1] + ends[1:]) / 2], np.linspace(landing, terrace.FLOOR, 13)[1:])
    profile(
        [(-120.3, 393.28), (-120.3, 396.06), (-165, 388.01), (-140, 390)],
        [landing, terrace.FLOOR, high, high],
    )
    print(f"Terrace: 12 treads, 3 drain frames, clear lower aisle, {cover.area:.1f} m² canopy")


def check_pools(v, faces, colors, grid, datum):
    # The pad must include the tapered end of every row, not just the water.
    assert np.max(abs(level(grid, v[:, :2]) - datum)) < 0.01
    tri = v[faces[:, :3]]
    wet = faces[:, 3] == colors.index("49b5d2")
    assert np.allclose(tri[wet, :, 2], swimming.WATER)
    assert swimming.WATER < swimming.FLOOR < swimming.RIM

    def plan(mask):
        return sh.union_all(sh.polygons(tri[mask, :, :2]), grid_size=0.001)

    waterline = plan(wet)
    assert len(sh.get_parts(waterline)) == 2
    assert abs(waterline.area - 2500) < 0.01
    assert waterline.equals(sh.union_all(swimming.BASINS, grid_size=0.001))
    rim = plan((faces[:, 3] == colors.index("eee5ce")) & np.all(np.isclose(tri[:, :, 2], swimming.RIM), 1))
    assert rim.boundary.intersection(waterline.boundary).length > 299.99
    # Test full triangle projections for accidental spanning decks or
    # raised lane paint. Allow the short vertical marks on the end walls.
    low = ~wet & (tri[:, :, 2].min(1) < 2) & (tri[:, :, 2].max(1) >= swimming.WATER)
    assert not sh.intersects(sh.polygons(tri[low, :, :2]), waterline.buffer(-0.03)).any()

    profile = stair_profiles(tri)
    profile([(-214.9, y) for y in (325.75, 326.25, 326.75)], [0.06, 0.18, 0.3])
    for (a, b), count in zip(swimming.AISLES, (7, 7, 6, 5, 3), strict=True):
        y = (a + b) / 2
        steps = [(-215.35, y)]
        for x, *_ in swimming.ROWS[:count]:
            steps.extend([(x + 0.19, y), (x - 0.2, y)])
        profile(steps, swimming.FLOOR + np.arange(2 * count + 1) * 0.17)
    print("Swimming: 2 level basins, 300 m coping, south gate and 5 seating aisles")


def check_stand(v, faces, colors, datum, grid):
    # In the browser every vertex in this mesh gets the track datum. Check
    # the grade independently, including the full length of the sprint apron.
    edge = sh.get_coordinates(stadium.PAD.segmentize(0.5))
    assert np.max(abs(level(grid, edge) - datum)) < 0.015
    tri = v[faces[:, :3]]
    roof = tri[faces[:, 3] == colors.index("e6e6df")]
    plan = sh.union_all(sh.polygons(roof[:, :, :2]), grid_size=0.0001)
    residual = plan.hausdorff_distance(shape(45673))
    assert residual < 0.35, residual

    # A single triangle can span the whole passage without a vertex in it.
    low = (tri[:, :, 2].min(1) < stadium.APRON + 2.4) & (tri[:, :, 2].max(1) > stadium.APRON + 0.01)
    aisle = stadium.strip(56.9, 59, -65, 65)
    assert not sh.intersects(sh.polygons(tri[low, :, :2]), aisle).any()

    profile = stair_profiles(tri)
    for side, foot, edge in stadium.FLIGHTS:
        profile(
            [stadium.point(edge - 1, side * (foot - (i + 0.5) * 0.32)) for i in range(-1, 19)],
            stadium.APRON + np.minimum(np.arange(20), 18) * 0.17,
        )
    for s in (-61, -50, -36, -20, -4, 4, 20, 36, 50, 61):
        profile(
            [stadium.point(57.3 + (i + 0.5) * 0.425, s) for i in range(-1, 11)],
            stadium.DECK + np.minimum(np.arange(12), 10) * 0.17,
        )
    for s in (-64, -55, -46, -40, -24, -8, 8, 24, 40, 46, 55, 64):
        count, rise, run = (36, 0.15, 0.85 / 3) if abs(s) < 44 else (14, 0.18, 0.425)
        profile(
            [stadium.point(63.05 + (i + 0.5) * run, s) for i in range(-1, count)],
            stadium.CROSS + np.arange(count + 1) * rise,
        )
    print("South stand: roof plan difference", round(residual, 3), "m, 4 flights and 22 aisles checked")


# Internal reconstruction error only. Samples on the same run are correlated.
rows = json.loads(Path("source/road-levels.json").read_text())
pts = np.array([r[1:] for r in rows])
influence = RBFInterpolator(pts[:, :2], np.eye(len(pts)), smoothing=150)(pts[:, :2])
held_out = np.abs((influence @ pts[:, 2] - pts[:, 2]) / (1 - np.diag(influence)))
print("Leave-one-out median, p90, max", np.percentile(held_out, [50, 90, 100]))

stairs = {
    "deck/一饭前阶": "block/第一饭堂",
    "deck/商铺外梯": "block/生活区商铺",
    "deck/B2台阶": "block/B2",
    "deck/E1北侧台阶": "block/E1 研究生宿舍西栋",
    "relief/音乐厅南阶": "block/音乐厅",
    "relief/B3内庭平台": "block/B3",
    "relief/B11露天剧场": "block/B11",
}
with gzip.open("web/campus.gz") as f:
    meta = json.loads(f.read(int.from_bytes(f.read(4), "little")))
    data = meta["grade"]
    assert [data[k] for k in ["nx", "ny", "step", "x0", "y0"]] == [NX, NY, STEP, X0, Y0]
    grid = np.frombuffer(base64.b64decode(data["cm"]), "<u2").reshape(NY, NX) * 0.01
    # A small negative edge correction must never wrap in unsigned centimetres.
    assert 0 <= grid.min() <= grid.max() < 20
    floors = data["floors"]
    north_layers = {bridges.NORTH_FRAME, bridges.NORTH_DECK, bridges.NORTH_GLASS}
    south_layers = {bridges.SOUTH_DECK, bridges.SOUTH_FRAME, bridges.SOUTH_WIRE, bridges.SOUTH_EXIT}
    assert north_layers | south_layers <= {name for name, n, nf in meta["mesh"]}
    assert len({data["thresholds"][key] for key in south_layers}) == 1
    assert len({data["thresholds"][key] for key in north_layers}) == 1
    expected = {e.layer: e for e in entries}
    assert set(data["thresholds"]) == set(expected) | {
        stadium.LAYER,
        terrace.LAYER,
        terrace.WIRE,
        *north_layers,
        *south_layers,
        "entry/C8",
        slope.STAIRS,
        fronts.C4,
        fronts.D5,
        fronts.RAMP,
    }
    assert set(floors) == {name for name, n, nf in meta["mesh"] if name.startswith("block/")}
    wings = data["wings"]
    assert set(wings) == {f"block/C{i} 宿舍" for i in range(1, 18)}
    assert not any(CLEAR.contains(sh.Point(x, y)) for rows in meta["instances"].values() for x, y, *_ in rows)
    assert not any(
        slope.CLEAR.contains(sh.Point(x, y))
        and not (
            key == "trees/shrub"
            and (
                slope.GARDEN.contains(sh.Point(x, y))
                or x < slope.CENTRE - slope.WIDTH / 2
                and slope.TOP < y < slope.FOOT
            )
        )
        for key, rows in meta["instances"].items()
        for x, y, *_ in rows
    )
    court_trees = [dorm.well(x, y) for key, items in meta["instances"].items()
                   for x, y, *_ in items if -503 < x <= -438 and 393 < y < 411]
    assert len(court_trees) == 18
    verge = sh.union_all(court_trees)
    assert len(sh.get_parts(verge)) == 18
    assert all(verge.disjoint(p) for p in [dorm.LANE.pad, *dorm.walks(dorm.LANE)])
    hall = {"site/音乐厅坡道", "block/音乐厅"}
    for key, instances in meta["instances"].items():
        if key.startswith("trees/"):
            assert not any(concert.NO_TREES.contains(sh.Point(x, y)) for x, y, *_ in instances)
            assert not any(stadium.CLEAR.contains(sh.Point(x, y)) for x, y, *_ in instances)
            assert not any(garden.CLEAR.contains(sh.Point(x, y)) for x, y, *_ in instances)
    assert {stadium.LAYER, gymnasium.LAYER, garden.LAYER} <= {name for name, n, nf in meta["mesh"]}
    assert {terrace.LAYER, terrace.WIRE} <= {name for name, n, nf in meta["mesh"]}
    assert {swimming.LAYER, swimming.WIRE} <= {name for name, n, nf in meta["mesh"]}
    assert {c7_plaza.LAYER, tables.LAYER, tables.NET} <= {name for name, n, nf in meta["mesh"]}
    assert {dorm.LAYER, dorm.WIRE, dorm.APRON, dorm.COURT, dorm.MESH} <= {name for name, n, nf in meta["mesh"]}
    assert {west.LAYER, west.WIRE} <= {name for name, n, nf in meta["mesh"]}
    assert {volley.LAYER, volley.WIRE} <= {name for name, n, nf in meta["mesh"]}
    leisure = {hotel.LAYER, hotel.WIRE, hotel.PALMS}
    assert leisure <= {name for name, n, nf in meta["mesh"]}
    southern = {south.LAYER, south.GLASS, south.NETS, south.WIRE}
    assert southern <= {name for name, n, nf in meta["mesh"]}
    hoops = {basketball.LAYER, basketball.GLASS, basketball.NETS, basketball.WIRE}
    assert hoops <= {name for name, n, nf in meta["mesh"]}
    assert {tennis.LAYER, tennis.WIRE} <= {name for name, n, nf in meta["mesh"]}
    route_found = False
    stair_feet = {}
    wall_count = 0
    split_approach = set()
    frontage = {fronts.C4, fronts.D5, fronts.RAMP, "paths/D5车道"}
    for name, n, nf in meta["mesh"]:
        v = np.frombuffer(f.read(n * 12), "<f4").reshape(-1, 3)
        faces = np.frombuffer(f.read(nf * 16), "<u4").reshape(-1, 4)
        if name in ("block/A1", "block/A2", "block/A3", "block/第二冷站") or name in wings or (
            name.startswith("block/D") and name.endswith("宿舍")
        ):
            # Sample the delivered long wall bottoms between vertices. Both
            # endpoint terrain heights alone miss the A1/A2 entrance hollows.
            ids = faces[:, :3]
            z = v[ids, 2]
            ids = ids[((z <= .211).sum(1) == 2) & (z.max(1) >= 3.2)]
            pairs = ids[v[ids, 2] <= .211].reshape(-1, 2)
            ends = v[pairs].astype(float)
            ends = ends[np.linalg.norm(ends[:, 0, :2] - ends[:, 1, :2], axis=1) > 1]
            assert len(ends) and ends[:, :, 2].max() <= 0, name
            # For wings this is an upper bound: app.js also takes the
            # lower of the wing datum and site, and embeds the foot.
            ends[:, :, 2] += level(grid, ends[:, :, :2].reshape(-1, 2)).reshape(-1, 2)
            sample = np.linspace(ends[:, 0], ends[:, 1], 121).reshape(-1, 3)
            gap = sample[:, 2] - level(grid, sample[:, :2])
            assert gap.max() < .01, (name, sample[gap.argmax()], gap.max())
            wall_count += len(ends)
        if name in ("street/人行路与车位", "planting/行道树池"):
            tone = "858881" if name.startswith("street") else "9c9686"
            patches = v[faces[faces[:, 3] == meta["colors"].index(tone), :3], :2]
            assert len(patches)
            footprint = sh.union_all(sh.polygons(patches), grid_size=.0001)
            assert footprint.intersection(drive.buffer(.22)).area < .001, name
        if name == "net/运动场围网":
            wire = sh.linestrings(v[faces[:, :3], :2])
            assert not sh.intersects(border, wire).any()
        if name == "sport/南区田径场":
            tri = v[faces[:, :3]]
            red = tri[faces[:, 3] == meta["colors"].index("b45643")]
            apron = tri[faces[:, 3] == meta["colors"].index("4f9787")]
            assert len(red) and len(apron)
            assert np.ptp(level(grid, red[:, :, :2].reshape(-1, 2))) < .001
            patch = sh.union_all(sh.polygons(apron[:, :, :2]), grid_size=.0001)
            assert patch.intersection(border).area < .01
            assert patch.intersection(sh.union_all(sh.polygons(red[:, :, :2]), grid_size=.0001)).area < .01
        # Check the full horizontal extent of each tree template in both
        # levels of detail. A trunk-only test misses overhanging branches.
        if name.startswith(("trees/", "detail/")) and name != "trees/shrub":
            trees = meta["instances"].get(name.replace("detail/", "trees/"), [])
            if trees:
                crowns = np.asarray(trees)
                radius = np.linalg.norm(v[:, :2], axis=1).max()
                distance = sh.distance(sh.points(crowns[:, :2]), south.SITE)
                assert (distance > crowns[:, 4] * radius).all(), name
        if name in (bridges.SOUTH_DECK, bridges.SOUTH_FRAME, bridges.SOUTH_EXIT, "street/天桥桥头"):
            check_south_bridge(name, v, faces, meta, grid)
        if name in (bridges.NORTH_DECK, bridges.NORTH_GLASS, "street/天桥桥头"):
            check_north_bridge(name, v, faces, meta, grid)
        if name in LAB_PLANS or name == "block/B12":
            check_lab_roof(name, v)
        if name == lecture.LAYER:
            check_lecture_hall(v, faces, meta["colors"])
            check_lecture_entry(v, faces, meta["colors"], data, grid)
        if name == gymnasium.LAYER:
            check_gym(v, faces, meta["colors"], grid, floors[name])
        if name == garden.LAYER:
            check_garden(v, faces, meta["colors"], grid, floors)
        if name in (terrace.LAYER, terrace.WIRE):
            check_terrace(name, v, faces, meta["colors"], data, grid)
        if name == swimming.ANNEX:
            check_annex(v, faces, meta["colors"])
        if name == swimming.LAYER:
            check_pools(v, faces, meta["colors"], grid, floors["block/游泳场配楼"])
        if name == stadium.LAYER:
            check_stand(v, faces, meta["colors"], data["thresholds"][name], grid)
        if name == c7_plaza.LAYER:
            check_plaza(v, faces, meta, grid)
        if name in (tables.LAYER, tables.NET):
            check_tables(name, v, faces, meta["colors"], grid)
        if name == dorm.APRON:
            top = v[faces[faces[:, 3] == meta["colors"].index(dorm.STONE), :3]].reshape(-1, 3)
            for block, index, row in dorm.DOORS:
                slab = top[(top[:, 0] >= row.left) & (top[:, 0] <= row.right)].astype(float)
                assert len(slab) == 6
                near = np.isclose(slab[:, 1], row.north)
                assert near.sum() == 3 and np.allclose(slab[near, 2], 0.155)
                slab[:, 2] += level(grid, slab[:, :2])
                for point in slab[~near]:
                    assert np.linalg.norm(stair_feet[block] - point, axis=1).min() < 0.001, point
                a, b, c = slab.reshape(-1, 3, 3).transpose(1, 0, 2)
                normals = np.cross(b - a, c - a)
                assert max(np.linalg.norm(normals[:, :2], axis=1) / abs(normals[:, 2])) < 0.09
            print("C10/C11 entrance aprons meet both lower steps")
        if name in (dorm.LAYER, dorm.WIRE, dorm.COURT, dorm.MESH):
            check_dorm_courts(name, v, faces, meta["colors"], grid)
        if name in (west.LAYER, west.WIRE):
            check_west_courts(name, v, faces, meta["colors"], grid)
        if name in (volley.LAYER, volley.WIRE):
            check_volleyball(name, v, faces, meta["colors"], grid)
        if name in leisure:
            check_hotel(name, v, faces, meta["colors"], grid)
        if name in southern:
            check_south_courts(name, v, faces, meta["colors"], grid, data["thresholds"][stadium.LAYER])
        if name in hoops:
            check_basketball(name, v, faces, meta["colors"], grid)
        if name in (tennis.LAYER, tennis.WIRE):
            check_tennis(name, v, faces, meta["colors"], grid)
        if name in wings:
            starts, pads = np.asarray(wings[name]).T
            for block, index, row in dorm.DOORS:
                if name == block:
                    end = int(starts[index + 1]) if index + 1 < len(starts) else len(v)
                    wing = v[int(starts[index]):end]
                    feet = wing[np.isclose(wing[:, 2], 0.086)].copy()
                    feet[:, 2] += pads[index]
                    stair_feet[block] = feet
            assert starts[0] == 0 and np.all(np.diff(starts) > 0) and starts[-1] < len(v)
            if name in ("block/C8 宿舍", "block/C9 宿舍"):
                number = int(name[7])
                # Compare the paved strip with the full projected faces, not
                # just vertices. A slab spanning the bay could close both ends.
                z = pads[np.searchsorted(starts, np.arange(n), side="right") - 1]
                z = z + v[:, 2]
                indices = faces[:, :3]
                tri = v[indices, :2]
                # The paving shifts west between C8 and C9. Use only the
                # local return lines to test the opening in each building.
                bounds = np.array(sh.Polygon([*RETURNS[number][0], *reversed(RETURNS[number][1])]).bounds)
                near = np.all(tri.max(axis=1) > bounds[:2], axis=1) & np.all(
                    tri.min(axis=1) < bounds[2:], axis=1
                )
                assert near.any()
                # The slab spans an entire wing. Bound the terrain only under
                # its crossing, not at far corners outside the passage. On a
                # bilinear grid maxima occur at corners of the clipped cells.
                lower = np.maximum(bounds[:2], tri[near].min(axis=(0, 1)))
                upper = np.minimum(bounds[2:], tri[near].max(axis=(0, 1)))
                xs, ys = [
                    np.arange(np.floor(a / STEP), np.ceil(b / STEP) + 1).clip(a / STEP, b / STEP) * STEP
                    for a, b in zip(lower, upper)
                ]
                ground = level(grid, np.stack(np.meshgrid(xs, ys), axis=-1).reshape(-1, 2))
                clearance = z[indices[near]].min() - ground.max() - PAVING - 0.02
                assert clearance > 2.65, (name, clearance)
                y = PORTAL_Y[number]
                faces_y = [y - 10.09 / 2, y + 10.09 / 2]
                passage_z = level(grid, np.column_stack(([CENTRES[number]] * 2, faces_y))) + PAVING
                print(name, "model south/north paving", passage_z.round(3), "delta", np.diff(passage_z)[0])
                assert abs(np.diff(passage_z)[0]) / np.ptp(faces_y) < 0.06
                ends = level(grid, np.array([[-595, y], [-444, y]]))
                assert ends[1] - ends[0] > 1.5
                print(name, "clearance above paving", round(clearance, 2), "west/east ground", ends)
        if name in frontage:
            frontage.remove(name)
            if name == "paths/D5车道":
                road_edge = sh.distance(sh.points(v[:, :2]), drive.boundary) < 0.002
                edge = v[road_edge & (v[:, 2] > -0.06), 2]
                assert len(edge) and np.max(abs(edge + 0.012)) < 0.002
            elif name == fronts.RAMP:
                # The visible descending face must clear the cut, including
                # its lower end where the two retaining walls meet the back.
                tri = v[faces[faces[:, 3] == meta["colors"].index("676561"), :3]]
                assert len(tri) == 2
                corners = tri.reshape(-1, 3)
                y, z = np.unique(corners[:, 1]), np.unique(corners[:, 2])
                assert len(y) == len(z) == 2
                assert np.allclose(corners[:, 2], np.interp(corners[:, 1], y, z))
                assert 0.1 < np.ptp(z) / np.ptp(y) < 0.2
                xs, ys = np.meshgrid(np.linspace(fronts.WEST, fronts.EAST, 7), np.linspace(*y, 41))
                ground = level(grid, np.column_stack([xs.ravel(), ys.ravel()]))
                assert np.all(ground < data["thresholds"][name] + np.interp(ys.ravel(), y, z))
            else:
                tri = v[faces[faces[:, 3] == meta["colors"].index(fronts.STONE), :3]]
                horizontal = tri[np.ptp(tri[:, :, 2], axis=1) < 0.0001]
                top = horizontal[horizontal[:, 0, 2] > 0]
                # Ignore the underside of D5's separate stone caps.
                top = top[np.cross(top[:, 1] - top[:, 0], top[:, 2] - top[:, 0])[:, 2] > 0]
                steps = np.unique(top[:, 0, 2].round(3))
                count = fronts.C4_COUNT if name == fronts.C4 else sum(fronts.D5_COUNTS)
                assert len(steps) == count and np.allclose(np.diff(steps), fronts.STEP), (name, steps)
                print(name, "model treads", len(steps))
        if name == "entry/C8":
            assert v[:, 0].max() < ROUTE.bounds[0]
            foot = level(grid, np.array([[DOOR - 9.83, 375.48]]))[0]
            assert abs(foot - data["thresholds"][name]) < 0.025
        if name == "paths/C8-C9":
            route_found = True
            tri = v[faces[:, :3]]
            # The lanes supply the surface where the two curved roads cross.
            # Include both low ends where paving meets the ground, but
            # exclude the skirt and underside of the mesh.
            top = tri[tri[:, :, 2].min(1) > -0.06, :, :2]
            surface = sh.union_all(sh.polygons(top), grid_size=0.0001)
            assert ROUTE.difference(drive).difference(surface).area < 0.01
            assert surface.intersection(drive).area < 0.01
            edge = sh.distance(sh.points(v[:, :2]), drive.boundary) < 0.002
            lip = edge & (v[:, 2] > -0.06)
            assert lip.any() and np.max(abs(v[lip, 2] + 0.012)) < 0.002
            # Check across the whole strip. A level stair pad used to
            # impose a steep crossfall along the west edge of C8.
            ys = np.arange(SOUTH, NORTH, 0.25)
            sides = [np.interp(ys, *np.asarray(e.coords).T[::-1]) for e in EDGES]
            xs = np.linspace(*sides, 15)
            z = level(grid, np.column_stack((xs.ravel(), np.tile(ys, len(xs))))).reshape(xs.shape)
            cross = np.max(abs(np.diff(z, axis=0) / np.diff(xs, axis=0)))
            along = np.max(abs(np.diff(z, axis=1))) / 0.25
            print("Passage terrain, max transverse and longitudinal grades", cross, along)
            assert max(cross, along) < 0.06
        if name == slope.STAIRS:
            split_approach.add(name)
            datum = data["thresholds"][name]
            nosing = v[faces[faces[:, 3] == meta["colors"].index("e1ddd4"), :3]]
            assert len(nosing)
            # Each nosing spans the full width of a level tread. Compare
            # individual faces with the ground to catch buried lower steps.
            levels = np.unique(nosing[:, :, 2])
            count = sum(slope.COUNTS)
            assert len(levels) == 2 * count
            assert np.allclose(levels[::2], 0.07 + np.arange(1, count + 1) * slope.RISER)
            edges = [nosing[nosing[:, :, 2] == h, 1].max() for h in levels[::2]]
            gaps = -np.diff(edges)
            expected_gaps = np.full(count - 1, slope.TREAD)
            expected_gaps[slope.COUNTS[0] - 1] += slope.REST
            assert np.allclose(gaps, expected_gaps, atol=0.0001)
            steps = v[faces[faces[:, 3] == meta["colors"].index("aba59c"), :3]]
            tops = steps[(np.ptp(steps[:, :, 2], axis=1) < 1e-5) & np.isin(steps[:, 0, 2], levels[::2])]
            assert len(tops) == count * 2
            points = tops.reshape(-1, 3)
            assert np.all(level(grid, points[:, :2]) < datum + points[:, 2])
            ends = np.array([[slope.CENTRE, slope.FOOT], [slope.CENTRE, slope.TOP - 1.66]])
            assert np.allclose(level(grid, ends), [datum, datum + slope.RISE], atol=0.015)
            print("C10-C11 stair", count, "model treads, rise", round(slope.RISE, 2))
        if name == "paths/C10-C11":
            split_approach.add(name)
            surface = v[faces[faces[:, 3] == meta["colors"].index("a39f96"), :3]]
            surface = surface[surface[:, :, 2].min(1) > -0.02]
            paving = sh.union_all(sh.polygons(surface[:, :, :2]), grid_size=0.0001)
            assert slope.PAVED.difference(drive).difference(paving).area < 0.01
            ys = np.arange(502, 546.01, 0.5)
            for x in np.linspace(slope.WEST, slope.EAST, 7):
                z = level(grid, np.column_stack((np.full_like(ys, x), ys)))
                assert np.all((np.diff(z) <= 0) & (np.diff(z) > -0.05))
                assert abs(z[0] - z[-1] - slope.RISE) < 0.025
        if name in expected:
            e = expected.pop(name)
            if e.key == "体育馆":
                check_gym_ramp(v, faces, meta["colors"], e.rise)
            datum = data["thresholds"][name]
            if e.key == "游泳场配楼":
                check_pool_ramp(v, faces, meta["colors"], e.rise, grid, datum)
            foot = np.array([[e.foot, e.y + t] for t in np.linspace(-e.width / 2, e.width / 2, 11)])
            assert np.max(abs(level(grid, foot) - datum)) < 0.02, name
            assert abs(datum + e.rise - floors["block/" + e.key]) < 0.001
            # Verify exported tread planes, direction and clearance above the
            # interpolated sidewalk through the full width of the stair.
            faces0 = faces[faces[:, 3] == meta["colors"].index("b7b6b1"), :3]
            tri = v[faces0]
            tops = tri[np.ptp(tri[:, :, 2], axis=1) < 1e-5]
            heights = np.unique(tops[:, 0, 2])
            assert len(heights) == e.count * 2
            assert np.allclose(heights[1::2], CURB + e.riser * np.arange(1, e.count + 1))
            centers = tops.mean(axis=1)
            x = [centers[centers[:, 2].round(4) == h.round(4), 0].mean() for h in heights[1::2]]
            assert np.allclose(
                x, e.foot + (np.arange(e.count) + 0.5) * (e.head - e.foot) / e.count, atol=0.002
            )
            assert np.max(level(grid, tops[:, :, :2].reshape(-1, 2)) - datum) < 0.02
            print(name, "treads", e.count, "rise", e.rise)
        if name == "site/音乐厅坡道":
            hall.remove(name)
            # Use the exported triangles, including the terrain adjustment
            # applied by the renderer. Both edges must fall towards the door.
            tri = v[faces[faces[:, 3] == meta["colors"].index("777776"), :3]]
            surface = sh.union_all(sh.polygons(tri[:, :, :2]))
            assert concert.CUT.difference(surface).area < 0.001
            p = np.unique(tri.reshape(-1, 3), axis=0)
            axis = np.array([np.cos(concert.BEARING), np.sin(concert.BEARING)])
            t = (concert.ORIGIN - p[:, :2]) @ axis
            assert np.allclose(p[:, 2], 0.104 - 2.94 * (1 - t / concert.RUN), atol=0.0001)
            z = p[:, 2] + level(grid, p[:, :2])
            # Conforming the terrain also generates interior vertices.
            offset = (p[:, :2] - concert.ORIGIN) @ [-axis[1], axis[0]]
            rises = []
            for side in (0, concert.WIDTH):
                idx = np.flatnonzero(abs(offset - side) < 0.0001)
                edge = z[idx[t[idx].argsort()]]
                assert len(edge) >= 2 and np.all(np.diff(edge) > 0)
                rises.append(edge[-1] - edge[0])
            apron = v[faces[faces[:, 3] == meta["colors"].index("91908b"), :3].ravel()]
            seam = apron[sh.distance(sh.points(apron[:, :2]), drive.boundary) < 0.001]
            assert len(seam) and abs(seam[:, 2].max() + 0.012) < 0.001
            print(name, "model rise", np.round(rises, 3))
        if name == "block/音乐厅":
            hall.remove(name)
            tri = v[faces[faces[:, 3] == meta["colors"].index(concert.stone), :3]]
            tops = tri[np.ptp(tri[:, :, 2], axis=1) < 0.0001, 0, 2]
            for z in (concert.MID, concert.UPPER, concert.SIDE_SILL):
                assert np.isclose(tops, z).any()
            assert np.isclose(v[:, 2].max(), concert.TOP)
        if name in stairs:
            gap = np.abs(level(grid, v[:, :2]) - floors[stairs.pop(name)]).max()
            print(name, "base mismatch", round(gap, 3))
            assert gap < 0.04
        if name == "relief/山体":
            # No hillside triangle may rise through the street-side path.
            tri = v[faces[:, :3]]
            near = (tri[:, :, 2].max(1) > 0.08) & (tri[:, :, 0].min(1) < -112)
            assert not sh.intersects(sh.polygons(tri[near, :, :2]), sh.box(-115.6, 436, -112, 474.59)).any()
        if name in ("street", "street/林带"):
            # Independently triangulated base and turf must track the break at the
            # swimming terrace. A chord through the bank exposes the base in patches.
            tri = v[faces[:, :3], :2]
            x, y = tri.mean(1).T
            pool = (x > -228) & (x < -146) & (y > 292) & (y < 391)
            terrace_bank = (x > -225) & (x < -112) & (y > 384) & (y < 398)
            bank = tri[pool | terrace_bank]
            z = level(grid, bank.reshape(-1, 2)).reshape(-1, 3)
            error = abs(z.mean(1) - level(grid, bank.mean(1)))
            print(name, "pool bank peak centroid error", round(error.max(), 4))
            assert error.max() < 0.025
        if name == "street":
            # The plaza surface must meet the sloping walk, with no layer
            # underneath it. Sample the full shared edge in the exported mesh.
            plaza = v[faces[faces[:, 3] == meta["colors"].index("cbc8b8"), :3]]
            plaza = plaza[np.isclose(plaza[:, :, 2], -0.058).all(1), :, :2]
            walk = south.world(south.WALK)
            lo, hi = np.array(walk.bounds).reshape(2, 2)
            near = (plaza.max(1) >= lo - 0.1).all(1) & (plaza.min(1) <= hi + 0.1).all(1)
            paving = sh.union_all(sh.polygons(plaza[near]))
            edge = sh.LineString([south.point(south.EDGE, t) for t in (94.35, 186.14)])
            assert paving.intersection(walk).area < 0.005
            assert paving.buffer(0.001).covers(edge)

            # A face spanning the driveway would hide the descending lane.
            tri = v[faces[:, :3], :2]
            lo, hi = np.asarray(concert.CUT.bounds).reshape(2, 2)
            near = (tri.max(axis=1) > lo).all(axis=1) & (tri.min(axis=1) < hi).all(axis=1)
            assert not sh.intersects(sh.polygons(tri[near]), concert.CUT.buffer(-0.002)).any()
            # Long flat chords must not fly above a dip, or cut through a hill.
            ids = faces[faces[:, 3] == meta["colors"].index("646e73"), :3]
            tri = v[ids, :2]
            z = level(grid, tri.reshape(-1, 2)).reshape(-1, 3)
            error = np.abs(z.mean(axis=1) - level(grid, tri.mean(axis=1)))
            # Neither curved crossing can have a missing patch, even when
            # the corresponding part of the paving has been cut away.
            lo, hi = np.asarray(ROUTE.bounds).reshape(2, 2)
            nearby = (tri.max(axis=1) > lo).all(axis=1) & (tri.min(axis=1) < hi).all(axis=1)
            asphalt = sh.union_all(sh.polygons(tri[nearby]), grid_size=0.0001)
            crossings = ROUTE.intersection(drive)
            assert len(sh.get_parts(crossings)) == 2
            assert crossings.difference(asphalt).area < 0.01
            print("Asphalt facets, p99 and max vertical error", len(ids), np.percentile(error, [99, 100]))
            assert np.percentile(error, 99) < 0.012 and error.max() < 0.05
assert not hall and not stairs and not expected and route_found and not frontage
assert split_approach == {slope.STAIRS, "paths/C10-C11"}
assert floors["block/C10 宿舍"] > floors["block/C12 宿舍"]
# Test the actual terrain on the two sides as well as the building metadata.
east_z, west_z = level(grid, np.array([[-465, 548], [-601, 570]]))
assert east_z > west_z
print("C10 north / C12 south ground", east_z, west_z)
# The field is fitted to the projected roadway stations. This checks
# preservation through gridding and export, not absolute survey accuracy.
samples = np.array(sorted((x, z) for _, x, y, z in rows if -618 < x < -420 and 553 < y < 559))
axis = roads[14][0]
projected = np.array([axis.interpolate(axis.project(sh.Point(x, 558))).coords[0] for x in samples[:, 0]])
heights = level(grid, projected)
assert len(samples) == 30 and (np.diff(heights) > 0).all()
assert max(abs(heights - samples[:, 1] - 0.5)) < 0.02
assert floors["block/C8 宿舍"] > floors["block/C10 宿舍"] > floors["block/C17 宿舍"]
assert floors["block/第一饭堂"] > floors["block/第二饭堂"] + 4
for lake in water.geoms:
    if lake.area > 10:
        assert np.ptp(level(grid, sh.get_coordinates(lake))) < 0.001
for i, (line, _) in enumerate([*roads, (slip, 9)]):
    xy = sh.get_coordinates(sh.line_interpolate_point(line, np.arange(0, line.length, 0.5)))
    grade = np.abs(np.diff(level(grid, xy))) / 0.5
    assert max(grade) < 0.1, (i, xy[grade.argmax()], max(grade))
    if i in (19, 20):
        ends = [line.intersection(sh.LineString([(x, 375), (x, 426)])) for x in (-516, -425)]
        rise = np.diff(level(grid, sh.get_coordinates(ends)))[0]
        print("Court lane", i, "model eastward rise over 91 m", round(rise, 3))
        assert 0 < rise < 91 * 0.06
print(len(roads) + 1, "road centrelines checked")
# These carriageway edges are independent of the centre lines used to build
# the gym fork. Check the rendered road footprint along the entire traces.
for ref in (61990, 61991, 61992):
    trace = sh.LineString(sheet_points(ref)).segmentize(0.5)
    miss = sh.distance(sh.points(sh.get_coordinates(trace)), drive.boundary).max()
    print(f"Gym fork vs road edge {ref}: max {miss:.3f} m")
    assert miss < 0.15, (ref, miss)
assert roads[9][0].distance(sh.Point(roads[10][0].coords[0])) < 0.001
print("Long wall edges checked", wall_count)
# Independent curb pairs and bend returns. 47820 ends inside the rounded
# junction, so allow more at that end than on the straight sections.
for refs, limit in (
    ((46927, 46929, 46931, 46977, 46979), .15),
    ((29922, 29923, 62074, 62082, 47819, 47274, 47344), .10),
    ((62076, 62083), .12),
    ((47820,), .40), ((25118,), .23), ((62051, 62052), .15),
):
    for ref in refs:
        edge = border if ref in (62051, 62052) else drive
        trace = sh.LineString(sheet_points(ref)).segmentize(.25)
        miss = sh.distance(sh.points(sh.get_coordinates(trace)), edge.boundary).max()
        print(f"Plan edge {ref}: max {miss:.3f} m")
        assert miss < limit, (ref, miss)
assert len(sh.get_parts(roads[16][0].intersection(roads[17][0]))) == 2
for node in (roads[17][0].coords[0], roads[17][0].coords[-1]):
    assert roads[16][0].distance(sh.Point(node)) < .001
residual = level(grid, pts[:, :2]) - pts[:, 2] - .5
print("Road field max sample residual", np.max(abs(residual)))
assert np.max(abs(residual)) < .22, rows[np.argmax(abs(residual))]
station = {r[0][16:23]: z for r, z in zip(rows, level(grid, pts[:, :2]))}
for start, end, delta in [
    ("1527241", "1528056", -2.51),
    ("1527400", "1527496", -0.70),
    ("1527546", "1527596", -0.09),
    ("1523031", "1523270", -1.79),
    ("1210416", "1210545", -3.04),
    ("1522355", "1523045", -1.86),
    ("1523045", "1523486", -3.06),
    ("1325026", "1325326", -1.47),
    ("1325326", "1325556", 2.74),
    ("1349499", "1348531", -2.69),
]:
    change = station[end] - station[start]
    print(start, end, round(change, 2))
    assert abs(change - delta) < 0.25
