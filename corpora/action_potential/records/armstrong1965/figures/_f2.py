"""Fig. 2 (p. 5): current-voltage curves of two TEA+-injected axons in ASW, a: B33 (4 degC),
b: B27 (5 degC); current measured from the zero-current line, outward positive.

Calibration (see _cal.py). Crops at 600 dpi (the scan's resolution). The two panels share one
frame. a: y axis = the frame's left side; its ticks, top to bottom, are the printed 0.8 (the
frame top), 0.6, 0.4, 0.2, 0 (the zero line), 0.2, 0.4, 0.6, 0.8, 1.0 (the frame bottom); the
lower five are inward (negative: the axis is labelled OUT above and IN below the zero line, with
unsigned magnitudes). x ticks are the printed -80 ... 80 every 20 mV (the first and last runs
found are the frame sides and are dropped). b: no labels of its own; its y ticks on the frame
divider sit at the same rows as those of a (51, 205, 357, 515, 672, 827, 982, 1142, 1298, 1455
against a's 55, 209, 367, 523, 677, 831, 989, 1145, 1297, 1455, the 2-8 px drift being the
scan's tilt), so they take a's values; its x ticks are printed -80 ... 80.

Markers: rings (peak early), open squares (late), disks (leak), filled triangles
(instantaneous Na+, a) and open triangles (late in 17 mM Na+, b), sizes measured on the image.
Legends, the inset action potentials and their scale bars, and the OUT/IN/RP labels are
excluded.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

YL = [0.8, 0.6, 0.4, 0.2, 0, -0.2, -0.4, -0.6, -0.8, -1.0]
XL = [-80, -60, -40, -20, 0, 20, 40, 60, 80]
KINDS = {
    "a": {"ring": ("ring", 26, 6), "osq": ("osq", 20, 4), "disk": ("disk", 28, 3), "tri": ("tri", 30, 3)},
    "b": {"ring": ("ring", 26, 6), "osq": ("osq", 20, 4), "disk": ("disk", 28, 3), "otri": ("otri", 22, 5)},
}
THR = {
    "a": {"ring": (0.6, 0.0), "osq": (0.6, 0.0), "disk": (0.6, 0.0), "tri": (0.7, 0.0)},
    # b's open triangles (late, 17 mM Na+) lie in the band near zero, crossed by the dashed leak
    # line and the other markers, and cannot be told from the crossings: not read (competitor only)
    "b": {"ring": (0.7, 0.0), "osq": (0.6, 0.0), "disk": (0.6, 0.0), "otri": (9.0, 0.0)},
}
EXCLUDE = {
    "a": [(0, 0, 150, 1520),            # y axis, labels
          (400, 60, 1000, 520),         # inset action potential and scale bar
          (190, 560, 300, 660),         # OUT
          (190, 740, 300, 820),         # IN
          (320, 560, 360, 820),         # arrows
          (380, 690, 480, 860),         # RP and its pointer
          (220, 1300, 300, 1400),       # panel letter 'a'
          (1030, 1020, 1620, 1360),     # legend
          (1590, 0, 1620, 1520)],       # frame divider
    "b": [(0, 0, 80, 1520),
          (320, 100, 1150, 540),
          (240, 650, 350, 860),         # RP and its pointer
          (160, 1300, 230, 1390),       # panel letter 'b'
          (1020, 860, 1580, 1250),
          (1520, 0, 1580, 1520)],
}


def panel(image, which):
    if which == "a":
        return C.Panel(image, (120, 160), (1420, 1480), YL, XL, max_len=3000, xpick=range(1, 10))
    return C.Panel(image, (45, 90), (1420, 1480), YL, XL, max_len=3000, xpick=range(1, 10))


def series(image, which):
    P = panel(image, which)
    return P, C.all_series(P, KINDS[which], THR[which], EXCLUDE[which], near=8)


def read_kind(image, which, kind, note):
    P, S = series(image, which)
    return C.read_series(P, S, KINDS[which], kind, note)
