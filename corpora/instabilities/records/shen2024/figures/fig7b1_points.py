"""Fig. 7(b-1): the hollow circles (bifurcation points B1_1, B2_1)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "7b1", range(88, 116, 4), 6, thr=0.75), key=lambda p: p["x"])
