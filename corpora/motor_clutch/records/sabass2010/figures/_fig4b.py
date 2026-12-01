"""Fig. 4(b) (p. 9) at 800 dpi: log10 of the binding rate at the transition (half maximum of the
speed) against log10 xi*, one curve per driving force (N = 25), and its inset, log10 k+* at the
transition against log10 F_D* for three xi*.

Main panel. x: the interior major ticks of the bottom edge labelled "-2", "-1", "0" and the right
frame "1"; a log10 axis of xi*. y: the interior major ticks of the left edge "0" to "3" and the top
frame "4"; a log10 axis of k+*. (The curves end on the right edge and the inset's ticks sit on the
top edge, so those edges' ticks are not used.)
Colours as drawn, matched to the labels beside each curve: black F_D* = 100, blue (26, 0, 251)
50, cyan (43, 255, 252) 25, green (36, 255, 10) 10, red (241, 21, 18) 5, magenta (188, 0, 186) 1.
The black curve is the lowest near-black group in the window (the labels lie left of
log10 xi* = -1.6 and the inset above the curve).

Inset (its own crop). Its frame shares the top and right edges with the main frame, whose ticks
also sit there, so the inset is calibrated on its bottom edge (x: major ticks "-2" to "2") and its
left edge (y: major ticks "-1" to "4" and the bottom frame "-2") only; x is log10 F_D*, y log10 k+*.
Dashed curves: dark blue (33, 14, 125) xi* = 0.02, red (241, 21, 18) xi* = 1, black xi* = 10
(legend). The legend (top left of the inset) lies above the curves wherever it is, so the lowest
group of the curve's colour in the window is taken.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

COLORS = {"100": (0, 0, 0), "50": (26, 0, 251), "25": (43, 255, 252), "10": (36, 255, 10), "5": (241, 21, 18),
          "1": (188, 0, 186)}
INSET = {"0.02": (33, 14, 125), "1": (241, 21, 18), "10": (0, 0, 0)}


def setup(img):
    fr = H.frame(img)
    # bottom and left edges only: the curves end on the right edge and the inset's ticks sit
    # on the top edge
    xax = H.calibrate(img, fr, "x", [-2.0, -1.0, 0.0], scale="log10", only="bottom")
    xax = H.Axis([(xax.pixel(10 ** v), v) for v in (-2.0, -1.0, 0.0)] + [(fr["right"], 1.0)], "log10")
    yax = H.calibrate(img, fr, "y", [0.0, 1.0, 2.0, 3.0], scale="log10", only="left")
    yax = H.Axis([(yax.pixel(10 ** v), v) for v in (0.0, 1.0, 2.0, 3.0)] + [(fr["top"], 4.0)], "log10")
    inside = (fr["left_in"] + 24, fr["top_in"] + 24, fr["right_in"] - 24, fr["bottom_in"] - 24)
    return fr, xax, yax, inside


def main(image, at, force):
    fr, xax, yax, inside = setup(image)
    rgb = COLORS[force]
    if force == "100":
        mask, pick = H.black(image), (lambda gs, c: gs[-1])
    else:
        mask, pick = H.cmask(image, rgb, 80.0), (lambda gs, c: max(gs, key=len))
    return H.read_line(image, at, xax, yax, inside, mask, pick, half=16, min_px=20,
                       note=f"pixels of the F_D* = {force} curve's colour")


def inset_setup(img):
    fr = H.frame(img)
    xax = H.calibrate(img, fr, "x", [-2.0, -1.0, 0.0, 1.0, 2.0], scale="log10", only="bottom")
    yax = H.calibrate(img, fr, "y", [-1.0, 0.0, 1.0, 2.0, 3.0, 4.0], scale="log10", only="left")
    yax = H.Axis([(yax.pixel(10 ** v), v) for v in (-1.0, 0.0, 1.0, 2.0, 3.0, 4.0)] + [(fr["bottom"], -2.0)], "log10")
    inside = (fr["left_in"] + 16, fr["top_in"] + 16, fr["right_in"] - 4, fr["bottom_in"] - 16)
    return fr, xax, yax, inside


def inset(image, at, xi):
    fr, xax, yax, inside = inset_setup(image)
    # the legend (lines and black text) lies above all three curves wherever it is: the lowest
    # group of the colour in the window is the curve
    rgb = INSET[xi]
    mask = H.black(image) if xi == "10" else H.cmask(image, rgb, 70.0)
    return H.read_line(image, at, xax, yax, inside, mask, lambda gs, c: gs[-1],
                       half=14, min_px=10, gap=12, note=f"dashes of the xi* = {xi} curve's colour, lowest group")
