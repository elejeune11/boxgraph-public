"""Fig. 8 (PDF p. 9): critical wavelength lambda_c against V; black left-pointing triangles
'Num', dark green right-pointing triangles 'Theory', purple triangles 'Exp'.

Calibration: x ticks found at 10^-8, 10^-6, 10^-4, 10^-2 plus one false tick where the dashed
V_c line meets the frame (the second found, dropped); y ticks at 0.35, 0.25, 0.15, 0.05 on a log
axis. Markers as in Fig. 6(a) (_fig6a.py): the colour mask is opened with a 15 px square, and
the legend, the two text labels and the slope triangle are blanked; partly hidden markers get
an interval of a whole marker's half height."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

EXCLUDE = [(0.6, 0.0, 1.0, 0.38), (0.0, 0.76, 0.33, 1.0), (0.40, 0.82, 0.83, 0.93), (0.47, 0.52, 0.66, 0.79)]


def read_kind(image, kind):
    cal = C.Cal(image, [1e-8, 1e-6, 1e-4, 1e-2], [0.05, 0.15, 0.25, 0.35], x_log=True, y_log=True, major_x=False,
                major_y=False, x_drop=(1,))
    mask = C.blank(cal, C.inside(cal, C.color(image, kind)), EXCLUDE)
    return C.markers(image, cal, mask, min_area=800, opening=15, min_side=28)
