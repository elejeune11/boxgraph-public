"""Fig. 9(b), L = 6 L_crw: the hollow circles (B2_6, BH2_6 - BH5_6 and two unlabelled) and the filled limit point."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "9b", range(44, 66, 3), 4, thr=0.75, max_ring=0.3) + P.dots(image, "9b", 10), key=lambda p: p["x"])
