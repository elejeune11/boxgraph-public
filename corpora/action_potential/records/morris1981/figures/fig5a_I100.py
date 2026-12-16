"""Fig. 5a (PDF p. 10): the V-dot = 0 nullcline labelled 100. Segments (V from, V to, seed N): [(-49.0, -25.0, 0.58), (-14.0, 44.0, -0.05)]. See _fig5a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig5a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5a.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

SEGMENTS = [(-49.0, -25.0, 0.58), (-14.0, 44.0, -0.05)]


def read(image, at):
    return _k.read_curve(image, at, SEGMENTS)
