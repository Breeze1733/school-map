"""South gate. Survey sheet 48955–63 and official campus album 8512."""

from terrain import *
from shapely.affinity import scale

glyph = {
    k: sh.from_wkb(v)
    for k, v in json.loads(Path("source/inscriptions.json").read_text(encoding="utf8")).items()
}


def letter(c, x, y, w, h):
    return translate(scale(glyph[c], w, h, origin=(0, 0)), x, y)


def place(m, start, fn):
    m.v[start:] = [fn(*p) for p in m.v[start:]]


def entry(plant):
    m = Mesh("gate/铭石")
    B = m.frame(0, 0, A)
    rng = random.Random(32)
    V = -0.56

    def loc(u, v, h):
        return (*xy(u, v + V, A), h)

    pad = axial(box(332, -28.6, 366, 27.5)).buffer(-4.4).buffer(4.4)
    m.skin(pad, 0.19, "ddd7ca", -0.03)
    turf = pad.buffer(-1.65).difference(axial(box(352, -6.5, 367, 5.4)))
    m.skin(turf, 0.28, "668743", 0.19)
    for j in range(4):
        u = 363.91 - j * 1.52
        h = 0.22 + j * 0.176
        B(u, V, 0.08, 1.53, 11.95, 0.0 + h - 0.08, "d6d1c3")
        B(u + 0.723, V, h, 0.08, 11.95, 0.013, "a6a192")
        for i in range(-5, 6):
            B(u, V + i, h, 1.49, 0.011, 0.005, "a9a698")
    B(355.9, V, 0.11, 6.71, 11.95, 0.638, "dfdace")
    for s in [-1, 1]:
        B(358.8, V + 6.1 * s, 0.17, 11.35, 0.28, 0.51, "67813a")

    # The front is cut out around each stroke, with the red paint recessed 24 mm.
    def face(v, z, d):
        return loc(357.49 - 0.094 * (z - 1) + d, v, z)

    edge = [
        (-3.07, 0.79),
        (-3.23, 1.22),
        (-3.5, 2.15),
        (-3.47, 2.8),
        (-3.14, 3.09),
        (-2.74, 3.2),
        (-1.86, 3.28),
        (-1.25, 3.55),
        (-0.47, 3.71),
        (0.57, 3.57),
        (1.46, 3.36),
        (2.18, 3.22),
        (2.74, 3.01),
        (3.14, 2.11),
        (3.46, 1.61),
        (3.48, 1.08),
        (3.51, 0.79),
        (1.83, 0.79),
        (-1, 0.79),
    ]
    q = curve([edge[-1], *edge, edge[0]], 2)
    facepoly = P(q.coords).buffer(0)
    bounds = [
        (269, 289, 344, 388),
        (363, 297, 425, 375),
        (442, 302, 496, 370),
        (512, 317, 564, 366),
        (567, 305, 628, 373),
        (636, 290, 689, 384),
    ]
    ink = sh.union_all(
        [
            letter(c, (x - 493) / 75, 0.816 + (451 - Y) / 75, (X - x) / 75, (Y - y) / 75)
            for c, (x, y, X, Y) in zip("华南理工大学", bounds)
        ]
    )
    assert facepoly.contains(ink)
    granite = "c6b59e"
    start = len(m.v)
    m.skin(facepoly.difference(ink), 0, granite)
    m.skin(ink, -0.024, "c10c24")
    place(m, start, face)
    for g in parts(ink):
        for ring in (g.exterior, *g.interiors):
            for p, r in zip(ring.coords, list(ring.coords)[1:]):
                m.quad(face(*p, 0), face(*r, 0), face(*r, -0.024), face(*p, -0.024), "781224")
    prev = [face(*p, 0) for p in facepoly.exterior.coords[:-1]]
    for d, s, t, noise in [
        (-0.18, 1.019, 1.042, 0.044),
        (-0.65, 1.025, 1.089, 0.075),
        (-1.34, 0.975, 1.01, 0.11),
        (-1.78, 0.86, 0.92, 0.07),
        (-1.95, 0.56, 0.68, 0.051),
    ]:
        cur = [
            face(
                v * s + rng.uniform(-noise, noise),
                max(0.75, 0.84 + (z - 0.84) * t + rng.uniform(-noise, noise)),
                d + rng.uniform(-noise, noise),
            )
            for v, z in facepoly.exterior.coords[:-1]
        ]
        for i in range(len(cur)):
            m.quad(prev[i - 1], prev[i], cur[i], cur[i - 1], granite)
        prev = cur
    for i, p in enumerate(prev):
        m.add([p, prev[i - 1], face(0, 1.9, -2.1)], [(0, 1, 2)], granite)
    # Eight inclined polished tablets, the motto in the order seen from the street.
    for i, c in enumerate("博學慎思明辨笃行"):
        u, v = xy(*shape([48959, 48958, 48957, 48956, 48960, 48961, 48962, 48963][i]).centroid.coords[0], -A)
        B(u, v, 0.26, 0.85, 1.19, 0.46, "b2ada1")

        def tablet(a, b, d):
            return (*xy(u + 0.5 - 0.67 * b + 0.74 * d, v + a, A), 0.74 + 0.74 * b + 0.67 * d)

        start = len(m.v)
        m.skin(box(-0.744, 0, 0.744, 1.5), 0, "985d60", -0.28, "853f41")
        m.skin(letter(c, -0.539, 0.179, 1.08, 1.14), 0.05, "f6f3ef", 0.003, "74818b")
        place(m, start, tablet)

    # Flower borders, pickets and clipped hedges.
    def hedge(u, v, w, d, z, h, tone):
        g = rect(u, v + V, w, d).buffer(-min(w, d) * 0.28).buffer(min(w, d) * 0.28, quad_segs=5)
        for n in range(4):
            m.skin(
                axial(g.buffer(-min(w, d) * 0.009 * n * n)), z + h * (n + 1) / 4, tone, z + h * n / 4 - 0.01
            )

    for s in [-1, 1]:
        hedge(360.2, 12 * s, 1.75, 11.7, 0.26, 1.08, "434d2c")
        hedge(363.55, 12 * s, 0.46, 11.96, 0.26, 0.28, "aa243b")
        for u in [335, 342, 349, 355]:
            for v in [5.1, 12.6, 20.4, 25.1] if u != 355 else [5.1, 12.7, 21.4]:
                plant(*xy(u, V + v * s, A), 0.26, rng.uniform(2.38, 3.48), rng.choice([1, 2, 4]))
    bed = translate(scale(disk(0, 0, 1, 40), 2.13, 4.65), 356.49, V)
    m.skin(axial(bed), 0.94, "516c2a", 0.749)
    for p in np.arange(0, tau, 0.021):
        t = atan2(4.65 * cos(p), -2.13 * sin(p))
        B(356.49 + 2.13 * cos(p), V + 4.65 * sin(p), 0.748, 0.068, 0.045, 0.238, "faf8ef", t)
    for j in range(1050):
        a = rng.uniform(0, tau)
        d = rng.uniform(0.66, 1)
        u = 356.49 + 2.13 * d * cos(a)
        v = 4.65 * d * sin(a)
        if u < 357.52 and abs(v) < 3.49:
            continue
        z = 0.944 + (0.182 if d < 0.83 else 0.034) + rng.uniform(-0.031, 0.041)
        m.beam(loc(u, v, 0.93), loc(u, v, z), 0.091, 0.06, rng.choice(["55782a", "608629", "435c20"]), 5)
        m.beam(
            loc(u, v, z),
            loc(u, v, z + 0.059),
            0.062,
            0.043,
            rng.choice(["f9ca33", "fff3a6", "fac21f"] if d < 0.83 else ["b91134", "e12236", "c20b2e"]),
            5,
        )
