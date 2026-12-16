"""Fig. 3b (p. 6): current-voltage curves of a normal axon (B42, 3.8 degC) in ASW, current from
the zero-current line, outward positive.

Calibration (see _cal.py; robust axis lines: a filled triangle sits on the x axis). Crop at
600 dpi. y ticks, top to bottom: one every 0.2 mA/cm2, labelled 2.0, 1.6, 1.2, 0.8, 0.4, 0.0,
then 0.4 ... 2.0 again below the zero line, unsigned (inward, negative); the unlabelled tick at
the top of the axis is 2.2. x ticks: -100 (the y axis) to 80 every 20 mV, as printed.

Markers: rings (peak early), open squares (late), the disk (leak) and filled triangles
(instantaneous Na+), sizes measured on the image. The legend, the inset action potential with
its scale bar, the RP label and the panel letter are excluded.
"""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_cal", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cal.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)

YL = [round(2.2 - 0.2 * i, 1) for i in range(22)]
XL = [-100, -80, -60, -40, -20, 0, 20, 40, 60, 80]
KINDS = {"ring": ("ring", 30, 6), "osq": ("osq", 22, 4), "disk": ("disk", 28, 3), "tri": ("tri", 32, 3)}
THR = {"ring": (0.6, 0.0), "osq": (0.6, 0.0), "disk": (0.6, 0.0), "tri": (0.6, 0.0)}
EXCLUDE = [(0, 0, 150, 2080),            # y axis and labels
           (190, 60, 290, 190),          # panel letter
           (380, 160, 860, 720),         # inset and scale bar
           (380, 1030, 530, 1140),       # RP label and pointer
           (220, 1440, 820, 1780)]       # legend


def panel(image):
    # x tick runs found, in order: three left of the y axis (label strokes), the y axis (-100),
    # -80 ... -20, the filled triangle on the axis near -5 mV (dropped), 0 ... 80, the axis end
    return C.Panel(image, (110, 150), (1940, 1990), YL, XL, min_len=10, max_len=3000, robust=True,
                   xpick=[3, 4, 5, 6, 7, 9, 10, 11, 12, 13])


def series(image):
    P = panel(image)
    return P, C.all_series(P, KINDS, THR, EXCLUDE, near=8)


def read_kind(image, kind, note):
    P, S = series(image)
    return C.read_series(P, S, KINDS, kind, note)
