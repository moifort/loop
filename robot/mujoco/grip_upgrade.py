"""Image-only alignment and achromatic target tracking for the virtual palm."""

from functools import lru_cache

import numpy as np
from control import U, V, observe, rays

LOOKBACK = 40
OFFSETS = np.arange(-12, 13)
ROI = (V < 36) & ((U < 49) | (U >= 79))


def color_mask(rgb):
    return rgb.max(axis=2) - rgb.min(axis=2) > 35


@lru_cache(maxsize=24)
def templates(height, diameter):
    # Analytic silhouettes of a known upright cylinder in a camera 40 mm
    # behind the closing position. The estimator never reads the object pose.
    radius = diameter / 2
    x, y, z = rays[ROI].T
    dx = 51 + LOOKBACK + OFFSETS[:, None]
    dz = radius - 4
    a = x * x + z * z
    b = x * dx + z * dz
    disc = b * b - a * (dx * dx + dz * dz - radius * radius)
    root = np.sqrt(np.maximum(0, disc))
    near = (b - root) / a
    far = (b + root) / a
    side1 = (-height / 2 - 5) / y
    side2 = (height / 2 - 5) / y
    return (disc >= 0) & (
        np.maximum(near, np.minimum(side1, side2))
        <= np.minimum(far, np.maximum(side1, side2))
    )


def align(image, height, diameter):
    sample = color_mask(image)[ROI]
    if sample.sum() < 100:
        return None
    # Allow a modest diameter mismatch instead of enforcing an exact catalogue fit.
    diff = np.min(
        [
            np.count_nonzero(templates(height, d) != sample, axis=1)
            for d in range(diameter - 3, diameter + 4)
        ],
        axis=0,
    )
    best = np.argmin(diff)
    location = OFFSETS[best]
    alternatives = diff[np.abs(OFFSETS - location) > 2]
    if diff[best] > 45 or alternatives.min() - diff[best] < 8 or abs(location) > 10:
        return None
    return int(location)


def edges(rgb):
    # Track both long boundaries, away from the central jaw. Reject single
    # edges, short markings, covered images and featureless backgrounds.
    if rgb is None:
        return None
    gray = rgb.mean(axis=2)
    # Require the visible short end as well. Without it longitudinal slip
    # along a long uniform strip is unobservable in the cropped palm view.
    scan = gray[18:36, 85:125]
    across = scan[:, 3:] - scan[:, :-3]
    indices = np.argmax(across, axis=1)
    valid = np.max(across, axis=1) > 20
    if valid.sum() < 14 or indices[valid].std() > 1.5:
        return None
    end = 86.5 + np.median(indices[valid])
    if end < 93 or end > 120:
        return None
    x = np.arange(8, int(end) - 3)
    x = x[(x < 45) | (x > 82)]
    smoothed = (gray[:-2] + gray[1:-1] + gray[2:]) / 3
    gradient = smoothed[2:, x] - smoothed[:-2, x]
    top = np.argmin(gradient, axis=0)
    bottom = np.argmax(gradient, axis=0)
    contrast = gradient[bottom, np.arange(len(x))] - gradient[top, np.arange(len(x))]
    good = (
        (contrast > 28)
        & (bottom - top >= 8)
        & (bottom - top < 46)
        & (top < 33)
        & (bottom > 33)
    )
    if good.mean() < 0.8:
        return None
    for boundary in (top[good], bottom[good]):
        # A long straight edge projects to an oblique line in the angled palm camera.
        line = np.polyfit(x[good], boundary, 1)
        if abs(line[0]) > 0.2 or np.std(boundary - np.polyval(line, x[good])) > 1.3:
            return None
    return np.array([end, (top[good] + bottom[good]).mean() / 2 + 2])


def track(rgb):
    point = observe(rgb)
    if point is not None:
        return point, "color"
    point = edges(rgb)
    return point, "edges" if point is not None else "none"
