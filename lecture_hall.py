"""Academic lecture hall. Plan from 63801–63807, facade dimensions estimated from photos."""

from math import atan2, cos, hypot, pi, sin

from terrain import box, chain, ground_keep, layers3, np, water

LAYER = "block/学术大讲堂"
PANEL = "ba704f"
GLASS = "2c6872"
RIBBON = "274651"
FRAME = "34494b"
TRIM = "839596"
SLIT = "203a3e"
COPING = "cd9070"


def opening(B, x, z, width, height):
    """Flush shadow glass with a slightly proud reveal and draining sill."""
    B(x, -0.012, z, width, 0.064, height, SLIT)
    for end in (-1, 1):
        B(x + end * (width + 0.044) / 2, -0.036, z, 0.044, 0.12, height, FRAME)
    B(x, -0.039, z + height, width + 0.088, 0.12, 0.047, FRAME)
    B(x, -0.056, z - 0.056, width + 0.13, 0.156, 0.056, TRIM)


def curtain(B, width, low, high, bays, courses):
    """Local x runs along the wall. Negative y points outdoors."""
    B(width / 2, -0.055, low, width, 0.16, high - low, GLASS)
    for i in range(bays + 1):
        B(i * width / bays, -0.158, low, 0.074, 0.104, high - low, FRAME)
    for i in range(courses + 1):
        z = low + (high - low) * i / courses
        B(width / 2, -0.144, z - 0.033, width, 0.076, 0.066, FRAME)
    B(width / 2, -0.12, high + 0.033, width + 0.16, 0.266, 0.078, TRIM)


def pond_front(m, g, edges):
    # Carry the horizontal glass and shading rails around the curved hall.
    # Stop at the tower return: the lower east wing has a solid red face.
    def belt(depth):
        band = g.buffer(depth).difference(box(78.76 + depth, 40, 120, 54))
        return band.difference(box(30, BACK - 0.2, EAST + 0.22, 96))

    m.skin(belt(0.22), 7.6, RIBBON, 2.33)
    rails = belt(0.37)
    for k in range(6):
        z = 2.53 + k * 0.91
        m.skin(rails, z + 0.07, "779299", z)
    m.skin(belt(0.31), 7.71, TRIM, 7.6)

    # The drawing runs clockwise. Reverse each edge to put the outside at -y.
    for i in range(4, len(edges) - 1):
        if i == 22:
            continue  # Open side of the northwest stair.
        x, y = edges[i + 1]
        dx, dy = edges[i][0] - x, edges[i][1] - y
        length = hypot(dx, dy)
        B = m.frame(x, y, atan2(dy, dx))
        bays = max(1, round(length / 1.78))
        for j in range(bays):
            u = (j + 0.5) * length / bays
            if i != 23 or x - u > EAST + 0.22:
                B(u, -0.264, 2.33, 0.072, 0.128, 5.27, FRAME)
        if 4 <= i <= 11:
            # Each vent stays on a single chord, including the two short ends.
            opening(B, length / 2, 1.64, length - 0.64, 0.27)
        if i == 6:
            opening(B, length / 2, 9.78, 0.38, 2.13)
        elif i == 5:
            opening(B, length / 2, 8.49, length - 0.89, 0.55)
    # Wrap the turquoise screen from the curved wall return onto the shaft.
    x, y = edges[4]
    X, Y = edges[3]
    angle = atan2(Y - y, X - x)
    curtain(m.frame(x + 1.55 * cos(angle), y + 1.55 * sin(angle), angle),
            3.79, 7.72, 20.23, 3, 10)


def tower_and_wing(m, edges):
    # Taller shaft, deep cap and a narrow high window turning around the corner.
    B = m.frame(78.66, 49.7, 0)
    B(2.57, 2.23, 0.16, 5.14, 4.46, 21.51, PANEL)
    B(2.57, 2.23, 21.67, 5.32, 4.64, 0.16, COPING)
    curtain(B, 1.88, 0.31, 20.23, 2, 16)
    opening(B, 2.96, 19.06, 2.06, 0.83)
    opening(m.frame(83.8, 49.7, pi / 2), 0.65, 19.06, 1.16, 0.83)
    B(0.94, -0.115, 20.35, 2.06, 0.3, 0.23, PANEL)

    # The glazed vertical break and louvred opening are visible in camp-30.
    x, y = edges[1]
    curtain(m.frame(x + 10.82, y, 0), 4.18, 0.34, 16.38, 3, 14)
    W = m.frame(x, y, 0)
    opening(W, 3.76, 11.78, 2.09, 0.52)
    opening(W, 3.76, 2.08, 2.43, 5.58)
    for i in range(8):
        W(3.76, -0.138, 2.43 + i * 0.69, 2.61, 0.23, 0.082, "a6b4b1")
    W(3.76, -0.071, 2.11, 2.39, 0.082, 1.12, GLASS)


def build(m, g):
    # The ground and standard-storey chains have different north edges.
    # Keep the original notch in both, and only cut the photographed stair.
    base = chain(22228, 22234)
    recess = box(30, BACK, EAST, 96)
    plinth = base.buffer(3.2).difference(box(WEST, BACK, 120, 96))
    plinth = plinth.difference(box(113, 54, 120, 96)).difference(water.buffer(0.44))
    m.skin(plinth, 0.29, "d3ccc2", -0.32)
    # Keep the long opaque quads intact for occlusion. Bury the foot
    # below the terrain even where a long edge spans a local dip.
    m.skin(base.difference(recess), 7.71, "975e4a", -0.60, PANEL)
    m.skin(g, 16.65, "975e4a", 7.71, PANEL)
    q = g.intersection(box(24, 40, 83, 99))
    m.skin(q, 20.4, "455d6b", 16.65, PANEL)
    for k in range(16):
        x = 25 + 3.55 * k
        m.skin(q.intersection(box(x, 40, x + 0.1, 99)), 20.5, "779299", 20.4)
    m.cuboid(94, 75, 16.6, 21, 31, 3, PANEL)
    pond_front(m, base, list(base.exterior.coords))
    tower_and_wing(m, list(g.exterior.coords))
    p = box(84, 47, 111, 49.1).difference(water)
    m.skin(p, 0.49, "bdb6a5", 0.012)
    m.skin(p.buffer(-0.22), 0.91, "537634", 0.46)
    ground_keep.append(p)


# Northwest recess. The stair layer gives cross-lines, not individual rises.
WEST, EAST = 42.718, 55.103
BACK, HEAD, FOOT, FRONT = 77.4, 80.103, 87.099, 95.23
LEFT, RIGHT = 43.24, 54.78
SHORE = 98.0
COUNT, RISE = 21, 0.15
RUN = (FOOT - HEAD) / COUNT
TOP = COUNT * RISE
TREAD, RISER, APRON, LANDING = "c7b9aa", "887971", "c4b7a9", "d4c5b3"
LIGHT = "fff1ce"
DECK = (TREAD, APRON, LANDING)


def entrance(grid, meta):
    """Append rigid stairs after grading so trim density cannot bias the hall datum."""
    from grades import level

    m = layers3[LAYER]
    base = round(float(level(grid, np.array([[48.8, 98.0]]))[0]) + 0.1, 2)
    ceiling = meta["floors"][LAYER] + 7.71 - base
    meta["lectureEntry"] = dict(start=len(m.v), base=base, bounds=[WEST, BACK, EAST, FRONT],
                                head=HEAD, foot=FOOT, rise=RISE, count=COUNT)
    # The middle of the apron rolls down to the paving at the shore.
    m.skin(box(WEST, FOOT, EAST, FRONT), 0, APRON, -0.86, RISER)
    # Match the crossfall at each terrain grid line. Keep the toe just
    # above the field so even the lowest sample fits the unsigned walk map.
    xs = [45, 46, 48, 50, 52, 53]
    zs = level(grid, np.array([(x, SHORE) for x in xs])) + 0.012 - base
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        m.quad((a, FRONT, 0), (b, FRONT, 0), (b, SHORE, zs[i + 1]), (a, SHORE, zs[i]), APRON)
        m.quad((a, SHORE, zs[i]), (b, SHORE, zs[i + 1]), (b, SHORE, -0.5), (a, SHORE, -0.5), RISER)
    for x, z in [(xs[0], zs[0]), (xs[-1], zs[-1])]:
        m.quad((x, FRONT, 0), (x, SHORE, z), (x, SHORE, -0.5), (x, FRONT, -0.5), RISER)
    m.skin(box(LEFT, BACK, RIGHT, HEAD), TOP, LANDING, -0.9, RISER)
    for i in range(COUNT):
        y = FOOT - i * RUN
        z = (i + 1) * RISE
        m.skin(box(LEFT, y - RUN, RIGHT, y), z, TREAD, -0.86, RISER)
        m.cuboid((LEFT + RIGHT) / 2, y + 0.009, z - 0.033, RIGHT - LEFT, 0.018, 0.033, "e3d8c6")

    # Solid brick cheeks, sloping capstones and rails returning on the landing.
    for x0, x1, x in [(WEST, LEFT, LEFT - 0.13), (RIGHT, EAST, RIGHT + 0.12)]:
        for y0, y1, h0, h1 in [(BACK, HEAD, TOP, TOP), (HEAD, FOOT, TOP, 0)]:
            def h(x, y):
                return h0 + 0.34 + (h1 - h0) * (y - y0) / (y1 - y0)

            m.skin(box(x0, y0, x1, y1), h, COPING, -0.85, PANEL)
            m.beam((x, y0, h0 + 1.02), (x, y1, h1 + 1.02), 0.043, 0.043, "c7ccca")
        for y in [BACK + 0.3, *np.linspace(HEAD, FOOT, 7)]:
            z = min(TOP, (FOOT - y) * RISE / RUN)
            m.cuboid(x, y, z + 0.30, 0.055, 0.055, 0.72, TRIM)

    # North-facing vestibule, double doors on the left as seen from outside.
    B = m.frame(EAST, BACK, pi)
    width = EAST - WEST
    curtain(B, width, TOP, ceiling - 0.19, 12, 6)
    for i in range(4):
        u = 1.02 + (i + 0.5) * 1.03
        B(u, -0.24, TOP, 1.02, 0.19, 2.51, "345969")
        B(u - 0.49, -0.347, TOP, 0.054, 0.073, 2.51, TRIM)
        B(u + (0.38 if i % 2 == 0 else -0.38), -0.401, TOP + 0.81, 0.034, 0.093, 0.54, "ddd6bd")
    B(3.075, -0.333, TOP + 2.51, 4.23, 0.18, 0.094, TRIM)
    # The old side door projected past the ground-floor return. The
    # photograph shows side openings but does not resolve their station.

    # Panelled soffit beneath the upper-floor outline. Two rows of flush lights.
    mid = (EAST + WEST) / 2
    m.cuboid(mid, (BACK + 92.03) / 2, ceiling - 0.072, width, 92.03 - BACK, 0.08, "625950")
    for i in range(8):
        for j in range(10):
            m.cuboid(WEST + (i + 0.5) * width / 8, BACK + (j + 0.5) * 1.46, ceiling - 0.11,
                     width / 8 - 0.029, 1.434, 0.045, "bfae99")
    for x in (mid - 2.32, mid + 2.32):
        for j in range(8):
            y = BACK + (j + 1.5) * 1.46
            m.cuboid(x, y, ceiling - 0.146, 0.62, 0.68, 0.055, FRAME)
            m.cuboid(x, y, ceiling - 0.156, 0.53, 0.59, 0.021, LIGHT)
