"""Fig. 5a (PDF p. 10): the N-dot = 0 nullcline N_inf(V), the rising sigmoid. Segments (V from, V to, seed N): [(-13.0, -5.0, 0.16), (1.0, 33.0, 0.53)]. See _fig5a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig5a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5a.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

SEGMENTS = [(-13.0, -5.0, 0.16), (1.0, 33.0, 0.53)]


def read(image, at):
    return _k.read_curve(image, at, SEGMENTS)
