"""Shared calibration for the Fig. S2(a) readings (not a reading itself).

Fig. S2(a) (p. 14): stick-slip region of an elastic protrusion in {r_on, alpha_1/alpha_0}.
x r_on: major ticks (23 px; minor 13 px) labelled 5, 10, ..., 30 from the first major tick.
y alpha_1/alpha_0: major ticks (22 px) labelled 600, 400, 200 from the top; the axes cross at
alpha_1/alpha_0 = 0, which the even spacing of the three labelled ticks confirms (it is added
as a fourth mark). Curves: black (Eq. S3, k_sigma -> 0), blue (k_sigma = 1), red (k_sigma = 40).
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def colour_of(image, name):
    """The curve colours are sampled from the image: the commonest strongly blue and strongly
    red pixels."""
    import numpy as np
    a = image[..., :3].reshape(-1, 3).astype(int)
    if name == "red":
        sel = a[(a[:, 0] > 200) & (a[:, 1] < 60) & (a[:, 2] < 60)]
    else:
        sel = a[(a[:, 2] > a[:, 0] + 50) & (a[:, 2] > 120)]
    vals, counts = np.unique(sel, axis=0, return_counts=True)
    return tuple(int(v) for v in vals[np.argmax(counts)])


def read_line(image, at, name, start):
    xax, xl, _ = S.calibrate(image, "x", 5.0, 5.0, major=(20, 26))
    yax, yl, _ = S.calibrate(image, "y", 600.0, -200.0, major=(20, 26), extra=[("other_axis", 0.0)])
    m = S.color_mask(image, "black") if name == "black" else S.color_mask(image, colour_of(image, name), tol=40.0)
    box = (yl[1] + 15, image.shape[1] - 5, 5, xl[0] - 5)
    return S.read_curve(image, at, xax, yax, m, start, box)
