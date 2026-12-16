"""Fig. 9(a): the solid red (unstable) path from BH2_5 to BH3_5."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("shen2024_paths", os.path.join(os.path.dirname(__file__), "_paths.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def read(image, at):
    return P.line(image, at, "9a", "red")
