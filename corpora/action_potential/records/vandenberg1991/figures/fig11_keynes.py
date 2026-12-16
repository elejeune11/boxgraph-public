"""Fig. 11 (p. 16): filled triangles, Keynes (1986), as shifted by the authors."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("fig11_markers", os.path.join(os.path.dirname(__file__), "fig11_markers.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def read(image, at):
    return _m.read_kind(image, "triangle")
