"""Fig. 9(c), L = 7 L_crw: the hollow circles (B2_7, BH2_7 - BH4_7) and the filled limit points LPH1, LPH2."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "9c", range(44, 66, 3), 4, thr=0.75) + P.dots(image, "9c", 10), key=lambda p: p["x"])
