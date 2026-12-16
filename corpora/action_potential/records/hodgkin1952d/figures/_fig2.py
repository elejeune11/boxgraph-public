"""Fig. 2 (p. 7): potassium conductance of axon 18 (21 degC, choline sea water), A rise on a
depolarization of 25 mV, B fall on repolarization; open circles (measured, replotted from Hodgkin
& Huxley 1952b) and the smooth curve of eqn. (11). One y scale on the left (ticks 0 ... 8
m.mho/cm2 pointing right); two separate time bars below, one per panel (ticks 0 ... 5 msec
pointing up), each panel calibrated on its own bar (xspan). The panel letters are excluded. The
dashed lines (t = 0 of each panel and g = 0) are thin dashes, removed by the marker opening and,
for the curve, by the area threshold.

Points: open circles by _hh.markers (holes filled, opened with a disk wider than the drawn line);
those of panel A are the ones at 0 <= t <= 5.2 msec on A's bar, those of panel B at 0 <= t <= 5.5
msec on B's bar (the point at the A/B junction is the same measurement, caption, and is read in
B). The circle at t = -0.5 msec on A's bar (before the step) is not in either. Curve: the top
curve run in each column (_ap.ranked)."""
import importlib.util
import os

_d = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("_ap", os.path.join(_d, "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)
G = A.G

_common = dict(
    XL=[0, 1, 2, 3, 4, 5],
    YL=[0, 1, 2, 3, 4, 5, 6, 7, 8],
    exclude=[(1085, 450, 1180, 580),     # A
             (2875, 495, 2975, 625)],    # B
    markers=dict(radius=10, min_area=600, open_max=0.9),
    min_area=3000,
)
SPEC_A = dict(_common, cal=dict(x_side="above", y_side="right", tick=(20, 150), tick_w=24, frac=0.25,
                                xspan=(700, 2500)))
SPEC_B = dict(_common, cal=dict(x_side="above", y_side="right", tick=(20, 150), tick_w=24, frac=0.25,
                                xspan=(2600, 4508)))


def points(image, spec, xmax):
    # open markers only: the dashes of the dashed lines survive the opening as small solid blobs,
    # and circles fused with a dash or packed against the curve also read as solid; both are
    # left out (several circles of panel B are lost this way)
    return G.points(image, spec, kind="open", xmin=-0.05, xmax=xmax)
