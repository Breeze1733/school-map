"""Branch junctions, habit and leaf sprays at separate draw distances."""

from studio import *

palettes = [
    ["285139", "38663b", "528040", "649448", "83a754"],
    ["405a27", "506d2a", "6c8c35", "86a64a", "a4bc53"],
    ["224731", "2e6244", "477944", "619147", "84a65a"],
    ["2d5432", "3c6936", "588746", "719e50", "90ad5e"],
    ["254d36", "316c4c", "49814a", "58994c", "85ac53"],
]
# 5 yellow trumpet, 6 orchid tree, 7 kapok, 8 magnolia, 9 flame flower, 10 roadside fig, 11 old trees.
blossoms = {
    5: ["edad21", "ffda3a", "fff07b"],
    6: ["c95084", "ea89b6", "f3bad4"],
    7: ["d14729", "eb5a24", "ff9052"],
    8: ["f4e5d3", "f7f0da"],
    9: ["d95726", "ed6734", "e5401d"],
    12: ["aa3230", "da3731"],
}


def canopy(k, near):
    rand = random.Random(2513 + 811 * k)
    u = rand.uniform
    m = Mesh(("detail/" if near else "trees/") + str(k))
    m.sprays = []
    old = k == 11
    road = k in [10, 13, 14]
    broad = k in [0, 3, 6, 10, 11, 13, 14]
    bark = rand.choice(["544137", "665345", "55473b", "695747"])
    green = palettes[k % 5]
    if road:
        bark = {10: "4d473b", 13: "605449", 14: "4c443b"}[k]
        green = (
            ["214533", "355c39", "497440", "629041", "87a94b"] if k == 10 else palettes[3 if k == 13 else 4]
        )

    def add(q, a, d, h):
        return q[0] + d * cos(a), q[1] + d * sin(a), q[2] + h

    def shoot(q, a, w, h, elevation, c, bloom=False):
        m.sprays.append(2 * len(m.v) + int(bloom))
        ax = cos(a)
        ay = sin(a)
        e = cos(elevation)
        f = sin(elevation)

        def p(i, j):
            return (q[0] - i * w * ay + j * h * ax * e, q[1] + i * w * ax + j * h * ay * e, q[2] + j * h * f)

        m.quad(p(-0.5, -0.43), p(0.5, -0.43), p(0.5, 0.57), p(-0.5, 0.57), c)

    h0 = 0.44 if old else {10: 0.55, 13: 0.49, 14: 0.65}[k] if road else 0.61 if broad else 0.76
    r = 0.087 if old else {10: 0.047, 13: 0.057, 14: 0.04}[k] if road else 0.052
    if near:
        for j in range(0 if road else 7):
            a = j * 0.898
            m.beam(
                add((0, 0, 0), a, r * (1.54 + 0.54 * sin(j)), -0.016),
                add((0, 0, 0), a, r * 0.58, 0.078),
                r * 0.205,
                r * 0.46,
                "d5cebb" if road else bark,
                6,
            )
    top = ({10: 0.036, 13: -0.073, 14: 0.089}.get(k, 0.022), -0.015, h0)
    if road:
        # Tapered, fluted trunk. Whitewash follows the actual bark around the root flare.
        count = 21 if near else 9

        def section(j, z, rad):
            a = tau * j / count
            wobble = 0.015 * sin(11.2 * z + k) - 0.015 * sin(k)
            shift = max(0, z) / h0
            irregular = 1.0 + 0.074 * sin(a * 5 + 0.8 * z) + 0.081 * cos(a * 3 + k + z * 2.0)
            return (
                top[0] * shift + wobble + cos(a) * rad * irregular,
                top[1] * shift + 0.01 * sin(z * 8) + sin(a) * rad * irregular,
                z,
            )

        def barkline(j):
            h = 0.217 + 0.021 * cos(5.15 * k) + 0.009 * sin(j * 9 + k) + 0.005 * cos(2.7 * j)
            return [
                section(j, z, r * radius)
                for z, radius in (
                    (-0.06, 1.41),
                    (0.014, 1.27),
                    (0.083, 1.06),
                    (h, 1.0),
                    (0.35, 0.92),
                    (h0, 0.78),
                )
            ]

        for j in range(count):
            A = barkline(j)
            B = barkline(j + 1 if j < count - 1 else 0)
            for l in range(5):
                c = ["cac6b7", "ded9ca", "d4cfbe", "b8b5a9"][j % 4] if l < 3 else bark
                m.quad(A[l], B[l], B[l + 1], A[l + 1], c)
            if near and j % 2 == 0:
                a = tau * j / count
                q = add(A[1], a, 0.071 + 0.037 * cos(j), -0.016)
                m.beam(q, A[1], 0.005, 0.015, "867f69", 6)
                m.beam(A[1], A[2], 0.016, 0.009, "c6c1ac", 6)
                m.beam(A[2], A[3], 0.009, 0.006, "c3bcae", 5)
                m.beam(A[3], A[4], 0.006, 0.009, "554c3b", 5)
                if j % 4 == 0:
                    mid = add(A[4], a, 0.033, 0.08)
                    q = add(top, a, 0.156, 0.16)
                    m.pipe([A[4], mid, q], 0.012, bark, 6)
                    m.beam(q, add(q, a + 0.28, 0.176, 0.17), 0.013, 0.005, bark, 5)
    else:
        m.beam((0, 0, -0.049), top, r * 1.23, r * 0.76, bark, 8)
    if k == 7:
        m.beam(top, (0.01, 0.014, 2.19), 0.045, 0.012, bark, 6)
    m.beam(top, (-0.04, 0.019, h0 + 0.497), r * 0.84, r * 0.31, bark, 7)
    for j in range(15 if near else 10):
        ratio = (j + 0.4) / (15 if near else 10)
        a = j * 2.399 + u(-0.23, 0.23)
        d = (0.99 if road else 0.887 if broad else 0.69) * sqrt(1 - ratio**1.9) * u(0.69, 1.17)
        ht = h0 + (0.49 if road else 0.29) + ratio * (0.93 if broad else 1.12) + u(-0.08, 0.085)
        if k == 7:
            ht += 0.36 * ratio
        source = mix(top, (-0.04, 0.019, h0 + 0.497), 0.09 + 0.82 * ratio + 0.065 * sin(17 * j))
        p = add(source, a + 0.46 * sin(2.81 * j), d * 0.23, (0.47 if road else 0.31) * (ht - source[2]))
        bend = add(source, a - 0.24, d * 0.61, 0.74 * (ht - source[2]))
        tip = add(top, a, d, ht - h0)
        if near:
            m.beam(source, p, r * (0.52 - 0.24 * ratio), 0.015, bark, 6)
            m.beam(p, bend, 0.015, 0.009, bark, 5)
            m.beam(bend, tip, 0.01, 0.005, bark, 5)
            if (old or road) and j % 3 == 0:
                for t in range(5):
                    x, y, z = add(bend, a + t * 0.37, u(0.04, 0.19), 0)
                    m.beam(
                        (x, y, z),
                        (x + 0.009, y - 0.006, z - u(0.21, z if old else min(z, 0.61))),
                        0.004,
                        0.001,
                        bark,
                        4,
                    )
        elif j % 2 == 0:
            m.beam(top, tip, 0.031, 0.005, bark, 4)
        for i in range(6 if near else 2):
            b = a + i * 2.39
            q = add(tip, b, u(0.065, 0.271), u(-0.184, 0.201))
            if near:
                m.beam(mix(bend, tip, 0.77), q, 0.0075, 0.0028, bark, 4)
                for s in (-1, 1):
                    t = add(q, b + s * 0.62, 0.13, u(-0.096, 0.081))
                    m.beam(q, t, 0.0038, 0.001, bark, 3)
            scale = u(0.263, 0.437) if near else u(0.81, 1.22)
            for l in range((6 if road else 5) if near else 3):
                angle = b + 2.39 * l
                root = add(q, angle, 0.095 if near else 0.079, u(-0.078, 0.091))
                bright = max(0, min(4, int(ratio * 2.7 + u(-0.36, 2.19))))
                shoot(root, angle, scale, scale * 1.01, u(-0.51, 1.24), green[bright])
            if k in blossoms and (k == 5 or u(0, 1) < 0.70):
                for l in range(2 if k == 5 else 1):
                    shoot(
                        add(q, b, 0.16, 0.17),
                        b + l * 1.41,
                        scale * 0.66,
                        scale * 0.68,
                        u(0.15, 1.6),
                        rand.choice(blossoms[k]),
                        True,
                    )
    return m
