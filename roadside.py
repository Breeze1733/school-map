"""Details specific to the teaching axis and campus circulation roads."""

from terrain import *

# Index, nearby point on the driving line, length in the direction of travel.
crossings = [
    (6, (-105, 208), 4.3),
    (6, (-105, 298), 4.3),
    (6, (-105, 382), 4.3),
    (6, (324, -96), 4.3),
    (6, (282, -165), 5.7),
    # Estimated station, clear of the rounded corner on both sides.
    (6, (254, -210), 4.3),
    (7, (-406, 287), 4.3),
    (9, (-122, 117), 4.3),
    # Long bars align with the glazed lobby and the pavement in the run photos.
    (6, xy(326.56, 126.8, A), 5.1),
]


def crossing_sites():
    for idx, p, d in crossings:
        g, w = roads[idx]
        t = g.project(Point(p))
        x, y = g.interpolate(t).coords[0]
        u, v = g.interpolate(t + 1).coords[0]
        yield idx, x, y, atan2(v - y, u - x), w, d


def mark_crossings(m):
    for idx, x, y, a, w, d in crossing_sites():
        B = m.frame(x, y, a)
        for j in range(-4, 5):
            B(0, j * (w - 0.95) / 8, 0.035, d, 0.43, 0.018, "f8f4e7")
        for s in (-1, 1):
            B(s * (d / 2 + 1.07), s * w * 0.245, 0.037, 0.26, w * 0.47, 0.023, "f8f4e7")
            # Locate warning strips on the pavement only, never in a fork.
            dx, dy = xy(0, s * (w / 2 + 0.97), a)
            strip = rect(x + dx, y + dy, d - 0.41, 1.83, a)
            if strip.intersects(drive):
                continue
            ground_keep.append(strip)
            B(0, s * (w / 2 + 1.02), 0.131, d - 0.41, 1.64, 0.039, "b8afa0")
            B(0, s * (w / 2 + 0.76), 0.173, d - 0.6, 0.57, 0.022, "cbaf77")
            for u in np.arange(-d / 2 + 0.41, d / 2 - 0.34, 0.19):
                for j in (-1, 0, 1):
                    B(u, s * (w / 2 + 0.76) + 0.16 * j, 0.196, 0.067, 0.071, 0.012, "e0c592")


def teaching_light(m, B, a, x, y):
    # Slender straight pole, stayed arm and dark, narrow head.
    def p(v, h):
        u, v = xy(0, v, a)
        return x + u, y + v, h

    pale = "c8ccca"
    m.beam(p(0, 0.12), p(0, 8.48), 0.111, 0.065, pale)
    m.beam(p(0, 6.72), p(-2.84, 7.01), 0.076, 0.051, pale)
    m.beam(p(0, 8.09), p(-2.5, 6.98), 0.028, 0.028, "909997")
    B(0, -2.96, 6.95, 0.33, 0.92, 0.135, "495054")
    B(0, -2.96, 6.915, 0.26, 0.73, 0.057, "e9e7d8")
    B(0, 0, 0.12, 0.31, 0.32, 0.47, "818883")


def pavements():
    """Recessed joints on mapped walkways, trimmed to the actual kerb.
    The spacing and paving finish are visual estimates, not survey data.
    """
    tags["南门中轴"] = [*xy(240, 0, A), 1]
    tags["B1 前校道"] = [*xy(326.52, 96, A), 1]
    tags["泳池西侧绿坡"] = [-231, 302, 1.8]
    tags["体育馆东侧绿坡"] = [-122, 240, 1.5]
    m = Mesh("street/校园路侧铺装")
    fixed = join([*blocks, *ground_keep, water, disk(0, 0, 68), axial(box(66, -32, 322, 32))])
    from dorm_courts import LANE, walks

    # Stop paving joints at the sloping approaches without changing
    # the exclusions used for the seeded trees along these streets.
    limit = border.difference(drive.buffer(0.22)).difference(fixed).difference(join(walks(LANE)))
    # Work from offset centre lines so the seams turn with the road.
    seams = []
    for i, (g, w) in enumerate(roads):
        if i < 6 or i in (24, 25, 26, 33):
            continue
        for side in (-1, 1):
            verge = g.offset_curve(side * (w / 2 + 1.49), quad_segs=4)
            if verge.is_empty:
                continue
            seams.append(line(verge, 0.066))
            for t in np.arange(2, verge.length - 1, 3.6 if w >= 7 else 4.8):
                x, y = verge.interpolate(t).coords[0]
                X, Y = verge.interpolate(t + 0.25).coords[0]
                seams.append(rect(x, y, 0.041, 2.21, atan2(Y - y, X - x)))
    m.skin(join(seams).intersection(limit), 0.149, "a49f92")
    # Low, continuous curbside beds and regularly clipped blocks flank
    # the five large lawns. The clear intervals are transverse paths.
    B = m.frame(0, 0, A)
    for lo, hi in [(104.4, 128.7), (139, 166), (176.1, 211.9), (222, 247), (257, 309.8)]:
        for sign in (-1, 1):
            v = 16.5 * sign
            for i in range(ceil((hi - lo) / 2.1)):
                step = (hi - lo) / ceil((hi - lo) / 2.1)
                u = lo + (i + 0.5) * step
                B(u, v, 0.55, step - 0.033, 1.27, 0.54 + 0.04 * cos(i * 3.5), "78953b" if i % 3 else "829f3f")
            # Leave the centre open at every cross path.
            for q in (lo + 2.9, hi - 2.9):
                B(q, sign * 19.63, 0.19, 5.82, 3.73, 0.18, "c5bdab")
                B(q, sign * 19.63, 0.37, 5.41, 3.31, 0.49, "52713a")
                B(q, sign * 19.63, 0.86, 5.26, 3.19, 0.16, "749546")
                for j in (-1, 0, 1):
                    B(q + 1.48 * j, sign * 19.63, 1.02, 1.42, 3.16, 0.067, "839b4a")
    # Paving cuts at the three rows of lab entrances and on the sloped approach.
    for u in (132.8, 170.8, 216.9, 251.9):
        for j in (-1, 1):
            B(u + 2.97 * j, 0, 0.181, 0.24, 61.85, 0.013, "b5afa1")
        for v in np.arange(-30, 31, 2.1):
            B(u, v, 0.186, 5.81, 0.043, 0.009, "a69e90")
