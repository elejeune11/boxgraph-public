"""Fig. 7(b-1), mu_f/mu_s = 1.5: the solid blue (stable) path F_top/F_top^cr against g_f."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.line(image, at, "7b1", "blue")
