"""Fig. 10 (p. 24): the smooth curve, the least-squares fit of Eq. 36 drawn by the paper.

Calibration as in fig10_data.py. The curve is followed from the topmost run of ink at blood
velocities of 3000 and 470 um/s (no dot lies in those columns) with boxgraph.digitize.trace, and read at the asked
positions; where a dot sits on the curve the reading is left out (trace marks it ambiguous).
"""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_lib", os.path.join(_here, "_lib.py"))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)
_spec2 = importlib.util.spec_from_file_location("fig10_data", os.path.join(_here, "fig10_data.py"))
D = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(D)


def read(image, at):
    ink, A = D.axes(image)
    m = L.curve_mask(ink, A, margin=30)
    return L.read_traced(m, A, at, [(3000, 1), (470, 1)], None)
