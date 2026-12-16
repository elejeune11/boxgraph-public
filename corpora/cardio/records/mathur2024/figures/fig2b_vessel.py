"""Fig 2B (PDF p. 8): the yellow 'Vessel' oxygenation trace. Read by _fig2b.py."""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("mathur2024_fig2b", Path(__file__).with_name("_fig2b.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, at, "yellow")
