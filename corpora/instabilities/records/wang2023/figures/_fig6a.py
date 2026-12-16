"""Fig. 6(a) (PDF p. 8): critical wavelength lambda_c against eta; black left-pointing triangles
'Num', dark green right-pointing triangles 'Theory', purple triangles 'Exp'.

Calibration: x ticks found at 10^-4, 10^-2, 10^0 (10^-6 is on the left frame); y ticks at 0.35,
0.25, 0.15, 0.05 on a log axis. The plot has a pink/blue background, which is neither dark nor
of the marker colours. Markers: the colour mask is opened with a 15 px square (at 1200 dpi) so
the dashed eta_c line, the red scaling line, thin annotation lines and most text strokes go;
the legend (upper right), the text boxes 'Quasi-static wrinkling' and 'Dynamic wrinkling' and
the slope triangle with its '1' and '6' are blanked. Where markers overlap (a green triangle on
a black one), the centre of the visible part is read and the interval includes a quarter of
its height."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

EXCLUDE = [(0.6, 0.0, 1.0, 0.38), (0.0, 0.70, 0.21, 1.0), (0.24, 0.72, 0.57, 0.88), (0.27, 0.46, 0.46, 0.64)]


def read_kind(image, kind):
    cal = C.Cal(image, [1e-4, 1e-2, 1e0], [0.05, 0.15, 0.25, 0.35], x_log=True, y_log=True, major_x=False,
                major_y=False)
    mask = C.blank(cal, C.inside(cal, C.color(image, kind)), EXCLUDE)
    return C.markers(image, cal, mask, min_area=800, opening=15, min_side=28)
