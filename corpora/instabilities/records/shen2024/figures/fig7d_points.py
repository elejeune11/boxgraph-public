"""Fig. 7(d) left: the hollow circle B1_1 (B2_1 overlaps the triangles E1_1, E2_1 and is not found), the downward triangles E2_1 - E5_1 (E1_1 overlaps E2_1 and B2_1) and the 'x' E6_1."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return sorted(P.circles(image, "7d", range(52, 72, 3), 4, thr=0.75) + P.triangles(image, "7d", range(52, 72, 3), 4) + P.crosses(image, "7d", range(30, 70, 4), 5), key=lambda p: p["x"])
