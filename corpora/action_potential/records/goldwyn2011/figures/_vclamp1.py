"""Fig. 1 of Goldwyn & Shea-Brown 2011, the green ('V. Clamp') curves, read like the record's other Fig. 1
curves (_fig1.py: same calibration of each panel or inset, same stroke reading). The curves are drawn in the
legend's order (Exact, Subunit, V. Clamp, Syst. Size), so green lies over black and blue and only red may
cover it: where red does, the green's own visible pixels give the value and the joint stroke the interval; a
column with no green visible is left unread.

In the main panel of D the green is read on the spike only (its own colour, the lowest green stroke so the
legend's green line, above the curves, is passed over).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fig1", Path(__file__).with_name("_fig1.py"))
_f = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f)

SPEC = {
    "fig1c_inset_vclamp": ("inset", _f.INSET_C, 5e-8, 20, "largest"),
    "fig1d_inset_vclamp": ("inset", _f.INSET_D, 1e-5, 20, "largest"),
    "fig1d_main_vclamp": ("main", 3e-4, None, 20, "bottom"),
}


def read_named(image, at, name):
    kind, a, b, thick, pick = SPEC[name]
    cal = _f.main_calibration(image, a, b) if kind == "main" else _f.inset_calibration(image, a, b)
    return _f.read_curve(image, at, cal, "green", thick, under="red", pick=pick)
