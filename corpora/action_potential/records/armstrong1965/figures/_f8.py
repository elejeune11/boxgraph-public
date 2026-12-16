"""Fig. 8 (p. 12): instantaneous gK of axon B35 (circles; open 100 mM K+, filled 440 mM K+) and
axon B27 (filled triangles, ASW), a: against Vm, b: against Vm - EK.

Calibration (see _cal.py, robust axis lines: the x axes carry markers). Crops at 600 dpi (the
scan's own resolution; at 1200 dpi the lines are too blurred to follow).
a: y ticks found at the printed 6 and the unlabelled ticks between 0 and 6 (one per mmho); the
   tick at the top of the axis (7) and a run where an open circle touches the axis are dropped.
   x ticks used: -100 (the y axis), -80, -60 and 100 (the axis end); the ticks between are
   hidden by the filled triangles lying on the axis, which look like ticks, so they are not used.
b: the y axis is not labelled; its ticks sit at the same rows as those of panel a (same height,
   checked: 246, 429.6, 611.6, 795.6, 980.6, 1165.6, 1347.6 against a's 245.5 ... 1345.5), so
   they are given a's values 6 ... 0. x ticks used: -100 (the y axis) to 20 every 20 mV and 100
   (the axis end); the ticks at 40-80 are under markers.
Markers: disks, rings and filled triangles of the sizes measured on the image; the legend of
panel a is excluded.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

KINDS = {"disk": ("disk", 20, 3), "ring": ("ring", 20, 4), "tri": ("tri", 22, 3)}
# the filled triangles all lie on the x axis (excluded); 'tri' stays as a competing kind only
THR = {"disk": (0.6, 0.0), "ring": (0.6, 0.0), "tri": (0.7, 0.0)}


def panel(image, which):
    if which == "a":
        return C.Panel(image, (95, 135), (1325, 1365), [6, 5, 4, 3, 2, 1, 0], [-100, -80, -60, 100],
                       min_len=10, max_len=3000, robust=True, ypick=[1, 2, 3, 4, 5, 7, 8], xpick=[0, 1, 2, 7])
    return C.Panel(image, (20, 60), (1325, 1370), [6, 5, 4, 3, 2, 1, 0], [-100, -80, -60, -40, -20, 0, 20, 100],
                   min_len=10, max_len=3000, robust=True, ypick=[1, 2, 3, 4, 5, 6, 7], xpick=[0, 1, 2, 3, 4, 5, 6, 8])


# excluded: the legend of a; the y axes with their ticks, and in a the small unidentified mark at
# Vm near -92 mV, gK near 1.6, next to the axis (not a legend symbol); the x axes, on which the
# filled triangles (ASW, gK near zero) and the last open circles sit merged with the line
EXCLUDE = {"a": [(620, 160, 1090, 420), (0, 0, 152, 1430), (0, 1332, 1090, 1430)],
           "b": [(0, 0, 70, 1430), (0, 1332, 1050, 1430)]}


def series(image, which):
    P = panel(image, which)
    return P, C.all_series(P, KINDS, THR, EXCLUDE[which], near=8)


def read_kind(image, which, kind, note):
    P, S = series(image, which)
    return C.read_series(P, S, KINDS, kind, note)
