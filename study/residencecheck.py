"""Read the exported grid. Report a repeatable 30 m street profile per residence."""

import base64
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

sys.path.insert(0, ".")
from grades import level, NX, NY
from terrain import roads
from calibrate import labels
import residence_fronts as fronts

with gzip.open("web/campus.gz") as f:
    meta = json.loads(f.read(int.from_bytes(f.read(4), "little")))
data = meta["grade"]
grid = np.frombuffer(base64.b64decode(data["cm"]), "<u2").reshape(NY, NX) * 0.01
rows = [
    row
    for file in ("road-levels", "residence-levels")
    for row in json.loads(Path("source", file + ".json").read_text())
]
assert len({i for i, *_ in rows}) == len(rows)
tree = cKDTree([r[1:3] for r in rows])

# Choose the fronting or adjoining road explicitly. A blind nearest
# neighbour can select the ring road instead of a courtyard street.
streets = {
    "C": [39, 38, 40, 13, 13, 7, 13, 20, 19, 14, 14, 31, 32, 0, 7, 22, 14],
    "D": [21, 21, 7, 7, 13],
}
print("| 楼栋 | 参照路 | 方向 | 30 米内升降 | 参考点到最近采样点 |")
print("|---|---|---|---:|---:|")
for group, indices in streets.items():
    for number, i in enumerate(indices, 1):
        key = group + str(number)
        name = key + (" 宿舍" if group == "C" else " 教师宿舍")
        x, y, h = meta["tags"][name]
        axis = roads[i][0]
        s = np.clip(axis.project(sh.Point(x, y)), 15, axis.length - 15)
        xy = sh.get_coordinates(sh.line_interpolate_point(axis, np.linspace(s - 15, s + 15, 61)))
        dx, dy = xy[-1] - xy[0]
        direction = "向东" if abs(dx) > abs(dy) else "向北"
        if (dx if direction == "向东" else dy) < 0:
            xy = xy[::-1]
        z = level(grid, xy)
        distance = tree.query(xy[30])[0]
        assert abs(z[30] - data["floors"]["block/" + name]) < 3, key
        assert np.max(abs(np.diff(z))) < 0.05, key
        print(f"| {key} | {labels[i]} | {direction} | {z[-1]-z[0]:+.2f} | {distance:.0f} |")

# Compare changes on the same capture pass, including the reversal
# near D4, the C5 shoulder and the crest and trough north of C13–15.
for run in ["1019", "1353", "1354", "1210", "1257", "1522", "1523", "1524", "1531", "1532"]:
    v = np.array([r[1:] for r in sorted(rows) if r[0][16:20] == run])
    observed = v[:, 2]
    predicted = level(grid, v[:, :2])
    residual = predicted - observed
    print(run, len(v), "span of residuals", round(np.ptp(residual), 3))
    assert np.ptp(residual) < 0.25, run
    if run in ("1257", "1522"):
        peak = np.argmax(observed)
        assert abs(np.argmax(predicted) - peak) <= 1
        assert predicted[peak] > max(predicted[0], predicted[-1])
        if run == "1257":
            assert abs(np.argmin(predicted) - np.argmin(observed)) <= 1

for key, x, y in [
    (fronts.C4, fronts.CX, fronts.C4_FOOT),
    (fronts.D5, fronts.D5_FOOT, 229.71),
    (fronts.RAMP, fronts.RX, 230),
]:
    assert abs(level(grid, np.array([[x, y]]))[0] - data["thresholds"][key]) < 0.01
ramp = level(grid, np.array([[fronts.RX, y] for y in np.arange(220, 231)]))
assert min(np.diff(ramp)) > 0.12

# Use a later capture only to check the direction of longer intervals.
# Its Z origin and camera height differ even where the plan tracks overlap.
check = json.loads(Path("source/residence-check-2022.json").read_text())
assert set(r[0] for r in rows).isdisjoint(r[0] for r in check)
for name, passes in [("西南", ("1258",)), ("中环", ("1107",)), ("西", ("1450", "1451")), ("北", ("1556",))]:
    v = np.array([r[1:] for r in check if r[0][16:20] in passes])
    z = level(grid, v[:, :2])
    cuts = [0, len(v) - 1]
    if name == "北":
        cuts[1:1] = [v[:, 2].argmin(), v[:, 2].argmax()]
    observed = np.diff(v[cuts, 2])
    model = np.diff(z[cuts])
    print(name, "2022 relative change", observed.round(2), "model", model.round(2))
    assert np.all(model * observed > 0)
