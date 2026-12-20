"""Re-register selected carriageways; retain control points at the boundary of the survey."""

from studio import *

source = [(L(p), w) for p, w in json.loads(Path("source/map-streets.json").read_text())]


def combine(roads):
    previous = list(roads)

    def splice(i, j):
        a, b = previous[i][0], source[j][0]
        start, end = (Point(a.coords[k]) for k in (0, -1))
        section = substring(b, b.project(start), b.project(end))
        ps = list(section.coords)
        if Point(ps[0]).distance(start) > 12 or Point(ps[-1]).distance(end) > 12:
            return
        out = [start.coords[0]]
        for p in ps:
            if min(dist(p, start.coords[0]), dist(p, end.coords[0])) < 9:
                continue
            out.append(p)
        out.append(end.coords[0])
        roads[i] = (L(out), previous[i][1])

    splice(5, 0)
    for i, j in [
        (6, 1),
        (7, 6),
        (8, 2),
        (9, 3),
        (10, 18),
        (11, 10),
        (12, 20),
        (13, 5),
        (14, 4),
        (15, 17),
        (16, 7),
        (17, 21),
        (18, 22),
        (19, 26),
        (20, 27),
        (21, 28),
        (22, 23),
        (23, 29),
        (24, 9),
        (25, 8),
        (27, 35),
        (28, 36),
        (29, 32),
        (30, 33),
    ]:
        g, w = source[j]
        if i == 23:
            g = substring(g, 0, g.project(sh.ops.nearest_points(g, roads[4][0])[0]))
        if i in [7, 8]:
            g = substring(g, g.project(Point(previous[i][0].coords[0])), g.length)
        roads[i] = (g, w)
    for j in (24, 25, 30, 34):
        roads.append(source[j])
    for i, k, j in [
        (7, 0, 0),
        (7, -1, 5),
        (8, 0, 0),
        (8, -1, 6),
        (9, 0, 5),
        (9, -1, 6),
        (10, 0, 9),
        (10, -1, 6),
        (11, 0, 8),
        (11, -1, 6),
        (12, 0, 8),
        (12, -1, 8),
        (13, 0, 2),
        (13, -1, 7),
        (14, 0, 1),
        (14, -1, 7),
        (15, 0, 2),
        (15, -1, 6),
        (16, 0, 6),
        (16, -1, 15),
        (19, 0, 1),
        (19, -1, 7),
        (20, -1, 7),
        (21, 0, 13),
        (21, -1, 2),
        (22, 0, 14),
        (22, -1, 7),
        (23, 0, 6),
        (24, 0, 6),
        (25, 0, 6),
        (27, -1, 6),
        (28, -1, 6),
        (29, 0, 6),
    ]:
        g, w = roads[i]
        other = roads[j][0]
        ps = list(g.coords)
        ps[k] = other.interpolate(other.project(Point(ps[k]))).coords[0]
        roads[i] = (L(ps), w)
    # Maintain the approach from the loop to B2. The other carriageway follows its courtyard.
    for i in (29, 30):
        g, w = roads[i]
        p = list(g.coords)
        if i == 29:
            p.append(roads[3][0].interpolate(roads[3][0].project(Point(p[-1]))).coords[0])
        else:
            p.insert(0, roads[3][0].interpolate(roads[3][0].project(Point(p[0]))).coords[0])
        roads[i] = (L(p), w)
    # Fit the western bend, preserving the two shared intersection points.
    g, w = roads[1]
    controls = source[12][0]
    points = []
    for s in np.linspace(0, g.length, 150):
        a = g.interpolate(s)
        b = controls.interpolate(controls.project(a))
        weight = max(0, min(1, s / 24, (g.length - s) / 8, (5 - b.distance(a)) / 2.5))
        points.append((a.x + (b.x - a.x) * weight, a.y + (b.y - a.y) * weight))
    roads[1] = (L(points).simplify(0.035), w)
    # Keep the original approach lanes on either side of the five lawns.
    for i, k, j in [(32, 0, 14), (32, -1, 31), (33, 0, 9), (30, -1, 17), (26, -1, 3)]:
        g, w = roads[i]
        target = roads[j][0]
        pts = list(g.coords)
        pts[k] = target.interpolate(target.project(Point(pts[k]))).coords[0]
        roads[i] = (L(pts), w)


def shore_walk(water):
    # Fit only the dashes tangent to the east-bank path, excluding neighbouring access lanes.
    old = L(json.loads(Path("source/map-walk.json").read_text())[::-1])
    anchors = []
    for i, dash in chains("自编-道路中线"):
        p = dash.centroid
        if dash.length < 1.32 or p.distance(old) > 5.5:
            continue
        t = old.project(p)
        u = old.interpolate(max(0, t - 3))
        v = old.interpolate(t + 3)
        dx, dy = (v.x - u.x, v.y - u.y)
        n = hypot(dx, dy)
        a, b = dash.coords[0], dash.coords[-1]
        if abs((b[0] - a[0]) * dy - (b[1] - a[1]) * dx) > n * dash.length * 0.32:
            continue
        for pt in (Point(a), p, Point(b)):
            s = old.project(pt)
            z = old.interpolate(s)
            anchors.append((s, ((pt.y - z.y) * dx - (pt.x - z.x) * dy) / n))
    times, diffs = np.array(anchors).T
    valid = water.buffer(2.72)
    coords = []
    for t in np.linspace(0, old.length, 245):
        p = old.interpolate(t)
        u = old.interpolate(max(0, t - 3))
        v = old.interpolate(t + 3)
        dx, dy = (v.x - u.x, v.y - u.y)
        n = hypot(dx, dy)
        w = np.maximum(0, 1 - np.abs(times - t) / 11) ** 2
        d = np.dot(w, diffs) / max(0.36, w.sum()) * min(1, t / 8, (old.length - t) / 8)
        for f in [1, 0.75, 0.5, 0.25, 0]:
            pt = (p.x - dy / n * d * f, p.y + dx / n * d * f)
            if not valid.contains(Point(pt)):
                break
        coords.append(pt)
    return L(coords).simplify(0.07)
