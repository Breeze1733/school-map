"""Recessed thresholds on the teaching loop. Plan coordinates in m, risers estimated from images."""

from dataclasses import dataclass
from terrain import *


@dataclass(frozen=True)
class Entry:
    key: str
    y: float
    width: float
    foot: float
    head: float
    back: float
    count: int
    riser: float
    pad: object

    @property
    def rise(self):
        return round(self.count * self.riser, 2)

    @property
    def layer(self):
        return "entry/" + self.key

    @property
    def apron(self):
        if self.key.startswith("A"):
            return box(-98.6, self.y - 16.6, -89.45, self.y + 16.6)
        if self.key == "体育馆":
            return box(-123, 247.4, -115.8, 286)
        return box(-121, 357.9, -115.8, 384.4)


# Sheet lines 34521–34612, 43628–43633, 45594–45606 and 48412–48420.
# The three classroom plans look alike. The post-construction west views differ.
entries = [
    Entry("A1", 167.14, 14.91, -96.05, -91.69, -84.07, 10, 0.14, shape(63932).convex_hull),
    Entry("A2", 255.17, 15.02, -97.30, -91.69, -84.07, 15, 0.13, shape(63933).convex_hull),
    Entry("A3", 343.10, 15.02, -97.30, -91.69, -84.07, 15, 0.13, shape(63934).convex_hull),
    Entry(
        "体育馆",
        255.1,
        15.14,
        -117.37,
        -122.99,
        -158,
        12,
        0.14,
        shape(63789).buffer(3).union(box(-165, 192, -123, 292)),
    ),
    Entry("游泳场配楼", 380.16, 7.68, -117.37, -120.93, -122.4, 12, 0.14, box(-217, 324, -122, 389)),
]
PAVING = "bdbab2"
STONE = "867261"
METAL = "d3d5cf"
CURB = 0.16


def strip(m, a, b, w, top, side, bottom=-0.12, rails=()):
    # Side faces extend to the underlying grade. Keep the rail posts vertical.
    x, y, z = a
    X, Y, Z = b
    u, v = xy(0, w / 2, atan2(Y - y, X - x))
    corners = [(x - u, y - v, z), (X - u, Y - v, Z), (X + u, Y + v, Z), (x + u, y + v, z)]
    m.quad(*corners, top)
    for p, q in zip(corners, corners[1:] + corners[:1]):
        m.quad((*p[:2], bottom), (*q[:2], bottom), q, p, side)
    for s in rails:

        def pt(t, h):
            return (x + (X - x) * t + s * u, y + (Y - y) * t + s * v, z + (Z - z) * t + h)

        for h in (0.23, 0.45, 0.67, 0.91):
            m.beam(pt(0, h), pt(1, h), 0.032, 0.032, METAL)
        for t in np.linspace(0, 1, ceil(hypot(X - x, Y - y) / 1.65) + 1):
            m.beam(pt(t, 0), pt(t, 0.93), 0.037, 0.037, METAL)


def west_entrance(m, e):
    y = e.y
    height = CURB + e.rise
    # Recess below the lintel and glazing set behind the two masonry piers.
    m.cuboid(-85.29, y, height, 0.16, 14.6, 3.18, "243940")
    for dy in np.linspace(-7, 7, 15):
        m.cuboid(-85.42, y + dy, height, 0.12, 0.064, 3.2, "465457")
    m.cuboid(-85.43, y, height + 2.44, 0.12, 14.44, 0.1, "48555a")
    m.cuboid(-87.18, y, height + 3.16, 5.96, 14.68, 0.66, "aa583d")
    m.cuboid(-87.2, y, height + 3.12, 5.9, 14.51, 0.05, "948779")
    for sign in (-1, 1):
        m.cuboid(-87.07, y + sign * 3.44, height, 1.22, 0.89, 3.18, "a55538")
        m.cuboid(-88.53, y + sign * 1.46, height, 6.05, 0.24, 0.012, "787570")
        # Inclined beds divide three open flights.
        for offset, width in ((4.12, 0.95), (e.width / 2 + 0.39, 0.78)):
            Y = y + sign * offset
            strip(m, (e.foot, Y, 0.54), (e.head, Y, height + 0.34), width, "ab9278", STONE)
            strip(
                m,
                (e.foot + 0.09, Y, 0.79),
                (e.head, Y, height + 0.69),
                width - 0.14,
                "6d893a",
                "567331",
                0.45,
            )
            for j in range(1, 24):
                t = j / 24
                x = e.foot + (e.head - e.foot) * t
                for s in (-1, 1):
                    z = 0.77 + t * (height - 0.10)
                    m.beam(
                        (x, Y + s * width * 0.19, z - 0.12),
                        (x + 0.036 * cos(j), Y + s * width * 0.22, z + 0.085 + 0.045 * sin(7 * j + s)),
                        0.22,
                        0.14,
                        "6c8838" if (s + j) % 3 else "789442",
                        6,
                    )
            if e.key != "A2":
                for t in (0.24, 0.71):
                    x = e.foot + (e.head - e.foot) * t
                    z = 0.62 + t * e.rise
                    m.beam((x, Y, z), (x, Y, z + 2.61), 0.094, 0.059, "68523e")
                    for a in np.arange(12) * 2.4:
                        dx, dy = xy(0.54, 0, a)
                        m.beam(
                            (x, Y, z + 2.45),
                            (x + dx, Y + dy, z + 2.85 + 0.42 * sin(a * 3)),
                            0.13,
                            0.012,
                            "526f38",
                            5,
                        )
        # L-shaped side approach between the outer wall and inclined bed.
        mid = CURB + e.rise * 0.44
        turn = y + sign * 15.55
        strip(m, (-97.30, turn, CURB), (-91.69, turn, mid), 1.62, PAVING, STONE, rails=(-1, 1))
        m.cuboid(-90.65, turn, -0.12, 2.08, 1.62, mid + 0.12, PAVING)
        strip(
            m,
            (-90.65, turn - sign * 0.81, mid),
            (-90.65, y + sign * e.width / 2, height),
            2.08,
            PAVING,
            STONE,
            rails=(-1, 1),
        )
    m.cuboid(e.foot - 0.52, y, CURB, 0.21, e.width + 1.6, 0.008, "393d3c")
    for dy in np.arange(-e.width / 2 - 0.7, e.width / 2 + 0.7, 0.12):
        m.cuboid(e.foot - 0.52, y + dy, CURB + 0.008, 0.22, 0.019, 0.012, "747776")


def sports_access(m, e):
    high = CURB + e.rise
    if e.key == "体育馆":
        mid = CURB + e.rise / 2
        strip(m, (-118.75, 269.32, CURB), (-118.75, 283.31, mid), 2.76, PAVING, STONE, rails=(-1, 1))
        m.cuboid(-120.18, 284.63, -0.12, 5.62, 2.64, mid + 0.12, PAVING)
        strip(m, (-121.56, 283.31, mid), (-121.56, 266.8, high), 2.86, PAVING, STONE, rails=(-1, 1))
        m.cuboid(-121.56, 264.735, -0.12, 2.86, 4.13, high + 0.12, PAVING)
        m.cuboid(-124.85, 264.735, -0.12, 3.72, 4.13, high + 0.12, PAVING)
    else:
        strip(m, (-119.15, 358, CURB), (-119.15, 374.5, high), 3.56, PAVING, STONE, rails=(-1, 1))
        m.cuboid(-119.75, 375.41, -0.12, 4.76, 1.82, high + 0.12, PAVING)
        m.cuboid(-121.97, e.y, high, 0.24, 4.86, 2.85, "29444e")
        m.cuboid(-121.64, e.y, high + 2.85, 1.32, 5.12, 0.21, "d2c7b7")
        for t in range(-2, 3):
            m.cuboid(-121.81, e.y + t, high, 0.1, 0.069, 2.85, METAL)


def build_entries():
    for e in entries:
        # The paving in front of the stairs interrupts the regular tree row.
        edge = -100.3 if e.key.startswith("A") else -109.8
        ground_keep.append(rect((edge + e.foot) / 2, e.y, abs(edge - e.foot), e.width + 1.8))
        ground_keep.append(e.apron.union(rect((e.foot + e.back) / 2, e.y, abs(e.back - e.foot), e.width)))
        m = Mesh(e.layer)
        high = CURB + e.rise
        run = (e.head - e.foot) / e.count
        m.cuboid((e.head + e.back) / 2, e.y, -0.12, abs(e.head - e.back), e.width, high + 0.12, PAVING)
        teaching = e.key.startswith("A")
        m.cuboid((e.foot + edge) / 2, e.y, -0.14, abs(e.foot - edge), e.width + 1.6, CURB + 0.14, "c5c2b9")
        lanes = (
            [(0, 7.29), *[(s * (4.595 + e.width / 2) / 2, e.width / 2 - 4.595) for s in (-1, 1)]]
            if teaching
            else [(0, e.width)]
        )
        for i in range(e.count):
            x = e.foot + (i + 0.5) * run
            top = CURB + (i + 1) * e.riser
            for dy, w in lanes:
                m.cuboid(x, e.y + dy, -0.12, abs(run), w, top + 0.085, "696766")
                m.cuboid(x, e.y + dy, top - 0.035, abs(run) + 0.014, w, 0.035, "b7b6b1")
                if teaching:
                    for s in (-1, 1):
                        m.cuboid(
                            x, e.y + dy + s * (w / 2 - 0.14), top, 0.001 + abs(run), 0.28, 0.008, "525354"
                        )
        if teaching:
            west_entrance(m, e)
        else:
            sports_access(m, e)
    # Opposing brick porticos on the main axis. Three shallow, continuous treads.
    for i, s, v in [(3, 1, 39.27), (4, -1, 40.11)]:
        B = layers3[f"block/B{i}"].frame(0, 0, A)
        for k in range(3):
            h = 0.20 + (k + 1) * 0.13
            B(276, s * (v - 3.45 + 0.42 * k), 0.08, 33.7, 0.42, h - 0.105, "948c81")
            B(276, s * (v - 3.45 + 0.42 * k), h - 0.025, 33.7, 0.43, 0.025, "cbc5b7")
        B(276, s * (v - 1.12), 0.08, 33.7, 2.56, 0.51, "c9c3b6")
        B(276, s * (v - 0.57), 0.59, 33.56, 0.12, 3.22, "273f47")
        for u in np.arange(260, 293):
            B(u, s * (v - 0.69), 0.59, 0.074, 0.12, 3.28, "535858")
        B(276, s * (v - 1.11), 3.79, 34, 2.58, 0.31, "e7e2d7")
        B(276, s * (v - 2.31), 4.10, 34, 0.32, 0.36, "b7603c")
        for u in range(262, 293, 6):
            B(u, s * (v - 1.81), 0.59, 0.92, 1.16, 3.87, "b7603c")
            B(u, s * (v - 1.81), 0.59, 1, 1.26, 0.12, "95664e")
        for u in (265, 277, 289):
            B(u, s * (v - 0.78), 0.6, 4.9, 0.16, 2.69, "304957")
            B(u, s * (v - 0.9), 3.21, 4.9, 0.11, 0.1, "898f8b")
            for j in range(-2, 3):
                B(u + j * 1.2, s * (v - 0.9), 0.6, 0.07, 0.11, 2.65, "898f8b")
