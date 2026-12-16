"""Fig. 7(b-2): the hollow circles (B1_2, B2_2; B3_2 overlaps B2_2 and is not found)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "7b2", range(88, 116, 4), 6, thr=0.75), key=lambda p: p["x"])
