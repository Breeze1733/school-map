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
from terrain import roads, slip, water, drive
from residence_site import CLEAR, ROUTE, PORTAL_Y, PAVING, DOOR, RETURNS, CENTRES, EDGES, SOUTH, NORTH
from entrances import entries, CURB
import concert
import residence_slope as slope
import residence_fronts as fronts
import shapely as sh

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
    expected = {e.layer: e for e in entries}
    assert set(data["thresholds"]) == set(expected) | {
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
    hall = {"site/音乐厅坡道", "block/音乐厅"}
    for key, instances in meta["instances"].items():
        if key.startswith("trees/"):
            assert not any(concert.NO_TREES.contains(sh.Point(x, y)) for x, y, *_ in instances)
    route_found = False
    split_approach = set()
    frontage = {fronts.C4, fronts.D5, fronts.RAMP, "paths/D5车道"}
    for name, n, nf in meta["mesh"]:
        v = np.frombuffer(f.read(n * 12), "<f4").reshape(-1, 3)
        faces = np.frombuffer(f.read(nf * 16), "<u4").reshape(-1, 4)
        if name in wings:
            starts, pads = np.asarray(wings[name]).T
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
            datum = data["thresholds"][name]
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
        if name == "street":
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
east, west = level(grid, np.array([[-465, 548], [-601, 570]]))
assert east > west
print("C10 north / C12 south ground", east, west)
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
