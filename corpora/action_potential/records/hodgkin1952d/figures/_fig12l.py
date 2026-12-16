"""Fig. 12, lower family (p. 26): tracings of membrane action potentials recorded at 6 degC from
axon 17, -V against t, for shocks of 92, 20, 12 and 9.8 mucoulomb/cm2 (labels on the curves).
y ticks 0 ... 110 mV point right from the y axis; the time scale is a separate bar below the
traces, ticks 0 ... 6 msec pointing up. Inside the plot there are also the 110 mV calibration
line (a long, slightly curved line near the top, found and removed by _ap's strip_line), the resting baseline
(a long line near 0 mV) and the stimulus artefact at t = 0.

Each curve is read with _ap.ranked: in stretches where the traces keep their vertical order (seen
on the crop; the baseline and the positive phases below it count as runs), the curve is the k-th
run from the top or the lowest. The peak of the 92 trace touches the calibration line and is not
read (0.15-0.45 msec)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_ap", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ap.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)

SPEC = dict(
    XL=[0, 1, 2, 3, 4, 5, 6],
    YL=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110],
    cal=dict(x_side="above", y_side="right", tick=(20, 150), tick_w=24),
    axis_margin=9,
    # the 110 mV calibration line: found in rows 120-330 between t ~ 0.1 and ~ 6 msec, removed
    strip_line=dict(c0=760, c1=4880, r_lo=120, r_hi=330, half=14),
    exclude=[
        (430, 180, 720, 440),      # 110 mV label
        (955, 420, 1105, 535),     # 92
        (1045, 1245, 1205, 1370),  # 20
        (1552, 1435, 1712, 1560),  # 12
        (2388, 1525, 2567, 1650),  # 9.8
        (4700, 0, 5120, 90)],      # msec of the panel above
    box=(0, 0, 5120, 1955),
    min_area=3000,
)


def read(image, at, segments):
    return A.ranked(image, at, SPEC, segments)
