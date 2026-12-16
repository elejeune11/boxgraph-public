"""Fig. 10 (PDF p. 10): lambda(t), theory lines and numerical open circles, three colours per panel.

The panels are raster images in the PDF (blurred edges); rendered at 1200 dpi.
Calibration (_common.Cal, ticks on both opposite sides of the frame matched to the labels):
- (a): x ticks 50, 200, 350, 500; y ticks 0.05 ... 0.25.
- (b): x ticks 0 ... 5000; y ticks 0.10 ... 0.25 (0.05 lies on the frame).
- (c): x ticks 200 ... 1000; y ticks 0.15, 0.20 only (the 0.10 tick is hidden by circles on the
  left side), so the y misfit is 0 by construction.
Colours: dark green (0, 118, 82), light blue (21, 166, 230), orange (240, 151, 0).
- theory(): the thin line of a colour (_bars.thin_line: the mask without the bars and filled
  circles), read with _common.curve at the requested t; the t were chosen where the line is clear
  of the bars and circles of its colour.
- num(): the numerical levels (_bars.staircase): rings filled, opened with a 25 px square (the
  lines and ring outlines go); a level is a bar of filled circles ending in an open circle, read
  at the middle of the bar; a stack of open circles at nearly one time is read ring by ring.
The legend (lower right) is left out."""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("wang2023_" + name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = _load("_common")
B = _load("_bars")

AXES = {
    "a": ([50, 200, 350, 500], [0.05, 0.10, 0.15, 0.20, 0.25]),
    "b": ([0, 1000, 2000, 3000, 4000, 5000], [0.10, 0.15, 0.20, 0.25]),
    "c": ([200, 400, 600, 800, 1000], [0.15, 0.20]),
}
LEGEND = {"a": [(0.5, 0.745, 1.0, 1.0)], "b": [(0.5, 0.6, 1.0, 1.0)], "c": [(0.5, 0.72, 1.0, 1.0)]}


def colour(image, kind):
    im = image.astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if kind == "green":
        return (r < 90) & (g > 70) & (g < 170) & (b < 150) & (g > b + 15)
    if kind == "lightblue":
        return (b > 170) & (r < 130) & (g > 110) & (g < 215) & (b - r > 80)
    if kind == "orange":
        return (r > 190) & (g > 90) & (g < 200) & (b < 110)
    raise ValueError(kind)


def cal(image, panel):
    xl, yl = AXES[panel]
    return C.Cal(image, xl, yl)


def theory(image, at, panel, kind):
    c = cal(image, panel)
    return C.curve(image, c, at, B.thin_line(colour(image, kind), 25), exclude=LEGEND[panel])


def num(image, panel, kind, at=()):
    """With `at`: a staircase whose bars touch (one blob) is read column by column at the given t,
    chosen in the middle of each plateau: the longest run of the filled, opened mask in the column
    is that level's bar."""
    c = cal(image, panel)
    if len(at):
        from scipy import ndimage
        import numpy as np
        m = ndimage.binary_closing(colour(image, kind), structure=np.ones((3, 3), bool))
        m = ndimage.binary_opening(ndimage.binary_fill_holes(m), structure=np.ones((25, 25), bool))
        return C.curve(image, c, at, m, exclude=LEGEND[panel], note="numerical level read in its column; ")
    return B.staircase(image, c, colour(image, kind), 25, exclude=LEGEND[panel], fill=True,
                       min_area=300, split_tall=True)
