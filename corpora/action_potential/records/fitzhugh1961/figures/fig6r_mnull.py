"""Fig. 6, right (PDF p. 13): the curve labelled "m nullcline (m-dot = 0)" of the (V, m) reduced HH
system, m against V. Calibration in _fig6r.py. Seed: the top ink run between m = 0.85 and m = 0.6
in the column of V = -35 mV (the falling nullcline, right of the label; no other curve there).
Gaps up to 80 px (where the thick broken projection lines cross it) are bridged; columns where
another line merges with it are not read."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig6r", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6r.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -35.0, 0, 0.85, 0.6, max_gap=80)
