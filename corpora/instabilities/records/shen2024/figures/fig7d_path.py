"""Fig. 7(d) left, mu_f/mu_s = 1.5: the red (unstable) path from B2_1 to the crease E6_1."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.line(image, at, "7d", "red")
