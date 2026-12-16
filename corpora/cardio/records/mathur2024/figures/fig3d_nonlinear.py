"""Fig 3D (PDF p. 9): quartile lines of the lower violin (non-linear kinetics). Read by _fig3d.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("mathur2024_fig3d", Path(__file__).with_name("_fig3d.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_violin(image, 1)
