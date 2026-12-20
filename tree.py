"""Place low-detail vegetation outside the campus using regional land cover."""

from studio import *


def outer_groups():
    import cv2

    im = cv2.imread("web/land.webp")
    rand = random.Random(801)
    center = im.shape[1] / 2
    seen = set()
    for _ in range(66000):
        x = rand.uniform(-2350, 2350)
        y = rand.uniform(-2050, 2500)
        if -731 < x < 582 and -658 < y < 906:
            continue
        b, g, r = im[int(center - y * 8192 / 13200), int(center + x * 8192 / 13200)].astype(int)
        if not (g > r + 25 and g > b + 21 and 126 < g < 194):
            continue
        key = (int(x / 11), int(y / 11))
        if key in seen:
            continue
        seen.add(key)
        s = rand.uniform(4.12, 7.87)
        layers3["trees/" + str(rand.randrange(5))].inst(x, y, -0.23, s, rand.uniform(-pi, pi), s * 0.91)
    print("Outer vegetation", len(seen))
