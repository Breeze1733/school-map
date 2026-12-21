"""Local relief from the planning sheet. XY in metres, contour interval assumed 1 m."""

import cv2
from terrain import *

# Outermost to innermost. The open arcs south of the concert hall are
# closed along the building side, then tapered before reaching the facade.
HILLS = [
    [30577, 35760, 35759, 35764, 35761, 35762, 35763, 35765, 35739, 35835],
    [36695, 36728, 36727, 36726, 36725, 36724],
    [45490, 45491, 45492, 45493],
    [46345, 46346],
]


def build_relief():
    mesh = Mesh("relief/山体")
    protect = join([border, water, disk(0, 0, 68), *blocks, *ground_keep])
    for ids in HILLS:
        rings = [shape(i) for i in ids]
        a, b, c, d = rings[0].bounds
        x0, y0 = floor(a) - 6, floor(b) - 6
        size = (ceil(d) - y0 + 7, ceil(c) - x0 + 7)

        def raster(geometry):
            mat = np.zeros(size, np.uint8)
            for part in parts(geometry):
                paths = [
                    np.rint(np.array(r.coords) - (x0, y0)).astype(np.int32)
                    for r in (part.exterior, *part.interiors)
                ]
                cv2.fillPoly(mat, paths, 1)
            return mat

        def inside_distance(mask):
            return cv2.distanceTransform(mask, cv2.DIST_L2, 5)

        # Interpolate between consecutive contours using distance to both.
        z = np.zeros(size, np.float32)
        outer = raster(rings[0])
        for ring in rings[1:]:
            inner = raster(ring) & outer
            a_dist = inside_distance(outer)
            b_dist = inside_distance(1 - inner)
            z += a_dist / np.maximum(a_dist + b_dist, 1)
            outer = inner
        z += np.minimum(1, inside_distance(outer) * 0.09)
        clearance = inside_distance(1 - raster(protect.intersection(box(x0, y0, c + 5, d + 5))))
        z = np.minimum(z, np.maximum(0, clearance - 3) * 0.31)
        z = cv2.GaussianBlur(z, (5, 5), 1.1)
        # Use one indexed grid for rendering, plant bases and the walk raster.
        z = z[::2, ::2]
        emit_grid(mesh, z, x0, y0, 2, "7ca760")
    build_banks(protect)


def emit_grid(mesh, z, x0, y0, spacing, tone):
    """Index the actual triangle split both for vertex heights and plant bases."""
    ny, nx = z.shape
    yy, xx = np.indices(z.shape)
    vertices = np.stack([x0 + spacing * xx, y0 + spacing * yy, z], axis=2)
    indices = np.arange(z.size).reshape(z.shape)[:-1, :-1]
    visible = cv2.dilate(z, np.ones((3, 3), np.uint8))[:-1, :-1] > 0.012
    faces = [(i, i + 1, i + nx + 1, i + nx) for i in indices[visible].tolist()]
    mesh.add(vertices.reshape(-1, 3).tolist(), faces, tone)

    for key, rows in instances.items():
        if not key.startswith("trees/"):
            continue
        for k, (x, y, h, *rest) in enumerate(rows):
            u, v = (x - x0) / spacing, (y - y0) / spacing
            if not (0 <= u < nx - 1 and 0 <= v < ny - 1):
                continue
            i, j = floor(u), floor(v)
            u, v = u - i, v - j
            base = (
                (1 - max(u, v)) * z[j, i]
                + min(u, v) * z[j + 1, i + 1]
                + max(0, u - v) * z[j, i + 1]
                + max(0, v - u) * z[j + 1, i]
            )
            if base > 0.012:
                rows[k] = (x, y, h + float(base), *rest)


# Pairs of flanking open contours on the 山体 layer, not absolute elevations.
# Model modest grassy banks within the existing green polygons. The cap is a
# visual estimate in metres and is further limited by the available runout.
BANKS = [
    (44348, 44347, 0.94),
    (45494, 45498, 1.4),
    (44359, 44364, 1.62),
    (44349, 44355, 1.24),
    (44377, 44380, 1.04),
    (44381, 44386, 1.1),
    (44388, 44395, 1.74),
    (44601, 44604, 1.21),
    (43619, 43621, 0.83),
    (43615, 43618, 1.07),
]


def build_banks(protect):
    mesh = Mesh("relief/体育区绿坡")
    # One shared grid per corridor. Use max across adjoining slopes so
    # a plant at a seam is lifted only once.
    for pairs in (BANKS[:8], BANKS[8:]):
        lines = [(L(points(i)), L(points(j)), height) for i, j, height in pairs]
        mask = join(l.buffer(7) for a, b, h in lines for l in (a, b))
        allowed = mask.intersection(landscape).difference(protect.buffer(0.65))
        x0, y0, X, Y = map(floor, mask.bounds)
        x0 -= 2
        y0 -= 2
        z = np.zeros((Y - y0 + 4, X - x0 + 4), dtype=np.float32)
        for a, b, h in lines:
            if a.length < 1 or b.length < 1:
                continue
            if dist(a.coords[0], b.coords[-1]) < dist(a.coords[0], b.coords[0]):
                b = b.reverse()
            samples = np.linspace(0, 1, ceil(max(a.length, b.length)) + 1)
            spine = L(
                [
                    mix(
                        a.interpolate(t, normalized=True).coords[0],
                        b.interpolate(t, normalized=True).coords[0],
                        0.5,
                    )
                    for t in samples
                ]
            )
            left, low, right, high = spine.buffer(6).bounds
            rows = slice(floor(low) - y0, ceil(high) - y0 + 1)
            cols = slice(floor(left) - x0, ceil(right) - x0 + 1)
            ys, xs = np.mgrid[rows, cols]
            loc = sh.points(xs + x0, ys + y0)
            # Cosine crest with tapered ends. Distance to the allowed polygon
            # controls slope at a pavement, wall or competing terrain surface.
            along = sh.line_locate_point(spine, loc)
            fade = np.clip(np.minimum(along, spine.length - along) / 5.5, 0, 1)
            width = np.clip(spine.distance(a) + spine.distance(b) + 2.75, 3.5, 6)
            d = np.clip(sh.distance(loc, spine) / width, 0, 1)
            surface = h * fade * (0.5 + 0.5 * np.cos(pi * d))
            local = allowed.intersection(box(left - 3, low - 3, right + 3, high + 3))
            if local.is_empty:
                continue
            run = np.where(sh.contains_xy(local, xs + x0, ys + y0), sh.distance(loc, local.boundary), 0)
            zz = np.minimum(surface, np.maximum(run - 1.35, 0) * 0.36)
            z[rows, cols] = np.maximum(z[rows, cols], zz)
        z = cv2.GaussianBlur(z, (3, 3), 0.72)
        emit_grid(mesh, z, x0, y0, 1, "789e50")
        print("Sports banks", len(pairs), round(float(z.max()), 2), int((z > 0.15).sum()), "m²")
