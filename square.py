"""Plaza, library west wing and landmarks."""

from terrain import *
from entry import place

ivory = "f2f0e8"


def plaza(m, plant):
    B = m.frame(0, 0, A)

    def world(u, v, z):
        return (*xy(u, v, A), z)

    # Red flag, including the stars on both faces of the rippled fabric.
    def cloth(u, z, d=0):
        return world(22.7 + 0.24 * sin(2.6 * u + z * 0.32) * u / 4 + d, u, z - 0.05 * u)

    for i in range(60):
        u = i * 0.075
        m.quad(cloth(u, 20.95), cloth(u + 0.075, 20.95), cloth(u + 0.075, 23.95), cloth(u, 23.95), "ce1924")
    for x, y, r in [(5, 5, 3), (10, 2, 1), (12, 4, 1), (12, 7, 1), (10, 9, 1)]:
        a = pi / 2 if r == 3 else atan2(y - 5, 5 - x)
        for side in [-1, 1]:

            def star(i):
                t = a + i * pi / 5
                d = 0.15 * r * (0.382 if i % 2 else 1)
                return cloth(x * 0.15 + d * cos(t), 23.95 - y * 0.15 + d * sin(t), side * 0.025)

            for i in range(10):
                m.add(
                    [cloth(x * 0.15, 23.95 - y * 0.15, side * 0.025), star(i), star(i + 1)],
                    [(0, 1, 2)],
                    "ffdf43",
                )
    for s, tone in [(-1, "efeee5"), (1, "e64834")]:
        for j in range(16):
            v = j * 0.19

            def c(k, z):
                return world(22.7 + 0.13 * sin(k * 2) * k, s * 3.4 + k, z - 0.18 * k)

            m.quad(c(v, 19.7), c(v + 0.19, 19.7), c(v + 0.19, 21.72), c(v, 21.72), tone)
    # Freestanding lawn letters. Each outline has depth and is visible from behind.
    for i, (x, pts) in enumerate(
        [
            (-3.44, [(0, 0), (0, 1.46)]),
            (
                -0.84,
                [
                    (0.92, 1.31),
                    (0.65, 1.47),
                    (0.21, 1.43),
                    (0.04, 1.16),
                    (0.08, 0.9),
                    (0.82, 0.59),
                    (0.94, 0.29),
                    (0.75, 0.04),
                    (0.27, 0.01),
                    (0, 0.15),
                ],
            ),
            (
                0.47,
                [
                    (0.95, 1.28),
                    (0.7, 1.45),
                    (0.28, 1.4),
                    (0.06, 1.1),
                    (0.06, 0.37),
                    (0.28, 0.06),
                    (0.69, 0),
                    (0.95, 0.13),
                ],
            ),
            (1.77, [(0, 1.46), (0, 0.36), (0.16, 0.05), (0.49, 0), (0.78, 0.05), (0.94, 0.36), (0.94, 1.46)]),
            (3.46, [(0, 0), (0, 1.46)]),
            (3.46, [(-0.54, 1.46), (0.54, 1.46)]),
        ]
    ):
        start = len(m.v)
        m.skin(L(pts).buffer(0.124, cap_style=2, join_style=1), 0.13, ivory, -0.11)
        place(m, start, lambda a, b, d: world(d, a + x, 2.06 + b))
    heart = P(
        [
            (16 * sin(a) ** 3, 13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a))
            for a in np.linspace(0, tau, 81)
        ]
    )
    from shapely.affinity import scale

    start = len(m.v)
    m.skin(scale(heart, 0.061, 0.057, origin=(0, 0)), 0.15, "c61e36", -0.13)
    place(m, start, lambda a, b, d: world(d, a - 2.09, 3.01 + b))
    B(0, 0.2, 1.954, 0.48, 7.94, 0.11, "878877")
    # Curved steps edged by pairs of stone planters.
    for s in (-1, 1):
        for a in [0.231, 0.478, 0.69]:
            q = A + s * a
            C = m.frame(0, 0, q)
            C(57.92, 0, 1.04, 4.72, 5.06, 1.39, "aaa898")
            C(57.92, 0, 2.43, 4.94, 5.26, 0.21, "dbd6c8")
            C(57.92, 0, 2.64, 4.37, 4.66, 0.38, "516633")
            plant(*xy(57.92, 0, q), 2.98, 3.25 if a < 0.4 else 5.25, 1)


def paving(m):
    # The mapped rays (38353..38361) repeat every 20 degrees. The aerial
    # shows a white verge, warm inlay rings, and alternating light and dark stone.
    rings = [
        (0, 11.76, "74934b"),
        (11.76, 12.07, "e8e5d9"),
        (12.07, 12.8, "e4e1d8"),
        (12.8, 15.03, "bc9583"),
        (15.03, 16.04, "c49a86"),
        (16.04, 28.12, "cbc7be"),
        (28.12, 30.23, "c39a83"),
        (30.23, 37.17, "89918e"),
        (37.17, 39.17, "c49881"),
        (39.17, 46.16, "c4c2b9"),
        (46.16, 48.16, "bc9583"),
        (48.16, 55.51, "858d89"),
    ]
    for a, b, tone in rings:
        surface = disk(0, 0, b, 104)
        if a:
            surface = surface.difference(disk(0, 0, a, 104))
        m.skin(surface, 1.962, tone)
        if b > 12:
            m.skin(disk(0, 0, b, 104).difference(disk(0, 0, b - 0.067, 104)), 1.971, "938a81")
    for t in np.arange(18) * tau / 18 + A:
        B = m.frame(0, 0, t)
        for a, b, width, tone in [
            (16.1, 28.06, 1.1, "aeaead"),
            (30.28, 37.12, 0.91, "a4a7a4"),
            (39.24, 46.1, 1.13, "adb1b1"),
            (48.23, 55.49, 1.08, "a7acaa"),
        ]:
            B((a + b) / 2, 0, 1.963, b - a, width, 0.012, tone)
            for s in (-1, 1):
                B((a + b) / 2, s * width / 2, 1.969, b - a, 0.043, 0.01, "8b8984")
    # Narrow joints radiate from the centre, cut through the inlays only.
    for a, b, n in [(12.02, 15.99, 84), (28.11, 30.23, 144), (37.16, 39.16, 180), (46.16, 48.15, 216)]:
        for j in range(n):
            m.frame(0, 0, A + j * tau / n)((a + b) / 2, 0, 1.966, b - a, 0.031, 0.009, "a17c6f")
    B = m.frame(0, 0, A)
    for j in range(3):
        B(
            22.7,
            0,
            1.966 + 0.119 * j,
            3.52 - 0.49 * j,
            11.04 - 0.67 * j,
            0.122,
            ("a9a39b", "c6c2ba", "d5d2ca")[j],
        )
    for j in (-1, 0, 1):
        x, y = xy(22.7, 3.4 * j, A)
        m.beam((x, y, 2.28), (x, y, 2.65), 0.23, 0.174, "939b9b", 16)
        m.beam((x, y, 2.55), (x, y, 23.96 if not j else 21.94), 0.119, 0.068, "d3d9d6", 12)
    tags["文雍广场旗台"] = [*xy(22.7, 0, A), 2.4]
