"""Fig. 4 (p. 5): every plotted point (ECV, MBV), rest and stress pooled. See _fig4.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("_fig4", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_fig4.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_points(image, at)
