"""Fig. 9(a), L = 5 L_crw: the hollow circles (B2_5, BH2_5, BH3_5, BH4_5)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "9a", range(44, 66, 3), 4, thr=0.75), key=lambda p: p["x"])
