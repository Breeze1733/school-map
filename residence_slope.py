"""The split approach between C10 and C11, south of the C12 cross street."""

from terrain import *
from residence_site import graded_surface

# The paired edges belong to the straight part of the uphill walk. Positions
# of the steps and the planting strip are estimates from adjacent panoramas.
WEST, EAST = points(57160)[0][0], points(57156)[0][0]
CENTRE = -528.5
WIDTH = 7
FOOT = 544
COUNTS = (13, 12)
TREAD, RISER, REST = 0.34, 0.144, 1.9
MID = FOOT - COUNTS[0] * TREAD
TOP = MID - REST - COUNTS[1] * TREAD
RISE = sum(COUNTS) * RISER
STAIRS = "entry/C10-C11"
# Open out into the paved area at the west entrance to C10. Follow the
# three curved returns, including the arc around the southern green.
RAMP = P(
    [
        (WEST, 548),
        (EAST, 548),
        *points(57323),
        *reversed(points(57157)),
        *points(57399),
        *points(57214),
        *reversed(points(57213)),
        *points(57203),
        points(56848)[0],
        *points(57204),
        (WEST, 502),
    ]
)
APRON = box(-535, FOOT, EAST, 555)
LANDING = box(CENTRE - WIDTH / 2, TOP - 1.66, CENTRE + WIDTH / 2, TOP)
UPPER = box(-535, 526.2, -524.8, TOP).difference(LANDING)
GARDEN = box(-524.8, 526.2, WEST, 546)
PAVED = RAMP.union(APRON)
CLEAR = PAVED.union(box(-535, 526.2, WEST, FOOT))
COURT = box(EAST, 525.73, -478.4, 528.01)


def fit_slope(field, rows, x, y):
    """Fit the through road first, then rise independently on its south side."""
    # The capture van wandered across the carriageway. Compare along
    # the street axis, keeping the observed changes in longitudinal grade.
    samples = sorted((a, z + 0.5) for _, a, b, z in rows if -618 < a < -420 and 553 < b < 559)
    xs, zs = np.array(samples).T
    base = round(float(np.interp(CENTRE, xs, zs)) + 0.18, 2)

    def smooth(t):
        t = np.clip(t, 0, 1)
        return t * t * (3 - 2 * t)

    weight = smooth((x - xs[0] + 14) / 14) * smooth((xs[-1] + 14 - x) / 14)
    weight = weight * smooth((13 - abs(y - 558)) / 10)
    field += weight * (np.interp(x, xs, zs) - field)

    # The stairs reach the higher ground sooner than the parallel ramp.
    # Interpolate through the planted bank, not across the paving itself.
    # Keep the grid just under the treads. Outside the staircase let the
    # earth bank spread over a longer run so the stair profile does not
    # continue under the entire north wing of C11.
    steps = np.interp(
        y,
        [TOP - 1.6, TOP, MID - REST, MID, FOOT],
        [RISE, RISE - 0.12, COUNTS[0] * RISER - 0.14, COUNTS[0] * RISER - 0.14, 0],
    )
    bank = RISE * smooth((550 - y) / 24)
    steps = steps + smooth((-534 - x) / 12) * (bank - steps)
    ramp = RISE * np.clip((546 - y) / 44, 0, 1)
    height = base + steps + smooth((x + 524) / 6) * (ramp - steps)
    blend = smooth((554 - y) / 8) * smooth((y - 466) / 32)
    blend = blend * smooth((x + 603) / 69) * smooth((-426 - x) / 84)
    field += blend * (height - field)
    return base


def approach():
    ground_keep.extend([CLEAR, COURT])
    m = Mesh("paths/C10-C11")

    # Keep the junction flush, including the opening in the street kerb.
    def paving(x, y):
        return -0.012 + 0.082 * np.clip((553.9 - y) / 5, 0, 1)

    graded_surface(m, PAVED.difference(drive), paving, "a39f96")
    graded_surface(m, UPPER, 0.07, "bdb6a8")

    # Three short striped posts at the lower end, clear of both edges.
    for x in np.linspace(WEST + 1.4, EAST - 1.4, 3):
        for j in range(5):
            z = 0.07 + j * 0.15
            m.beam((x, 546, z), (x, 546, z + 0.15), 0.077, 0.077, "bc4338" if j % 2 == 0 else "e5e5de")

    # Root the planter in the actual slope. Its two long edges rise at
    # different rates. Keep the lower kerb parallel to the ramp.
    graded_surface(m, GARDEN, 0.18, "647342")
    m.skin(GARDEN.difference(GARDEN.buffer(-0.26)).segmentize(0.5), 0.48, "c3b9a9", -0.08, "938a7e")
    m.skin(box(-535, TOP, -532.18, FOOT).segmentize(0.6), 0.19, "587442", -0.1)

    # Use a single datum for horizontal treads and the intermediate rest.
    stair = Mesh(STAIRS)
    start = FOOT
    z = 0.07
    for flight, count in enumerate(COUNTS):
        for j in range(count):
            z += RISER
            y = start - (j + 0.5) * TREAD
            stair.cuboid(CENTRE, y, z - 0.58, WIDTH, TREAD, 0.58, "aba59c")
            stair.cuboid(CENTRE, y + TREAD / 2 - 0.025, z, WIDTH, 0.05, 0.008, "e1ddd4")
        end = start - count * TREAD
        for side in (-1, 1):
            x = CENTRE + side * (WIDTH / 2 + 0.1)
            for j in range(count):
                u = start - j * TREAD
                a = z - (count - j) * RISER + 0.45
                stair.cuboid(x, u - TREAD / 2, a - 0.95, 0.2, TREAD, 0.95, "b2ab9e")
                stair.beam((x, u, a + RISER), (x, u - TREAD, a + 2 * RISER), 0.16, 0.16, "d2cbbd", 4)
        if flight == 0:
            stair.cuboid(CENTRE, end - REST / 2, z - 0.55, WIDTH, REST, 0.55, "a69e92")
            for side in (-1, 1):
                stair.cuboid(
                    CENTRE + side * (WIDTH / 2 + 0.1), end - REST / 2, z - 0.45, 0.21, REST, 1.04, "bcb6a9"
                )
        start = end - REST
    stair.cuboid(CENTRE, TOP - 0.83, z - 0.58, WIDTH, 1.66, 0.58, "bdb6a8")


def planting(shrub):
    # Break up the foliage and follow the planted bank without putting
    # trunks on either approach. Keep the random sequence local to this bed.
    rng = random.Random(57160)
    for x in np.arange(-524.0, WEST - 0.5, 0.81):
        for y in np.arange(527, 545.6, 0.79):
            shrub.inst(
                x + rng.uniform(-0.16, 0.16),
                y + rng.uniform(-0.15, 0.15),
                0.28,
                rng.uniform(0.68, 0.94),
                rng.uniform(0, pi),
                rng.uniform(0.59, 1.02),
            )
    for x in (-534.25, -533.4, -532.8):
        for y in np.arange(TOP + 0.57, FOOT - 0.18, 0.81):
            shrub.inst(x, y, 0.26, 0.66, rng.uniform(0, pi), 0.69)
