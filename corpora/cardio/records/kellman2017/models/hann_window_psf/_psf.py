# Shared point-spread-function helpers for the window models of kellman2017.
import numpy as np


def psf(w, x):
    """|PSF| of the k-space weights w (N samples, centred) at image positions x (pixels), peak 1."""
    n = len(w)
    k = np.arange(n) - (n - 1) / 2.0
    val = np.exp(2j * np.pi * np.outer(x, k) / n) @ w
    return np.abs(val) / w.sum()


def fwhm(w, step):
    """Full width at half maximum (pixels), by linear interpolation on a grid of the given step."""
    x = np.arange(0.0, min(4.0, len(w) / 2.0), step)  # the half maximum lies within 2 pixels for these windows
    p = psf(w, x)
    i = int(np.argmax(p < 0.5))
    x0, x1, p0, p1 = x[i - 1], x[i], p[i - 1], p[i]
    return 2.0 * (x0 + (p0 - 0.5) * (x1 - x0) / (p0 - p1))


def first_sidelobe(w, step):
    """Peak of the first sidelobe (after the first minimum), relative to the main peak."""
    x = np.arange(0.0, min(6.0, len(w) / 2.0), step)  # the first sidelobe lies within 4 pixels for these windows
    p = psf(w, x)
    i = int(np.argmax(np.diff(p) > 0))
    j = i + int(np.argmax(np.diff(p[i:]) < 0))
    return float(p[j])
