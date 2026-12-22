"""Metric mesh toolkit. XY east/north in metres, +Z up. One asset per independent part."""

from sheet import *
import mapbox_earcut as ear
import random, struct, gzip
from collections import defaultdict
from shapely.geometry.polygon import orient
from shapely.ops import substring  # noqa: F401 - re-exported to geometry modules

rng = random.Random(93172)
materials = []


def paint(c):
    if c not in materials:
        materials.append(c)
    return materials.index(c)


def join(seq):
    return sh.union_all(list(seq), grid_size=0.012)


def parts(g):
    if g.is_empty:
        return
    if g.geom_type == "Polygon":
        if g.area > 0.001:
            yield orient(g, 1)
    else:
        for p in getattr(g, "geoms", ()):
            yield from parts(p)


def xy(x, y, t):
    c, s = cos(t), sin(t)
    return x * c - y * s, x * s + y * c


def rect(x, y, w, d, t=0):
    return P(
        [
            (x + a, y + b)
            for a, b in (
                xy(u, v, t) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
            )
        ]
    )


def disk(x, y, r, n=12):
    return Point(x, y).buffer(r, quad_segs=n)


def curve(pts, k=2):
    for _ in range(k):
        pts = (
            [pts[0]]
            + [
                (x * f + u * (1 - f), y * f + v * (1 - f))
                for (x, y), (u, v) in zip(pts, pts[1:])
                for f in (0.75, 0.25)
            ]
            + [pts[-1]]
        )
    return L(pts).simplify(0.064)


def ease(p, r):
    return p.buffer(r).buffer(-2 * r).buffer(r).simplify(0.07)


def arc(x, y, r, R, a, b, n=None):
    t = np.linspace(a, b, n or max(4, int(abs(b - a) * R / 1.55)))
    return P([(x + d * cos(q), y + d * sin(q)) for d, z in ((R, t), (r, t[::-1])) for q in z]).buffer(0)


def mix(a, b, f):
    return tuple(x * (1 - f) + y * f for x, y in zip(a, b))


def line(g, w):
    return g.buffer(w / 2, quad_segs=4, cap_style="flat", join_style="round")


def chain(a, b):
    chain = list(routes[a][0])
    for i in range(a + 1, b + 1):
        q = points(i)
        if dist(chain[-1], q[-1]) < dist(chain[-1], q[0]):
            q = q[::-1]
        chain.extend(q)
    return P(chain).buffer(0).simplify(0.15)


def sides(p):
    for g in parts(p):
        for inner, ring in enumerate([g.exterior, *g.interiors]):
            vs = list(ring.coords)
            for (x, y), (u, v) in zip(vs, vs[1:]):
                d = hypot(u - x, v - y)
                if d > 0.035:
                    yield ((x + u) / 2, (y + v) / 2, atan2(v - y, u - x), d, inner)


layers3 = {}
instances = defaultdict(list)
blocks = []
ground_keep = []
tags = {}


class Mesh:
    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        if name in layers3:
            raise ValueError(name)
        layers3[name] = self

    def inst(self, x, y, z, s=1, a=0, h=None):
        instances[self.name].append((x, y, z, a, s, s if h is None else h))

    def add(self, v, faces, c):
        base = len(self.v)
        self.v.extend(v)
        k = paint(c)
        for f in faces:
            for i in range(2, len(f)):
                self.f.append((f[0] + base, f[i - 1] + base, f[i] + base, k))

    def quad(self, a, b, c, d, tone):
        self.add((a, b, c, d), [(0, 1, 2, 3)], tone)

    def cuboid(self, x, y, z, w, d, h, c, t=0):
        cs, sn = cos(t), sin(t)
        u, v = cs * w * 0.5, sn * w * 0.5
        a, b = -sn * d * 0.5, cs * d * 0.5
        self.add(
            [
                (X, Y, Z)
                for Z in (z, z + h)
                for X, Y in [
                    (x - u - a, y - v - b),
                    (x + u - a, y + v - b),
                    (x + u + a, y + v + b),
                    (x - u + a, y - v + b),
                ]
            ],
            faces6,
            c,
        )

    def beam(self, A, B, r, R, c, n=8):
        dx, dy, dz = (b - a for a, b in zip(A, B))
        q = atan2(dy, dx)
        t = atan2(hypot(dx, dy), dz)
        u, v = cos(q), sin(q)
        h, k = cos(t), sin(t)
        verts = []
        for p, d in [(A, r), (B, R)]:
            for i in range(n):
                a = cos(i * tau / n) * d
                b = sin(i * tau / n) * d
                verts.append((p[0] + a * u * h - b * v, p[1] + a * v * h + b * u, p[2] - a * k))
        self.add(
            verts, [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)] + [tuple(range(n, 2 * n))], c
        )

    def pipe(self, ps, r, c, n=6):
        for a, b in zip(ps, ps[1:]):
            self.beam(a, b, r, r, c, n)

    def skin(self, g, z, c, base=None, side=None):
        for p in parts(g):
            v = []
            ends = []
            quads = []
            for ring in [p.exterior, *p.interiors]:
                start = len(v)
                v.extend(list(ring.coords)[:-1])
                end = len(v)
                ends.append(end)
                if base is not None:
                    quads.extend((j, j + 1 if j + 1 < end else start) for j in range(start, end))
            if len(v) < 3:
                continue
            idx = (
                ear.triangulate_float64(np.array(v), np.array(ends, dtype=np.uint32)).reshape(-1, 3).tolist()
            )
            top = [(x, y, z(x, y) if callable(z) else z) for x, y in v]
            self.add(top, idx, c)
            if base is not None:
                m = len(v)
                start = len(self.v) - m
                self.v.extend((x, y, base) for x, y in v)
                k = paint(side or c)
                # Keep the face type discontinuous at a roof/wall boundary. Interpolating
                # numeric material IDs would turn the middle of a wall into a mesh screen.
                wall = start
                if side and side != c:
                    wall = len(self.v)
                    self.v.extend(self.v[start : start + 2 * m])
                for a, b in quads:
                    a += wall
                    b += wall
                    self.f.extend(((a + m, b + m, b, k), (a + m, b, a, k)))
                k = paint(c)
                self.f.extend((a + m + start, d + m + start, b + m + start, k) for a, b, d in idx)

    def frame(self, x, y, t):
        u, v = cos(t), sin(t)

        def B(i, j, z, w, d, h, c, twist=0):
            self.cuboid(x + u * i - v * j, y + v * i + u * j, z, w, d, h, c, t + twist)

        return B


faces6 = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def save(path="web/campus.gz", *, levels=None):
    meta = []
    body = bytearray()
    for n, m in layers3.items():
        if not m.f:
            continue
        vs = np.array(m.v, "<f4")
        fs = np.array(m.f, "<u4")
        if levels is not None and not hasattr(m, "sprays"):
            from grades import conform

            vs, fs = conform(levels[0], n, vs, fs)
        assert np.isfinite(vs).all() and fs[:, :3].max() < len(vs), n
        meta.append((n, len(vs), len(fs)))
        body.extend(vs.tobytes())
        body.extend(fs.tobytes())

    def rnd(v):
        return round(float(v), 4)

    desc = dict(
        mesh=meta,
        colors=materials,
        sprays={n: m.sprays for n, m in layers3.items() if hasattr(m, "sprays")},
        instances={n: [list(map(rnd, row)) for row in group] for n, group in instances.items()},
        tags=tags,
    )
    if levels is not None:
        desc["grade"] = levels[1]
    hdr = json.dumps(desc, ensure_ascii=False, separators=(",", ":")).encode()
    hdr += b" " * (-len(hdr) % 4)
    with (
        open(path, "wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=5, mtime=0) as f,
    ):
        f.write(struct.pack("<I", len(hdr)))
        f.write(hdr)
        f.write(body)
    print(
        len(meta),
        "meshes",
        len(materials),
        "finishes",
        sum(f for n, v, f in meta),
        "faces",
        sum(map(len, instances.values())),
        "instances",
        flush=True,
    )
    if Path("study").is_dir():
        Path("study/layers.txt").write_text(
            "\n".join(f"{n} {f} {len(instances.get(n, []))}" for n, v, f in meta), encoding="utf8"
        )
