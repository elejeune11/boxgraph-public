"""Fig. 2(b) (p. 7) at 800 dpi: log10 of the speed at maximal friction against log10 k+*.

x: frame edges labelled "-2" (left) and "3" (right) and the interior major ticks "-1", "0", "1",
"2"; y: frame edges "0" (bottom) and "4" (top) and the interior major ticks "1", "2", "3". Both
axes are printed as log10 of the quantity, so they are log10 axes of k+* and <v>*.
Colours as drawn: red (238, 38, 41) xi* = 1, green (109, 198, 46) xi* = 0.1, blue (60, 75, 167)
xi* = 0.02, black dashed the mean-field 'approx.'; triangles N = 50, dots N = 1 (legend).
The legend box (top left) is found as the near-black rectangle inside the frame and left out.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

RED, GREEN, BLUE = (238, 38, 41), (109, 198, 46), (60, 75, 167)


def legend_box(img, fr):
    d = H.black(img)
    W = fr["right_in"] - fr["left_in"]
    rows = []
    for r in range(fr["top_in"] + 8, fr["bottom_in"] - 8):
        for a, b in H.runs(d[r, fr["left_in"] + 8:fr["right_in"] - 8]):
            if b - a + 1 >= 0.15 * W:
                rows.append((r, fr["left_in"] + 8 + a, fr["left_in"] + 8 + b))
    if not rows:
        return None
    return (min(q[1] for q in rows), min(q[0] for q in rows), max(q[2] for q in rows), max(q[0] for q in rows))


def setup(img):
    fr = H.frame(img)
    xax = H.calibrate(img, fr, "x", [-1.0, 0.0, 1.0, 2.0], edges=(-2.0, 3.0), scale="log10")
    # y on the three interior major ticks only: the bottom frame sits 4 px below where the
    # tick spacing puts "0" (the top frame agrees to 1 px), so the frame edges are not used
    yax = H.calibrate(img, fr, "y", [1.0, 2.0, 3.0], edges=None, scale="log10")
    inside = (fr["left_in"] + 3, fr["top_in"] + 3, fr["right_in"] - 2, fr["bottom_in"] - 2)
    return fr, xax, yax, inside


def masked(img, fr):
    """A copy of the image with the legend box painted white."""
    lg = legend_box(img, fr)
    im = img.copy()
    if lg:
        im[lg[1] - 4:lg[3] + 5, lg[0] - 4:lg[2] + 5] = 255
    return im


def sim(image, at, rgb, kind):
    fr, xax, yax, inside = setup(image)
    im = masked(image, fr)
    # markers at the frame edges are drawn across the frame line: search 20 px beyond it
    c0, r0, c1, r1 = inside
    wide = (c0 - 20, r0, c1 + 20, r1)
    return H.read_markers(im, at, xax, yax, wide, rgb, kind, big_r=8, small_r=4, shape="triangle")


def approx(image, at):
    fr, xax, yax, inside = setup(image)
    im = masked(image, fr)
    c0, r0, c1, r1 = inside
    box = (c0 + 22, r0 + 22, c1 - 22, r1 - 22)
    mask = H.black(im)
    # the lowest near-black group in the window: the '~k+*' label is the only other black
    # ink inside the box (legend removed) and lies above the curve
    return H.read_line(im, at, xax, yax, box, mask, lambda gs, c: gs[-1], half=22,
                       note="near-black dashes of the 'approx.' curve, lowest group in the window")
