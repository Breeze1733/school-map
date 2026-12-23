"""Residence survey wing endpoints, original sheet pixels, heights in metres."""

from terrain import *
from residence_site import CENTRES, CLEAR, DOOR, PORTAL_Y, STAIR_BASE, open_bay, portal

data = json.loads(Path("source/residences.json").read_text())
ivory = "e8e6db"
rail = "485359"
dark = "294659"
metal = "8c999a"
court_plants = []


def street_bays(B, w, d, f, step, s, c):
    # Recessed orange infill and a white structural frame on the street-facing gallery.
    n = round(w / 3.59)
    pitch = w / n
    v = d * 0.5 * s
    for i in range(n + 1):
        u = i * pitch - w * 0.5
        B(u, v - s * 0.13, 0.17, 0.39, 0.4, f * step, ivory)
        if i == n:
            continue
        for j in range(f):
            z = 0.18 + step * j
            B(
                u + pitch * 0.5,
                v - s * 1.394,
                z + 0.27,
                pitch - 0.04,
                0.18,
                step - 0.36,
                "64584a" if j == 0 else "435764",
            )
            if j == 0:
                B(u + pitch * 0.5, v - s * 1.26, z + 0.39, 0.95, 0.13, 2.24, "716c5d")
                B(u + pitch * 0.5, v - s * 1.18, z + 2.71, 0.91, 0.078, 0.43, "293f48")
                B(u + pitch * 0.22, v - s * 1.21, z + 0.4, 0.084, 0.21, 2.88, "c5b3a6")
                B(u + pitch * 0.59, v - s * 1.182, z + 1.44, 0.21, 0.081, 0.058, metal)
                for du in (-0.518, 0.518):
                    B(u + pitch * 0.5 + du, v - s * 1.17, z + 0.39, 0.07, 0.135, 2.72, "aea69b")
                for du in (0.18, 0.82):
                    B(u + pitch * du, v - s * 1.25, z + 1.34, 0.716, 0.15, 1.29, "304957")
                    B(u + pitch * du, v - s * 1.148, z + 2.31, 0.716, 0.059, 0.063, metal)
                continue
            off = 0.82 if i % 2 else 0.18
            B(u + pitch * off, v - s * 0.39, z + 0.38, pitch * 0.35, 0.27, step - 0.54, c)
            B(u + pitch * (1 - off), v - s * 1.26, z + 0.45, 0.073, 0.11, step - 0.63, metal)
            B(u + pitch * 0.5, v - s * 0.39, z + 1.26, pitch - 0.42, 0.086, 0.08, rail)
            B(u + pitch * 0.5, v - s * 0.29, z + step - 0.54, pitch - 0.38, 0.23, 0.23, ivory)
            for t in range(1, 7):
                B(u + pitch * t / 7, v - s * 0.41, z + 0.65, 0.038, 0.051, 0.62, rail)
            if i % 2 == 0 and j > 1:
                # A paired bay shares the pipe chase. Outdoor units appear on only some bays.
                if j == 2:
                    B(u + 0.32, v + s * 0.17, z, 0.089, 0.09, (f - j) * step, "acb2ab")
                if (i + j) % 3:
                    B(u + 0.61, v + s * 0.29, z + 0.43, 0.87, 0.56, 0.62, "d7d8cf")
                    B(u + 0.55, v + s * 0.58, z + 0.5, 0.57, 0.056, 0.48, "737d7f")
                    for t in range(4):
                        B(u + 0.55, v + s * 0.62, z + 0.57 + 0.107 * t, 0.58, 0.044, 0.024, "aeafa9")
    for j in range(f):
        z = 0.18 + step * j
        B(0, v, z, w, 0.28, 0.65, ivory)
        B(0, v - s * 0.37, z + step - 0.17, w, 0.88, 0.2, ivory)
    B(0, v, 0.18 + f * step, w, 0.28, 0.81, ivory)


def housing(number, g):
    key = f"C{number} 宿舍"
    m = Mesh("block/" + key)
    h = data["HEIGHTS"][number]
    tags[key] = [*g.centroid.coords[0], h]
    blocks.append(g)
    rng = random.Random(740 + number)
    occupied = []
    m.wings = []
    m.south_steps = {}
    for x, y, X, Y, f, *depth in data["WINGS"][str(number)]:
        a = atan2(y - Y, X - x)
        w = hypot(X - x, Y - y) * 0.661
        d = (depth or [14])[0] * 0.661
        cx = ((X + x) * 0.5 - 1064) * 0.661
        cy = (1336 - (Y + y) * 0.5) * 0.661
        through = number in CENTRES and f == 4
        if through:
            # Centre the shallow connecting wings on the drawn wall lines.
            cy = PORTAL_Y[number]
            d = 10.09
        B = m.frame(cx, cy, a)
        m.wings.append((len(m.v), rect(cx, cy, w, d, a), through))
        c = ["b66847", "bb704b", "b56140", "c27851"][number % 4]
        occupied.append(rect(cx, cy, w, d, a))
        if f == 1 or d < 4.8:
            for i in range(f):
                z = 3.37 * (i + 1)
                B(0, 0, z, w + 0.28, d + 0.12, 0.29, ivory)
                for sign in (-1, 1):
                    if i:
                        B(0, sign * (d / 2 - 0.1), z - 2.35, w, 0.14, 0.13, rail)
                    for u in np.linspace(0.46 - w / 2, w / 2 - 0.46, 1 + ceil(w / 5)):
                        B(u, sign * (d / 2 - 0.37), z - 3.37, 0.38, 0.35, 3.43, ivory)
            if f == 1:
                from groundstudy import storage

                storage(number, m, cx, cy, a, w, d)
                for side in [-1, 1]:
                    for z in (3.91, 4.26, 4.63):
                        B(0, side * (d / 2 - 0.12), z, w, 0.057, 0.061, rail)
                    for u in np.linspace(-w / 2, w / 2, ceil(w / 1.35) + 1):
                        B(u, side * (d / 2 - 0.12), 3.65, 0.067, 0.067, 1.02, rail)
                B(0, 0, 0.17, w * 0.54, d - 0.75, 3.2, ivory)
                for side in (-1, 1):
                    B(0, side * (d / 2 - 0.34), 1.1, w * 0.41, 0.12, 1.55, dark)
                    for t in range(-3, 4):
                        B(t * w * 0.058, side * (d / 2 - 0.25), 1.11, 0.063, 0.09, 1.52, metal)
            continue
        step = 3.36 if number > 6 else 3.51
        H = f * step + 0.18
        if through:
            B = open_bay(B, CENTRES[number] - cx, step + 0.18)
            portal(m, number, cy, d, step + 0.18)
        B(0, 0, 0.06, w, d - 2.87, H, c)
        if through and number == 8:
            # Keep the photographed raised door and its return stair west of the through bay.
            front = DOOR
            entrance = Mesh("entry/C8")
            door = entrance.frame(front, cy, a)
            door(-1, d / 2 + 0.21, 0.21, 11.2, 0.65, 6.51, ivory)
            door(2, d / 2 + 0.56, 1, 4.71, 0.48, 7.32, c)
            door(-3.59, d / 2 + 0.57, 1.32, 3.68, 0.21, 2.94, "30464b")
            door(-3.59, d / 2 + 1.43, 4.22, 4.03, 2.17, 0.22, ivory)
            for t in (-5.34, -4.43, -3.59, -2.73, -1.83):
                door(t, d / 2 + 0.69, 1.32, 0.074, 0.13, 2.86, metal)
            door(-3.59, d / 2 + 0.69, 3.57, 3.69, 0.12, 0.081, metal)
            for t in (-4.62, -2.56):
                door(t, d / 2 + 1.76, 4.17, 0.49, 0.29, 0.061, "fcf6df")
            # West facing return stair off the front landing, from the C8 opening photograph.
            for j in range(8):
                door(-9.66 + j * 0.35, d / 2 + 1.92, 0.17, 0.354, 2.61, 0.143 * (j + 1), "bbb4ac")
            door(-4.34, d / 2 + 1.92, 0.17, 5.58, 2.61, 1.14, "c1b9ae")
            for v in (d / 2 + 0.67, d / 2 + 3.16):
                for j in range(4):
                    door(-9.69 + j * 0.87, v, 0.22 + 0.355 * j, 0.082, 0.075, 1.13, metal)
                for z in (0.54, 0.85, 1.19):
                    entrance.beam(
                        (front - 9.83, cy + v, z), (front - 7.07, cy + v, z + 1.14), 0.044, 0.044, metal, 6
                    )
                    door(-4.32, v, z + 1.14, 5.53, 0.077, 0.07, metal)
            p = STAIR_BASE.difference(drive)
            entrance.skin(p, 0.168, "bc9079", -0.2)
            ground_keep.append(p)
            for t in range(-10, 5):
                door(t, 7.82, 0.17, 0.041, 1.43, 0.009, "cda997")
        # Face the access gallery into the courtyard. The outer elevation has paired windows.
        inner = 1 if (g.centroid.y - cy) * cos(a) - (g.centroid.x - cx) * sin(a) > 0 else -1
        if number in [8, 9]:
            inner = -1 if number == 8 else 1
        if number in [10, 11] and cy > 535:
            inner = -1
        if number in [10, 11] and cy < 520 and cy > 506:
            inner = 1
        if number == 17 and cy < 580:
            inner = 1
        bays = max(2, round(w / 3.46))
        gap = w / bays
        for j in range(f):
            B(0, 0, j * step + 0.18, w + 0.04, d, 0.24, ivory)
        for s in (-1, 1):
            v = s * d / 2
            # Projecting blank end walls, a narrow slot and the raised brick opening above.
            u = s * (w / 2 - 0.17)
            B(u, 0, 0.15, 0.49, d, H + 0.43, c)
            if f >= 5 and w > 18:
                for t in [-1, 1]:
                    B(u + s * 0.3, t * d * 0.252, 0.2, 0.22, d * 0.463, H + 0.5, c)
                B(u + s * 0.26, 0, 3.58, 0.09, d * 0.046, H - 4.1, "523b35")
                for j in range(1, f):
                    B(u + s * 0.32, 0, 0.18 + j * step, 0.18, d * 0.063, 0.25, ivory)
                B(u, 0, H + 2.01, 0.46, d, 0.45, c)
                for t in (-1, 1):
                    B(u, t * (d / 2 - 0.24), H, 0.46, 0.48, 2.2, c)
            if s != inner:
                street_bays(B, w, d, f, step, s, c)
                continue
            for j in range(f):
                z = j * step + 0.18
                for k in range(bays):
                    u = (k + 0.5) * gap - w / 2
                    B(u - 0.44, v - s * 1.39, z + 0.23, 1.11, 0.16, 2.89, "9c998d")
                    B(u - 0.44, v - s * 1.276, z + 0.27, 0.97, 0.109, 2.28, "d2cfc3")
                    B(u + 0.627, v - s * 1.329, z + 1.82, 0.887, 0.213, 0.838, "304957")
                    B(u - 0.44, v - s * 1.31, z + 2.56, 0.97, 0.182, 0.46, "4b5655")
                    for dz in (2.63, 2.76, 2.91):
                        B(u - 0.44, v - s * 1.19, z + dz, 0.934, 0.058, 0.043, "acb1a7")
                    B(u + 0.627, v - s * 1.21, z + 1.795, 0.961, 0.238, 0.069, "c68d6d")
                    B(u - 0.084, v - s * 1.19, z + 1.282, 0.19, 0.098, 0.064, "50595a")
                    if j:
                        for du in (-0.86, 0.86):
                            B(u + du, v, z + 0.24, 0.54, 0.21, 0.9, ivory)
                        B(u, v - s * 1.14, z + 2.99, 0.097, 0.48, 0.094, "505452")
                for t in (0.54, 0.83, 1.03):
                    B(0, v - s * t, z + step - 0.26, w - 0.49, 0.104, 0.112, "858986")
                for t in range(bays):
                    B((t + 0.45) * gap - w / 2, v - s * 0.79, z + step - 0.342, 0.054, 0.881, 0.204, "737878")
                B(0, v, z, w, 0.17, 0.42, ivory)
                B(0, v + s * 0.062, z + 0.12, w, 0.15, 0.061, "a79e90")
                if j:
                    B(0, v, z + 0.41, w, 0.179, 0.57, ivory)
                    B(0, v, z + 0.98, w, 0.23, 0.061, "c4c2bc")
                    for z1 in (1.17, 1.329):
                        B(0, v, z + z1, w, 0.049, 0.052, rail)
            for j in range(bays + 1):
                u = j * gap - w / 2
                B(u, v - 1.34 * s, 0.14, 0.54, 0.42, H, c)
                if j % 3 == 0:
                    B(u, v - 0.14 * s, 0.14, 0.29, 0.33, H, ivory)
                if j < bays:
                    B(u + 0.22, v - s * 1.19, 0.21, 0.092, 0.095, H, metal)
            # commons80: continuous red parapet with long slots over the open gallery.
            B(0, v, H, w, 0.42, 0.71, c)
            B(0, v, H + 1.86, w, 0.48, 0.73, c)
            n = max(1, round(w / 6.84))
            for t in range(n + 1):
                B((t / n - 0.5) * (w - 0.43), v, H + 0.61, 0.44, 0.43, 1.35, c)
            for t in (0.88, 1.13, 1.38, 1.63):
                B(0, v, H + t, w, 0.056, 0.051, rail)
            for t in np.linspace(-w * 0.5 + 0.3, w * 0.5 - 0.3, bays * 3):
                B(t, v, H + 0.65, 0.055, 0.067, 1.27, rail)
        B(0, 0, H, w + 0.27, d + 0.31, 0.235, ivory)
        B(0, 0, H + 0.24, w - 0.46, d - 0.54, 0.095, "a09d93")
        if w > 26 and not through:
            B(0, -d / 2 - 1.13, 3.18, 6.21, 2.89, 0.28, ivory)
            B(0, -d / 2 - 1.13, 0.11, 6.7, 3.37, 0.2, "b7b0a6")
            for v in (-2.59, 2.59):
                B(v, -d / 2 - 2.22, 0.18, 0.27, 0.27, 3.12, ivory)
                B(v, -d / 2 - 1.47, 0.31, 0.067, 2.77, 0.064, metal)
                for j in range(4):
                    B(v, -d / 2 - 2.7 + j * 0.69, 0.27, 0.053, 0.053, 0.87, metal)
                for z in (0.73, 0.92, 1.14):
                    B(v, -d / 2 - 1.64, z, 0.062, 2.3, 0.053, metal)
            B(0, -d / 2 - 0.29, 0.31, 4.91, 0.6, 2.84, "2b4247")
            for t in np.arange(-2.4, 2.5, 0.8):
                B(t, -d / 2 - 0.63, 0.31, 0.072, 0.1, 2.86, metal)
            for t in (-1.29, 1.29):
                B(t, -d / 2 - 1.65, 3.12, 0.39, 0.39, 0.069, "fff7e0")
            for j in range(2):
                base = len(m.v)
                B(0, -d / 2 - 3.33 + j * 0.345, 0.086, 5.19, 0.355, 0.112 * (1 + j), "bfb9b1")
                if j == 0:
                    m.south_steps[len(m.wings) - 1] = m.v[base:]
    ground_keep.extend(occupied)
    # Ground paving and garden surfaces follow the terrain, not the floor plates.
    m = Mesh(f"site/C{number} 庭院")
    # Recessed garden and a paved edge in each real opening, without paving over roads.
    footprint = join(occupied)
    area = footprint.convex_hull.difference(footprint)
    if area.area > 35:
        m.skin(footprint.buffer(1.37).difference(drive).difference(CLEAR), 0.152, "c8c2b4", -0.012)
        garden = area.buffer(-1.62).difference(border).difference(CLEAR)
        m.skin(garden, 0.065, "739455")
        # Common elements from the exterior and corridor photos, restricted to clear courtyards.
        for court in parts(garden.buffer(-1.36)):
            if court.area < 65:
                continue
            u, v = court.representative_point().coords[0]
            path0 = line(L([(u - 60, v), (u + 60, v)]), 1.76).intersection(garden)
            m.skin(path0, 0.143, "bf947e", 0.06)
            ground_keep.append(path0)
            # A seat-height tree surround beside the footpath, in the wider courts only.
            bed = None
            if court.area > 225:
                for du in (0, 4, -4, 8, -8):
                    for dv in (-4.8, 4.8):
                        q = Point(u + du, v + dv)
                        if (
                            court.contains(q.buffer(2.2))
                            and q.distance(footprint) > 5.3
                            and drive.distance(q) > 3
                        ):
                            bed = q
                            break
                    if bed is not None:
                        break
            if bed is not None:
                ring = disk(bed.x, bed.y, 2.3)
                m.skin(ring, 0.46, "9b8c78", 0.06)
                m.skin(ring.buffer(0.065), 0.55, "c9c1b6", 0.46)
                m.skin(ring.buffer(-0.37), 0.562, "6a7748", 0.55)
                ground_keep.append(ring)
                court_plants.append((bed.x, bed.y, 0.56, 4.96, 10))
            from groundstudy import south_gardens

            palms = south_gardens(number, m, court, path0, bed)
            for x in np.arange(court.bounds[0] + 2, court.bounds[2], 8.62):
                for y in np.arange(court.bounds[1] + 2, court.bounds[3], 7.81):
                    p = Point(x, y)
                    if palms is not None and palms.distance(p) < 2.06:
                        continue
                    if bed is not None and p.distance(bed) < 5.75:
                        continue
                    if (
                        not court.contains(p)
                        or path0.distance(p) < 1.5
                        or p.distance(footprint) < 3.35
                        or rng.random() < 0.27
                    ):
                        continue
                    m.skin(disk(x, y, 1.22), 0.135, "627b3e", 0.06)
                    court_plants.append((x, y, 0.13, rng.uniform(2.34, 3.2), rng.choice([0, 1, 3])))


def faculties():
    # Refit independently surveyed wings from the earlier model.
    # Only stationary architectural parts are present in this small local archive.
    colors = {"glass": "345969", "window": "294659", "grass": "699455"}
    with gzip.open("source/academic-parts.gz", "rb") as f:
        for key, c, n, t in json.loads(f.readline()):
            v = np.frombuffer(f.read(n * 12), "<f4").reshape(-1, 3).copy()
            v[:, 2] += 0.093
            faces = np.frombuffer(f.read(t * 12), "<u4").reshape(-1, 3)
            if key == "B11 amphitheatre":  # rebuilt from survey arcs in campus_views.py
                continue
            if key == "East bank terraces":
                # The old theatre's podium, planters and paving shared a
                # layer with B9 and B10. Keep only the southern two sites.
                faces = faces[(v[faces, 1] < 380).all(axis=1)]
                if not len(faces):
                    continue
            # 1-18: the detached oval and its neck belong to B10. The
            # archive groups them with B11. Split in the empty band between
            # buildings before computing per-mesh slab levels and bounds.
            if key == "B11":
                south = v[faces, 1] < 350
                assert np.array_equal(south.any(axis=1), south.all(axis=1))
                for owner, group in (("block/B10", south[:, 0]), ("block/B11", ~south[:, 0])):
                    if group.any():
                        used, remap = np.unique(faces[group].ravel(), return_inverse=True)
                        mesh = layers3[owner] if owner in layers3 else Mesh(owner)
                        mesh.add(v[used].tolist(), remap.reshape(-1, 3).tolist(), colors.get(c, c.lstrip("#")))
                continue
            name = "block/" + key if " " not in key else "shore/" + key
            m = layers3[name] if name in layers3 else Mesh(name)
            m.add(v.tolist(), faces.tolist(), colors.get(c, c.lstrip("#")))
    for i, g in [
        (1, shape(63796)),
        (2, shape(63791)),
        (9, shape(63808)),
        (10, chain(63809, 63818)),
        (11, chain(63819, 63828)),
    ]:
        key = f"B{i}"
        tags[key] = [*g.centroid.coords[0], round(max(v[2] for v in layers3["block/" + key].v), 1)]
        blocks.append(g)
    ground_keep.extend([box(62, 154, 106, 209), box(74, 269, 111, 324)])


def connectors(m, g):
    for area in parts(g):
        if area.area < 1:
            continue
        for j in range(4):
            z = 4.2 * (j + 1)
            m.skin(area.buffer(0.17), z, ivory, z - 0.36)
            if j == 3:
                continue
            m.skin(area.buffer(0.12).difference(area.buffer(-0.09)), z + 0.99, "b0b0aa", z)
            m.skin(area.buffer(0.12).difference(area.buffer(0.022)), z + 1.24, rail, z + 1.17)
        for x, y, a, w, _ in sides(area):
            if w < 3:
                continue
            B = m.frame(x, y, a)
            for u in np.linspace(0.25 - w / 2, w / 2 - 0.25, 1 + ceil(w / 5.6)):
                B(u, 0.24, 0.08, 0.32, 0.37, 16.64, ivory)
        ground_keep.append(area.buffer(0.6))
