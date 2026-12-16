"""Fig. 2B: the vertical median lines, x = 1 the dashed line (group A), x = 2 the solid line (group B); shared code in _fig2b.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("meuwissen2001_fig2b", Path(__file__).with_name("_fig2b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.medians(image, at)
