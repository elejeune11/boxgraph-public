"""Fig. 5a (PDF p. 10): the V-dot = 0 nullcline labelled 400 (enters from the top near -27 mV). Segments (V from, V to, seed N): [(-25.0, -6.0, 0.95), (2.0, 18.0, 0.43), (25.0, 48.0, 0.24)]. See _fig5a.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig5a", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig5a.py"))
_k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_k)

SEGMENTS = [(-25.0, -6.0, 0.95), (2.0, 18.0, 0.43), (25.0, 48.0, 0.24)]


def read(image, at):
    return _k.read_curve(image, at, SEGMENTS)
