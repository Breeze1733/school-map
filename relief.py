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
        ny, nx = z.shape
        yy, xx = np.indices(z.shape)
        vertices = np.stack([x0 + 2 * xx, y0 + 2 * yy, z], axis=2)
        indices = np.arange(z.size).reshape(z.shape)[:-1, :-1]
        visible = cv2.dilate(z, np.ones((3, 3), np.uint8))[:-1, :-1] > 0.012
        faces = [(i, i + 1, i + nx + 1, i + nx) for i in indices[visible].tolist()]
        mesh.add(vertices.reshape(-1, 3).tolist(), faces, "7ca760")

        for key, rows in instances.items():
            if not key.startswith("trees/"):
                continue
            for k, (x, y, h, *rest) in enumerate(rows):
                u, v = (x - x0) / 2, (y - y0) / 2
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
