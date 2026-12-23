"""Screen the delivered mesh against plan traces. Outliers require visual review.

Run from the project root with python study/campusaudit.py tmp/audit [campus.gz].
An optional older archive is for geometry comparisons only. Annotations and
wing control counts always describe the current source files.
Coordinates, offsets and lengths are local metres. Candidate matches are not truth labels.
"""
import base64
import csv
import gzip
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, ".")
sys.path.insert(0, "tools/deps")
import numpy as np
import shapely as sh

from calibrate import labels
from grades import level
from terrain import roads, slip, border, drive, water, shape, chain, chains, routes
from concert import OUTLINE


def write(folder, name, rows):
    with (folder / (name + ".csv")).open("w", newline="", encoding="utf-8-sig") as out:
        writer = csv.DictWriter(out, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)
    print(name, len(rows))


def building_plans():
    plans = {}
    for letter, ids in (
        ("A", [63932, 63933, 63934, (63829, 63831), 30397]),
        ("B", [63796, 63791, 63797, 63838, 63798, 63839, 63799, 63840, 63808,
               (63809, 63818), (63819, 63828), (22268, 22270), (22263, 22265)]),
        ("C", [(63895, 63897), 63898, (63891, 63894), 63890, (63886, 63889), (63880, 63882),
               (63883, 63885), 63879, 63924, (63876, 63878), 63875, 63869, 63868, 63867, 63866,
               (63870, 63872), 63873]),
        ("D", [63745, 63748, 63747, 63746, 63749]),
        ("E", [22335, 22337, 22336]),
        ("仁厚里", range(36159, 36166)),
    ):
        plans.update({letter + str(i): ref for i, ref in enumerate(ids, 1)})
    plans.update(交流中心=63751, 医保中心=63943, 第二冷站=63925, 学生服务中心=63864, 生活区商铺=63865,
                 生活区配楼=63929, 西门服务楼=63750, 第一饭堂=(63848, 63863), 第二饭堂=63947,
                 游泳场配楼=(63752, 63757), 学术大讲堂=(63801, 63807), 体育馆=63789)
    result = {k: (str(v), chain(*v) if isinstance(v, tuple) else shape(v)) for k, v in plans.items()}
    result["图书馆"] = ("63763-76 + 63843-47", chain(63763, 63776).union(chain(63843, 63847)))
    result["音乐厅"] = ("63778-87 + link", OUTLINE)
    result["铭石"] = ("48955", shape(48955))
    sites = json.loads(Path("source/worksites.json").read_text("utf8"))
    for k, label in (("centerWest", "西"), ("centerEast", "东")):
        result[f"一站式学生社区{label}栋（在建）"] = ("site " + k, sh.Polygon(sites[k]))
    return result


# Independent ground contours. Some plans give a single composite base or
# only a site boundary. Do not compare one wing with the entire compound.
BASES = {}
for prefix, ids in (
    ("B", [22224, 22219, 22225, 22262, 22226, 22261, 22227, 22260,
           22235, (22236, 22245), (22246, 22255), (22268, 22270), (22263, 22265)]),
    ("C", [(22319, 22321), 22332, (22316, 22318), 22315, (22312, 22314),
           (22306, 22308), (22309, 22311), 22305, 22322, (22302, 22304),
           (22300, 22301), 22333, 22296, 22295, 22330, (22297, 22299), 22331]),
    ("D", [22271, 22273, 22274, 22272, 22275]),
    ("E", [22335, 22337, 22336]),
):
    BASES.update({prefix + str(i): ref for i, ref in enumerate(ids, 1)})
BASES.update(交流中心=22180, 医保中心=22328, 第二冷站=22323, 学生服务中心=22293,
             生活区商铺=22294, 生活区配楼=22327, 西门服务楼=22277, 第一饭堂=(22278, 22292),
             第二饭堂=22276, 游泳场配楼=(22181, 22186), 学术大讲堂=(22228, 22234),
             体育馆=22334, 图书馆=(22187, 22217))
COMPOSITE = dict(A1="22256", A2="22256", A3="22256", A4="22257–59", A5="22257–59")


def annotations():
    """Text centres, not building centroids. Leave ambiguous associations visible."""
    words = json.loads(Path("source/building-levels.json").read_text("utf8"))
    homes = json.loads(Path("source/residences.json").read_text("utf8"))["WINGS"]
    return words, homes


def controls(key, plan, words, homes):
    if key in BASES:
        ref = BASES[key]
        base = chain(*ref) if isinstance(ref, tuple) else shape(ref)
        info = dict(base_ref=str(ref), base_area=base.area,
                    base_vs_plan=base.symmetric_difference(plan).area)
    else:
        info = dict(base_ref=COMPOSITE.get(key, "—"))
    if key.startswith("C") and key[1:] in homes:
        info["wing_floors"] = "/".join(str(w[4]) for w in homes[key[1:]])
    cues = []
    if plan is not None and not key.startswith("一站式"):
        near = plan.buffer(3 if key in ("A1", "A2", "A3") else 2)
        for x, y, s in words:
            if near.covers(sh.Point(x, y)):
                if key == "A4" and s == "12层":
                    continue
                cues.append((x, y, s))
            elif key == "A5" and s == "H=53.75" and 25 < x < 30:
                cues.append((x, y, s))
    info["plan_text"] = " ".join(sorted({s for x, y, s in cues}))
    info["anchors"] = " ".join(f"{s}@{x},{y}" for x, y, s in cues)
    return info, cues


def cue_sections(name, tri, normals, cues):
    # Sample horizontal surfaces at the actual text anchors. A label can
    # fall in a court or straddle two wings. Never impute a level there.
    z = tri[:, :, 2]
    keep = (np.ptp(z, axis=1) < .005) & (normals[:, 2] > .3) & (z.min(axis=1) > 1)
    xy = tri[keep, :, :2]
    heights = z[keep, 0]
    lo, hi = xy.min(axis=1), xy.max(axis=1)
    for x, y, text in cues:
        near = ((lo <= [x, y]) & (hi >= [x, y])).all(axis=1)
        inside = sh.covers(sh.polygons(xy[near]), sh.Point(x, y))
        slabs = np.unique(heights[near][inside].round(2))
        yield dict(name=name, x=x, y=y, cue=text, flat_z=" ".join(f"{s:g}" for s in slabs))


def resolved_outline(key, plan):
    if key == "A4":
        # Compound on the sheet includes A5, the light well and the
        # explicitly marked west court. Keep the raw comparison too.
        court = sh.Polygon([(-45, 425.75), (-45, 435.1), (-40.3, 439.2),
                            (-30.8, 439.2), (-30.8, 425.75)])
        return plan.difference(shape(30397).union(shape(30001)).union(court))
    if key == "交流中心":
        for ref in (40463, 40464):
            stroke = sh.union_all([sh.Polygon(t) for t in routes[ref]])
            plan = plan.difference(sh.Polygon(stroke.interiors[0]))
    return plan


def elevation_profile(tri, normals):
    # Slab surfaces, not necessarily exposed. Exclude thin fascia tops.
    z = tri[:, :, 2]
    mask = (np.ptp(z, axis=1) < .005) & (z.min(axis=1) > 2) & (normals[:, 2] > .3)
    heights, inverse = np.unique(z[mask, 0].round(2), return_inverse=True)
    area = np.bincount(inverse, weights=normals[mask, 2] * .5)
    return " ".join(f"{heights[j]:g}/{area[j]:.0f}" for j in np.argsort(-area)[:16] if area[j] > 5)


def perimeter(grid, geometry):
    xy = sh.get_coordinates(sh.segmentize(geometry.boundary, .5))
    heights = level(grid, xy)
    return dict(samples=len(xy), ground_min=heights.min(), ground_max=heights.max())


def buildings(f, meta, grid, sections):
    plans = building_plans()
    words, homes = annotations()
    grade = meta["grade"]
    rows = []
    for name, n, count in meta["mesh"]:
        if not name.startswith(("block/", "gate/")):
            f.seek(n * 12 + count * 16, 1)
            continue
        v = np.frombuffer(f.read(n * 12), "<f4").reshape(-1, 3).astype(float)
        faces = np.frombuffer(f.read(count * 16), "<u4").reshape(-1, 4)
        ix = faces[:, :3]
        key = name.split("/")[1].split()[0]
        ref, plan = plans.get(key, ("unpaired", None))
        tri = v[ix]
        normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        # Broad surfaces can include canopies and open links. Keep their
        # excess separate from missing roof coverage and the wall checks.
        high = (tri[:, :, 2].min(1) > 3) & (normals[:, 2] > 0.3)
        if key == "铭石":
            # Isolate the stone from the adjacent fence and planting.
            high = (faces[:, 3] == meta["colors"].index("c6b59e")) & (abs(normals[:, 2]) > .0001)
        roof = sh.union_all(sh.polygons(tri[high, :, :2]), grid_size=0.01)
        metrics = dict(plan_area="", outside="", missing="", over_drive="", over_water="")
        if plan is not None:
            metrics.update(plan_area=plan.area, outside=roof.difference(plan).area,
                           missing=plan.difference(roof).area, over_drive=roof.intersection(drive).area,
                           over_water=roof.intersection(water).area)
            outline = resolved_outline(key, plan)
            metrics.update(adjusted_missing=outline.difference(roof).area,
                           adjusted_outside=roof.difference(outline).area,
                           dx=roof.centroid.x - outline.centroid.x, dy=roof.centroid.y - outline.centroid.y,
                           holes=sum(len(g.interiors) for g in sh.get_parts(plan)))
        metrics.update(perimeter(grid, roof))
        info, cues = controls(key, plan, words, homes)
        metrics.update(info)
        sections.extend(cue_sections(name, tri, normals, cues))
        metrics.update(roof_area=roof.area, roof_x=roof.centroid.x, roof_y=roof.centroid.y,
                       bounds=" ".join(f"{p:.2f}" for p in roof.bounds),
                       slabs_z_area=elevation_profile(tri, normals))
        # Mirror app.js. Probe long bottom edges of walls, including midspan.
        z = v[:, 2]
        ground = level(grid, v[:, :2])
        floor = grade["floors"].get(name, ground)
        world = z + ground + (floor - ground) * z.clip(0, 1)
        if name in grade["wings"]:
            starts, floors = np.array(grade["wings"][name]).T
            slab = floors[np.searchsorted(starts, np.arange(n), side="right") - 1]
            world = z + np.where(z <= .061, np.minimum(ground, slab) - .2, slab)
        if name == "block/学术大讲堂":
            entry = grade["lectureEntry"]
            world[entry["start"]:] = z[entry["start"]:] + entry["base"]
        base = floors if name in grade["wings"] else np.atleast_1d(floor)
        metrics.update(base_min=base.min(), base_max=base.max(), peak=z.max(),
                       foot_min="", foot_max="")
        foot = (abs(normals[:, 2]) < .0001) & (tri[:, :, 2].max(1) > 2)
        bottom = tri[:, :, 2] <= .25
        foot &= bottom.sum(1) == 2
        edges = ix[foot][bottom[foot]].reshape(-1, 2)
        edges = edges[np.linalg.norm(v[edges[:, 0], :2] - v[edges[:, 1], :2], axis=1) > 1]
        gap = location = ""
        if len(edges):
            xyz = np.column_stack((v[:, :2], world))
            samples = np.linspace(xyz[edges[:, 0]], xyz[edges[:, 1]], 41).reshape(-1, 3)
            delta = samples[:, 2] - level(grid, samples[:, :2])
            metrics.update(foot_min=delta.min(), foot_max=delta.max())
            gap = round(delta.max(), 3)
            location = tuple(samples[delta.argmax(), :2].round(2).tolist())
        rows.append(dict(name=name, ref=ref, x=round(np.median(v[:, 0])), y=round(np.median(v[:, 1])),
                         top=round(world.max(), 1), span=round(max(np.ptp(v[:, :2], axis=0))),
                         wall_edges=len(edges), high_foot=gap, at=location, **metrics))
    assert len(rows) == 68
    assert {row["name"].split("/")[1].split()[0] for row in rows} == set(plans) | {"仁厚里休闲空间"}
    return rows


def trace_index(keys):
    ids, segs = [], []
    for key in keys:
        for ref, line in chains(key):
            for a, b in zip(line.coords, list(line.coords)[1:]):
                if a != b:
                    ids.append(ref)
                    segs.append((a, b))
    return np.array(ids), sh.STRtree(sh.linestrings(segs))


def network(grid):
    # Match every metre of each road, including both offsets. Refuse
    # distant, strongly oblique and endpoint-only matches at junctions.
    sources = [
        ("axis", ["大市政-中心线", "00-6月8日调整后道路中心线", "自编-道路中线", "T-道路中心线"]),
        ("kerb", ["路边线", "道路边线", "ROAD2"]), ("walk", ["人行道边线", "ROAD2"])
    ]
    indices = {key: trace_index(names) for key, names in sources}
    rows, traces = [], []
    for i, ((g, width), label) in enumerate(zip([*roads, (slip, 9)], [*labels, "甲工路分流"])):
        t = np.linspace(0, g.length, int(np.ceil(g.length)) + 1)
        pts = sh.get_coordinates(sh.line_interpolate_point(g, t))
        vec = np.diff(pts, axis=0)
        vec /= np.maximum(np.linalg.norm(vec, axis=1)[:, None], 1e-8)
        normal = np.column_stack((-vec[:, 1], vec[:, 0]))
        mid = (pts[1:] + pts[:-1]) / 2
        turn = np.arccos((vec[1:] * vec[:-1]).sum(1).clip(-1, 1))
        row = dict(road=i, label=label, length=round(g.length), width=width,
                   grade=round(np.max(abs(np.diff(level(grid, pts)) / np.diff(t))), 4),
                   bend_deg=round(np.degrees(turn.max()), 1), bend_xy=pts[1:][turn.argmax()].round(1).tolist())
        for key, (ids, tree) in indices.items():
            for sign in ([0] if key == "axis" else [-1, 1]):
                p = mid + normal * sign * (width / 2 + ((3 if i == 9 else 2.58) if key == "walk" else 0))
                hit = sh.points(p)
                valid = np.ones(len(hit), bool)
                if sign:
                    # Skip merged road interiors where an offset is not a curb.
                    shape0 = drive if key == "kerb" else border
                    valid = ~sh.contains_xy(shape0, *(p + normal * sign * .2).T)
                a, b = tree.query(hit, predicate="dwithin", distance=6)
                geom = tree.geometries[b]
                ends = sh.get_coordinates(geom).reshape(-1, 2, 2)
                uv = ends[:, 1] - ends[:, 0]
                unit = uv / np.linalg.norm(uv, axis=1)[:, None]
                good = valid[a] & (abs((unit * vec[a]).sum(1)) > .94)
                good &= ((p[a] - ends[:, 0]) * uv).sum(1) >= 0
                good &= ((p[a] - ends[:, 1]) * uv).sum(1) <= 0
                a, b = a[good], b[good]
                d = sh.distance(hit[a], tree.geometries[b])
                order = np.argsort(d)
                _, k = np.unique(a[order], return_index=True)
                k = order[k]
                tag = key + ("_left" if sign > 0 else "_right" if sign else "")
                row[tag + "_coverage"] = round(len(k) / len(p), 3)
                row[tag + "_p95"] = round(np.percentile(d[k], 95), 2) if len(k) else ""
                for ref in np.unique(ids[b[k]]):
                    js = k[ids[b[k]] == ref]
                    worst = js[d[js].argmax()]
                    traces.append(dict(road=i, side=tag, ref=ref, samples=len(js),
                                       median=round(np.median(d[js]), 3), peak=round(d[worst], 3),
                                       at=p[a[worst]].round(2).tolist()))
        rows.append(row)
    return rows, traces


def junctions(grid):
    """All pairwise crossings and near misses, including the separate slip."""
    rows = []
    links = [*roads, (slip, 9)]
    for i, (a, w) in enumerate(links):
        for j, (b, width) in enumerate(links[:i]):
            if a.distance(b) > (w + width) / 2 + 5.16:
                continue
            # A pair can meet more than once, e.g. at both R17 forks.
            contacts = [g for g in sh.get_parts(a.intersection(b)) if not g.is_empty]
            if not contacts:
                contacts = [sh.shortest_line(a, b)]
            for contact in contacts:
                p = contact.centroid
                zone = p.buffer(max(w, width) / 2 + 12)
                row = dict(road=i, other=j, x=round(p.x, 2), y=round(p.y, 2),
                           axis_gap=round(a.distance(b), 3))
                # Sample real dissolved contours, including corner returns
                # where the two straight offsets disappear into the road.
                for key, surface in (("kerb", drive), ("walk", border)):
                    lines = sh.get_parts(surface.boundary.intersection(zone))
                    xy = [sh.get_coordinates(g.segmentize(.5)) for g in lines if g.length > .1]
                    if not xy:
                        continue
                    steps = np.vstack([np.stack((q[:-1], q[1:]), axis=1) for q in xy])
                    h = level(grid, steps.reshape(-1, 2)).reshape(-1, 2)
                    dz = abs(h[:, 1] - h[:, 0])
                    idx = dz.argmax()
                    row[key + "_rise"] = round(dz[idx], 3)
                    row[key + "_at"] = steps[idx, 0].round(2).tolist()
                rows.append(row)
    return rows


def residuals(grid):
    rows = []
    for source in ("road", "residence"):
        for sid, x, y, z in json.loads(Path(f"source/{source}-levels.json").read_text()):
            pt = sh.Point(x, y)
            dist, road = min((g.distance(pt), i) for i, (g, w) in enumerate(roads))
            err = level(grid, np.array([[x, y]]))[0] - z - .5
            rows.append(dict(source=source, sid=sid, x=x, y=y, z=z, road=road,
                             distance=round(dist, 2), raw=round(err, 4)))
    north = [r for r in rows if r["sid"][16:20] == "1257"]
    offset = np.mean([r["raw"] for r in north])
    for r in rows:
        r["relative"] = round(r["raw"] - (offset if r["sid"][16:20] == "1257" else 0), 4)
    return rows


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    with gzip.open(sys.argv[2] if len(sys.argv) > 2 else "web/campus.gz", "rb") as f:
        meta = json.loads(f.read(struct.unpack("<I", f.read(4))[0]))
        grade = meta["grade"]
        grid = np.frombuffer(base64.b64decode(grade["cm"]), "<u2").reshape(grade["ny"], grade["nx"]) * .01
        sections = []
        write(folder, "buildings", buildings(f, meta, grid, sections))
        write(folder, "sections", sections)
    links, matches = network(grid)
    write(folder, "roads", links)
    write(folder, "traces", matches)
    write(folder, "junctions", junctions(grid))
    write(folder, "levels", residuals(grid))

