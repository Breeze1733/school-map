"""Street-level joinery and foliage."""

from terrain import *

alu = "a7aaa8"
rail = "555d5e"
dark = "2a3234"
light = "fff1ce"


def balconies(B, F, w, H, N):
    # Four paired window bays in the entrance elevation, vented recesses each side.
    n = 4
    pitch = (w - 1.43) / n
    B(0, -0.1, 8.4, w - 1.1, 0.27, H - 8.49, "383537")
    for j in range(2, N):
        z = H * j / N
        if j == 2:
            z = 8.6
        B(0, -0.83, z, w - 0.94, 1.68, 0.24, "ac9990")
        for i in range(n):
            u = (i - 1.5) * pitch
            tone = "d0c8c3" if i < 1 else "b98e81"
            if j == 2:
                B(u, -0.9, z + 0.24, pitch - 0.23, 0.36, 1.17, "28292d")
                for t in (-1.13, 1.13):
                    B(u + t, -0.93, z + 0.17, 0.31, 1.27, 1.63, "ab978e")
                continue
            B(u, -1.57, z + 0.16, pitch - 0.035, 0.21, 1.05, tone)
            B(u, -1.62, z + 1.19, pitch, 0.28, 0.064, "e0d4cd")
            B(u, -0.92, z + 1.15, 2.87, 1.15, 1.96, "b1a4a0")
            B(u, -1.52, z + 1.22, 2.64, 0.1, 1.52, "3e5769")
            for side in (-1, 1):
                B(u + side * 1.48, -0.94, z + 1.2, 0.155, 1.27, 2.43, "b09e98")
                B(
                    u + side * 1.06,
                    -1.593,
                    z + 1.24,
                    0.385,
                    0.04,
                    1.39,
                    "cbc4bd" if (j + i + side) % 3 else "6e7b7c",
                )
            for t in (-1.33, -0.81, 0, 0.81, 1.33):
                F(u + t, -1.63, z + 1.21, 0.057, 0.085, 1.54, alu)
            for dz in (1.25, 2.29, 2.72):
                F(u, -1.636, z + dz, 2.77, 0.099, 0.062, alu)
            B(u, -1.15, z + 2.79, 3, 1.16, 0.122, "d2cdca")
            B(u, -1.42, z + 2.92, 2.77, 0.16, 0.63, "393d3d")
            for k in range(5):
                F(u, -1.55, z + 2.94 + k * 0.124, 2.77, 0.154, 0.046, alu)
            t = u + pitch * 0.5
            B(t, -0.97, z + 0.17, 0.18, 1.33, H / N - 0.16, "a5948c")
            for side in (-1, 1):
                v = u + side * 2.052
                B(v, -0.49, z + 1.24, 0.84, 0.41, 1.94, "414045")
                # Small condenser frames, service pipes and drying rails recessed behind parapet.
                B(v, -1.02, z + 1.27, 0.74, 0.57, 0.56, "c6c6bd")
                F(v, -1.329, z + 1.325, 0.53, 0.055, 0.42, "565c59")
                for k in range(5):
                    F(v, -1.368, z + 1.38 + k * 0.073, 0.52, 0.038, 0.022, "a5a7a4")
                for k in range(2):
                    F(v + side * (0.396 + 0.068 * k), -1.038, z + 0.84, 0.045, 0.067, 2.72, "d7d4ce")
                for k in range(3):
                    F(v, -1.57, z + 1.29 + k * 0.2, 0.98, 0.047, 0.042, rail)
                F(v, -1.41, z + 2.98, 0.97, 0.062, 0.065, "afadaa")
                if (i + j + side) % 3:
                    for k in range(2):
                        v1 = v - 0.24 + 0.47 * k
                        F(v1, -1.41, z + 2.8, 0.028, 0.039, 0.19, rail)
                        F(
                            v1,
                            -1.39,
                            z + 2.29 + 0.12 * k,
                            0.285,
                            0.071,
                            0.53 - 0.11 * k,
                            ["b2b7ad", "48525d", "756265", "8d9491"][(k + i + j + side) % 4],
                        )
                        F(
                            v1,
                            -1.39,
                            z + 2.62,
                            0.39,
                            0.077,
                            0.147,
                            ["b2b7ad", "48525d", "756265", "8d9491"][(k + i + j + side) % 4],
                        )
    for side in (-1, 1):
        B(side * (w / 2 - 0.36), -0.87, 0.21, 0.86, 1.8, H - 0.22, "b28e80")
        B(side * (w / 2 - 0.71), -1.8, 8.56, 0.24, 0.13, H - 8.54, "ebe4dc")
    B(0, -0.86, H - 0.6, w, 1.89, 0.7, "b28e80")


def corridor(B, F, w, H, N):
    bays = max(2, round(w / 3.54))
    d = w / bays
    B(0, -0.056, 0.12, w, 0.15, H - 0.24, "dad7d2")
    for j in range(N):
        z = j * H / N
        top = (j + 1) * H / N
        B(0, -0.917, z, w, 1.91, 0.256, "ebe9e5")
        B(0, -1.781, z + 0.21, w, 0.2, 0.92, "e7e7e5")
        B(0, -1.787, z + 1.12, w, 0.247, 0.057, "cbc9c6")
        B(0, -1.88, z + 0.18, w, 0.045, 0.077, "b0afad")
        for dz in (1.24, 1.48):
            B(0, -1.79, z + dz, w, 0.05, 0.052, rail)
        B(0, -0.167, z + 0.256, w, 0.095, 0.146, "aba69c")
        for t in (-0.58, -0.89, -1.1, -1.32):
            F(0, t, top - 0.27, w, 0.095, 0.114, "babcb9")
        B(0, -1.6, top - 0.33, w, 0.24, 0.18, "999b9a")
        F(0, -1.735, top - 0.28, w, 0.065, 0.052, "e1dcd6")
        for k in range(bays):
            u = (k + 0.5) * d - w / 2
            B(u, -0.184, z + 0.26, 1.13, 0.138, 2.63, "65534b")
            B(u, -0.256, z + 0.31, 1.014, 0.073, 2.16, "93796c")
            B(u, -0.262, z + 2.534, 1.02, 0.061, 0.28, "35434a")
            F(u - 0.405, -0.332, z + 1.15, 0.078, 0.058, 0.26, rail)
            F(u - 0.34, -0.38, z + 1.29, 0.163, 0.051, 0.035, alu)
            F(u - 0.728, -0.146, z + 1.88, 0.23, 0.054, 0.118, "646c69")
            F(u - 0.728, -0.187, z + 1.917, 0.16, 0.026, 0.04, "d7d9d3")
            for t in (-0.39, 0.39):
                B(u + t * d, -1.79, z + 1.16, 0.043, 0.047, 0.35, rail)
            for t in (-1.36, -0.38):
                F(u, t, top - 0.32, 0.044, 0.041, 0.325, alu)
            F(u, -0.892, top - 0.34, 0.098, 1.19, 0.056, rail)
            F(u, -0.892, top - 0.39, 0.089, 1.11, 0.055, light)
            F(u, -0.937, z + 0.261, 0.017, 1.57, 0.009, "a9a8a5")


def lobby(m, B, F, X, Y):
    # Three groups of folding glass doors and transoms below the sign.
    for u, w in ((-6.45, 4.89), (0, 6.48), (6.45, 4.89)):
        B(u, -1.49, 0.26, w, 0.28, 4.99, "30464b")
        B(u, -1.64, 3.35, w, 0.13, 1.72, "28353b")
        for j in range(7):
            x = u + w * (j / 6 - 0.5)
            B(x, -1.74, 0.26, 0.105, 0.15, 4.78, "575657")
            F(x - 0.039, -1.838, 0.28, 0.019, 0.03, 3.04, "bcbcbc")
            if j < 6:
                x += w / 12
                F(x, -1.72, 0.31, w / 6 - 0.116, 0.097, 0.26, "717575")
                F(x, -1.703, 1.55, w / 6 - 0.097, 0.068, 0.074, "bdc9c4")
                for t in (-0.17, 0.17):
                    F(x + t, -1.727, 1.57, 0.071, 0.087, 0.034, "879da1")
            if j in (1, 3, 5):
                for t in (-0.136, 0.136):
                    F(u + w * (j / 6 - 0.5) + t, -1.91, 0.983, 0.043, 0.066, 1.22, "bbbbb6")
                    for dz in (1.04, 2.13):
                        F(u + w * (j / 6 - 0.5) + t, -1.8, dz, 0.041, 0.232, 0.048, "989899")
        for dz in (0.28, 3.28, 4.81):
            B(u, -1.786, dz, w, 0.129, 0.124, "737577")
        B(u, -2.4, 5.09, w, 2.31, 0.17, "605a54")
        for j in range(12):
            F(u - w * 0.46 + j * w * 0.084, -2.45, 4.95, 0.066, 2.19, 0.15, "928880")
        for t in (-0.33, 0, 0.33):
            F(u + w * t, -2.78, 4.908, 0.24, 0.241, 0.05, light)
        for t in (-0.21, 0.21):
            B(u + w * t, -1.61, 5.16, 0.19, 1.08, 1.81, "9d9992")
        B(u, -1.65, 5.16, w, 0.11, 1.73, "25303a")
        for j in range(3):
            F(u, -1.96, 5.62 + j * 0.37, w, 0.074, 0.084, rail)
        B(u, -2.74, 0.16, w, 2.49, 0.29, "ccc6bf")
        for j in range(3):
            B(u, -4.03 - j * 0.319, 0.13, w + 0.08, 0.32, 0.31 - 0.109 * j, "bdb8b2")
            F(u, -4.173 - j * 0.319, 0.44 - 0.109 * j, w, 0.059, 0.014, "868585")
    for side in (-1, 1):
        x = side * 6.88
        for j in range(6):
            B(x + 0.8 * j - 2, -3.29, 8.721, 0.063, 3.36, 0.089, rail)
        B(x, -3.29, 8.81, 4.11, 3.45, 0.067, "869a95")
        for j in (-4.96, -1.85):
            B(x, j, 8.65, 4.19, 0.079, 0.16, alu)
        # Wall-mounted box and angle brackets.
        if side > 0:
            for j in range(2):
                y = -2.05 - 1.15 * j
                B(8.64, y, 3.49, 0.64, 0.96, 0.87, "dbdbd4")
                F(8.281, y, 3.56, 0.095, 0.79, 0.72, "6a716f")
                for k in range(8):
                    F(8.22, y, 3.61 + 0.084 * k, 0.05, 0.79, 0.024, alu)
                F(8.56, y, 3.42, 0.87, 0.084, 0.076, rail)
                m.pipe(
                    [(X + 8.26, Y + y, 3.49), (X + 8.93, Y + y, 2.87), (X + 8.93, Y + y, 0.33)], 0.043, alu
                )
    # Flush plaque on the masonry jamb, no invented inscription.
    m.beam((X - 10.03, Y - 4.59, 3.61), (X - 10.03, Y - 4.7, 3.61), 0.427, 0.427, "bdb19b", 24)
    m.beam((X - 10.03, Y - 4.7, 3.61), (X - 10.03, Y - 4.74, 3.61), 0.338, 0.338, "ded6c1", 24)
    for dz in (2.96, 2.82):
        F(-10.03, -4.689, dz, 1.07, 0.045, 0.051, "ede9de")


def storefront(m, B):
    F = Mesh("fine/生活区商铺").frame(-390.5, 532.7, pi / 2)
    # The stair runs parallel to the shopfront, landing left, return at grade.
    deck = Mesh("deck/商铺外梯").frame(-390.5, 532.7, pi / 2)
    deck(-11.96, -4.05, 0.15, 3.36, 2.22, 3.31, "72645c")
    deck(-11.96, -4.05, 3.46, 3.42, 2.27, 0.135, "c7beb4")
    for j in range(19):
        u = -3.63 - j * 0.36
        z = 0.52 + 0.162 * j
        deck(u, -4.05, 0.16, 0.362, 2.23, z - 0.16, "827874")
        deck(u, -4.05, z, 0.362, 2.26, 0.086, "cec9be")
        F(u + 0.147, -4.05, z + 0.085, 0.042, 2.24, 0.011, "989591")
    for j in range(2):
        deck(-3.226 + 0.447 * j, -4.05, 0.155, 0.456, 2.38, 0.284 - 0.144 * j, "c8c3bb")
    # Stone side cladding and continuous sloping stringer on the exposed edge.
    for j in range(14):
        u = -13.42 + j * 0.71
        top = min(3.44, 0.33 + (-3.52 - u) * 0.449)
        F(u, -5.189, 0.18, 0.698, 0.052, top - 0.18, "756b65" if j % 3 else "7d756c")
        for i in range(1, int(top / 0.62)):
            F(u, -5.221, 0.19 + 0.62 * i, 0.692, 0.016, 0.017, "554e4d")
    m.pipe([(-385.27, 519.07, 3.48), (-385.27, 522.31, 3.48), (-385.27, 529.17, 0.415)], 0.066, "645851")
    for v in (-5.14, -3.01):
        for j in range(10):
            u = -3.65 - j * 0.72
            B(u, v, 0.57 + 0.324 * j, 0.055, 0.059, 1.045, rail)
        for z in (0.23, 0.63, 0.82, 1.06):
            m.pipe(
                [
                    (-390.5 - v, 529.18, z + 0.52),
                    (-390.5 - v, 522.39, z + 3.59),
                    (-390.5 - v, 519.05, z + 3.59),
                ],
                0.037 if z > 1 else 0.018,
                rail,
            )
        for t in (-13.51, -12.16, -10.55):
            B(t, v, 3.59, 0.057, 0.057, 1.065, rail)
    for u in (-12.01, -8.3, -4.3):
        for j in range(5):
            F(u + j * 0.11, -2.998, 5.97, 0.076, 0.46, 0.065, light)
    # Vertical ribbing and recessed lighting behind the sign.
    for u in np.arange(-14.19, -3.56, 0.139):
        F(u, -2.962, 6.43, 0.031, 0.054, 2.38, "926747")
    for u in (-13.72, -9.5, -6.13, -4.24):
        B(u, -2.81, 3.49, 0.32, 0.66, 2.97, "9c7960")
    B(-11.93, -3.051, 6.4, 2.35, 0.23, 2.45, "812b36")
    m.beam((-387.33, 520.77, 7.65), (-387.21, 520.77, 7.65), 0.97, 0.97, "efe8dc", 36)
    B(-5.6, -3.176, 2.76, 5.39, 0.46, 0.97, "48494a")
    for u in (-4.42, -1.02):
        B(u, -3.12, 3.52, 0.071, 0.072, 1.15, alu)
    for z in (3.67, 4.49, 4.67):
        B(-2.72, -3.12, z, 3.52, 0.067, 0.064, alu)
    for u in np.arange(-3.44, -0.78, 0.123):
        F(u, -3.09, 3.54, 0.02, 0.039, 0.95, "899795")
    # High, double yellow arch on the full-height slatted screen.
    for center in (536.47, 538.29):
        pts = [(-387.32, center + 0.915 * cos(v), 7.97 + 2.91 * sin(v)) for v in np.linspace(0, pi, 25)]
        m.pipe(pts, 0.162, "eda726", 9)
    for j in range(2, 5):
        u = j * 5.55 - 11.1
        B(u, -2.893, 2.54, 5.48, 0.36, 0.88, ["51423b", "51423b", "31405c", "786455", "ae957a"][j])
        for d in (-2.47, -1.41, 0, 1.41, 2.47):
            F(u + d, -2.86, 2.49, 0.116, 0.169, 0.061, light)
        for d in (-1.79, -0.98, 0.98, 1.79):
            F(u + d, -2.578, 0.27, 0.061, 0.077, 2.21, alu)
        for d in (-0.15, 0.15):
            F(u + d, -2.625, 1.01, 0.037, 0.107, 0.84, alu)
        for d in (-1.24, 1.24):
            B(u + d, -4.94, 1.08, 0.096, 0.85, 0.159, "886950")
        for z in (0.31, 0.483, 0.64):
            F(u, -5.41, z, 3.39, 0.079, 0.061, "907357")
        for k in range(6):
            F(u - 2.11 + 0.82 * k, -2.573, 3.91, 0.088, 0.065, 2.26, rail)
    for t in (-2.58, 0.03, 2.68, 5.48, 8.22, 10.87, 13.54):
        B(t, -2.83, 6.85, 0.1, 0.107, 3.68, "6a4f43")
    for i in range(9):
        u = -13.31 + i * 3.31
        B(u, -1.05, 9.49, 0.51, 0.66, 1.68, "a4785b")
        B(u, -1.07, 11.16, 3.34, 0.63, 0.33, "ab8569")


def garden():
    # The C complex has low palm-like cycads, wine-coloured clipped borders and staked saplings.
    # Only place beds in the unoccupied apron either side of the C10 cross path.
    m = Mesh("site/C10院落")
    fine = Mesh("fine/C10院落")
    r = random.Random(6692)

    def cycad(x, y, size):
        m.beam((x, y, 0.23), (x, y, 0.23 + size * 0.51), 0.183 * size, 0.143 * size, "564439", 11)
        for j in range(7):
            m.beam(
                (x, y, 0.26 + j * 0.056 * size),
                (x, y, 0.26 + (j + 0.7) * 0.056 * size),
                0.178 * size,
                0.198 * size,
                "705540",
                9,
            )
        for j in range(32):
            a = j * 2.399 + r.uniform(-0.27, 0.27)
            h = r.uniform(0.48, 0.84) + 0.26 * (j % 3)
            R = (1.16 - 0.2 * (j % 3)) * r.uniform(0.78, 1.12)

            def pt(t, d=0, v=0):
                return (
                    x + size * (R * cos(a) * t - d * sin(a)),
                    y + size * (R * sin(a) * t + d * cos(a)),
                    0.24 + size * (0.5 + h * t - 0.62 * t * t + v),
                )

            tone = r.choice(["17462b", "285132", "335f2c", "386830", "31592c"])
            for k in range(6):
                t = k / 6
                u = t + 1 / 6
                m.quad(pt(t, -0.024), pt(u, -0.024), pt(u, 0.024), pt(t, 0.024), tone)
            for t in np.linspace(0.17, 1, 16):
                d = 0.096 * sin(pi * t) ** 0.46 + 0.03
                for side in (-1, 1):
                    fine.quad(
                        pt(t - 0.021),
                        pt(t + 0.021),
                        pt(t + 0.116, d * side, 0.052),
                        pt(t + 0.097, d * side, 0.048),
                        tone,
                    )

    for j, (x, y, w) in enumerate([(-487.77, 522.97, 12.1), (-490.41, 530.89, 16.2)]):
        p = box(x - w / 2, y - 1.66, x + w / 2, y + 1.66).buffer(0.46)
        m.skin(p, 0.248, "bcb6ac", 0.082)
        m.skin(p.buffer(-0.18), 0.272, "75914a", 0.245)
        edge = p.buffer(-0.46).boundary
        m.skin(line(edge, 0.46), 0.504, "693e40", 0.25)
        for t in np.arange(0, edge.length, 0.134):
            a = edge.interpolate(t)
            b = edge.interpolate(t + 0.054)
            m.cuboid(
                a.x,
                a.y,
                0.306,
                0.188,
                r.uniform(0.44, 0.55),
                r.uniform(0.191, 0.274),
                r.choice(["693e40", "6d393d", "744144"]),
                atan2(b.y - a.y, b.x - a.x),
            )
        for t in np.arange(0, edge.length, 0.17):
            u, v = edge.interpolate(t).coords[0]
            for k in range(6):
                a = r.uniform(-pi, pi)
                X = u + r.uniform(-0.26, 0.26)
                Y = v + r.uniform(-0.26, 0.26)
                z = r.uniform(0.433, 0.549)
                dx, dy = 0.1 * cos(a), 0.1 * sin(a)
                fine.quad(
                    (X - dx, Y - dy, z),
                    (X - dy * 0.72, Y + dx * 0.72, z + 0.078),
                    (X + dx, Y + dy, z + 0.154),
                    (X + dy * 0.72, Y - dx * 0.72, z + 0.076),
                    r.choice(["503336", "723d42", "8d4a4b", "925553", "603037"]),
                )
        for t in [-0.32, 0, 0.32]:
            cycad(x + t * w, y, r.uniform(0.81, 1.15))
    from residence_slope import COURT, EAST
    from residence_site import graded_surface

    for x, y in [(-522, 542.6), (-520, 537.5), (-523.1, 534.9)]:
        cycad(x, y, 1.12)
    # Path from the open end of the court up to the existing connecting walk.
    strip = COURT.difference(drive)

    def court_height(x, y):
        return 0.07 + 0.108 * min(1, (x - EAST) / 2.5)

    graded_surface(m, strip, court_height, "c7947d")
    for x in np.arange(-511.37, -478.6, 1.1):
        fine.cuboid(x, 526.87, court_height(x, 526.87), 0.02, 2.24, 0.008, "d4b4a0")
    ground_keep.extend([strip, box(-498.81, 528.75, -481.71, 533.01), box(-494.34, 520.9, -481.24, 525.12)])


def verge():
    # R14. The noticeboard stands behind the planting strip in the ground photograph.
    m = Mesh("site/C10树下")
    f = Mesh("fine/C10树下")
    r = random.Random(855)
    for side in (-1, 1):
        y = 557.9 + side * 5.49
        soil = rect(-481.1, y, 62.6, 2.64).difference(drive.buffer(0.12))
        m.skin(soil, 0.206, "79654d", 0.155)
        for j in range(57):
            x = -511.78 + 1.097 * j
            m.cuboid(x, 557.9 + side * 4.116, 0.074, 1.084, 0.196, 0.158, "9f9b90" if j % 3 else "aba79c")
            f.cuboid(x, 557.9 + side * 4.041, 0.225, 1.076, 0.039, 0.012, "bcb6ab")
        for k in range(3190):
            x = r.uniform(-512.1, -450.01)
            Y = y + r.uniform(-1.34, 1.34)
            a = r.uniform(0, pi)
            t = r.uniform(0.031, 0.092)
            dx = t * cos(a)
            dy = t * sin(a)
            z = 0.212 + r.uniform(0.0, 0.013)
            f.quad(
                (x - dx, Y - dy, z),
                (x - dy * 0.39, Y + dx * 0.39, z + 0.006),
                (x + dx, Y + dy, z + 0.016),
                (x + dy * 0.39, Y - dx * 0.39, z + 0.006),
                r.choice(["997343", "926744", "bd9a66", "916039", "78614b", "694234", "5a402b"]),
            )
        for k in range(228):
            x = r.uniform(-512.1, -450.01)
            Y = 557.9 + side * r.uniform(2.91, 3.97)
            f.cuboid(x, Y, 0.044, 0.122, 0.057, 0.009, "98814d", r.random() * pi)
    for j in range(6):
        x = -489 + j * 5.6
        y = 551.56
        for u in (-2.53, -1.26, 0, 1.26, 2.53):
            m.beam((x + u, y - 0.51, 2.16), (x + u, y + 0.72, 2.47), 0.033, 0.033, "485253", 5)
            f.cuboid(x + u, y - 0.297, 0.58, 0.061, 0.08, 1.69, "444c47")
        m.cuboid(x, y + 0.89, 2.32, 5.65, 0.096, 0.18, "38433e")
        for v in (0.56, 0.68, 2.08, 2.2):
            f.cuboid(x, y - 0.284, v, 5.16, 0.089, 0.052, "434e4c")
        for u in np.arange(-2.5, 2.51, 0.45):
            f.cuboid(x + u, y, 2.398, 0.039, 1.78, 0.054, "6d7877")
        for t in (-2.1, -0.91, 0.29, 1.67):
            for k in (-1, 1):
                x0 = x + t + 0.197 * k
                f.cuboid(
                    x0,
                    y - 0.333,
                    1.23,
                    0.328,
                    0.023,
                    0.526,
                    r.choice(["d3d4c6", "b9bfbc", "c3c7c6", "dcdccb"]),
                )
                f.cuboid(x0, y - 0.311, 1.63, 0.28, 0.018, 0.033, "999a96")
        if j % 2 == 1:
            f.pipe(
                [(x + 2.65, y + 0.79, 2.42), (x + 2.65, y - 0.36, 2.16), (x + 2.65, y - 0.36, 0.27)],
                0.058,
                "555954",
            )
