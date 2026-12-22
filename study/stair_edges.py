"""Estimate visible bands, not surveyed risers. Run with the original BV175V8zaE3W cover.

The coordinates and exclusions below are specific to the 1920 x 1080 image linked
in references.md. Rectification is approximate because the two rests are level.
This reads an external photograph and writes only numbers to stdout.
"""

import sys

import cv2
import numpy as np


def profile(photo):
    if photo is None or photo.shape != (1080, 1920):
        raise ValueError("Expected the original 1920 × 1080 aerial cover")
    # Canteen and court sides at the foot, then court and canteen sides at the crest.
    corners = np.float32([[612, 780], [627, 830], [841, 730], [817, 681]])
    target = np.float32([[20, 30], [20, 245], [940, 245], [940, 30]])
    strip = cv2.warpPerspective(
        photo, cv2.getPerspectiveTransform(corners, target), (970, 270), flags=cv2.INTER_CUBIC
    )
    contrast = strip.astype(float) - cv2.GaussianBlur(strip.astype(float), (0, 0), 6)
    # Skip both parapets and the central ramp. Allow for residual skew.
    rows = [*range(65, 125), *range(181, 217)]
    return np.mean([np.roll(contrast[i], -round((i - 90) * 0.05)) for i in rows], axis=0)


def bands(values, start, end, threshold):
    return [
        x for x in range(start, end) if values[x] < -threshold and values[x] == min(values[x - 5 : x + 6])
    ]


if __name__ == "__main__":
    values = profile(cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE))
    # The foreground walker, central landing obstructions and the red deck
    # are not stair edges. Report sensitivity to the contrast cut as well.
    for name, a, b in [("lower", 60, 340), ("middle", 380, 625), ("upper", 660, 905)]:
        found = bands(values, a, b, 1)
        print(name, len(found), "candidate edges", found)
        print(
            "median spacing (rectified pixels)",
            np.median(np.diff(found)),
            "count at contrast 2",
            len(bands(values, a, b, 2)),
        )
