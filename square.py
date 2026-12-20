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
    # West wing visible beside the vertical library inscription.
    m = layers3["block/图书馆"]
    B = m.frame(0, 0, A)
    for j in range(4):
        z = 5.85 + j * 4.1
        B(-71, -59, z, 22, 23, 4.08, "314c52")
        B(-71, -59, z, 22.45, 23.32, 0.96, ivory)
        for k in range(1, 4):
            B(-71, -59, z + 1 + k * 0.78, 22.18, 23.18, 0.093, "95a1a3")
        for k in range(16):
            B(-59.87, -69.8 + k * 1.42, z, 0.115, 0.081, 4.1, "738081")
    for u in (-79, -71, -62):
        for v in (-67, -60, -54):
            B(u, v, 0.16, 0.77, 0.81, 5.74, ivory)
    B(-71, -59, 22.19, 22.9, 23.6, 0.74, ivory)
    for j in range(14):
        v = -11.35 + j * 1.74
        B(-65.52, v, 6.2, 0.14, 0.081, 7.8, "c5c7be")
    for j in range(6):
        B(-65.47, 0, 6.23 + j * 1.405, 0.21, 23.6, 0.093, "b9c1bd")
    for j in range(9):
        B(-63.87, -11.55 + j * 2.89, 15.05, 10.43, 0.17, 0.43, "c78b68")
