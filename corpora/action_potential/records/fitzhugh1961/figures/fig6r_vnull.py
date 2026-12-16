"""Fig. 6, right (PDF p. 13): the curve labelled "V nullcline (V-dot = 0)" of the (V, m) reduced HH
system, its lower, gently falling part (right of its steep drop from C), m against V.
Calibration in _fig6r.py. Seed: the top ink run between m = 0.3 and m = 0.12 in the column of
V = -60 mV (the nullcline; the trajectories there run higher). The nullcline is drawn partly
broken; gaps up to 80 px are bridged."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig6r", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig6r.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read(image, at, -60.0, 0, 0.3, 0.12, max_gap=80)
