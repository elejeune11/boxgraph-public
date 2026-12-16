"""Fig. 2 (PDF p. 3): the horizontal green dashed guide, sigma-bar_0 for F-bar = 3.

Reading by the shared code in _fig2guides.py (see its docstring).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig2guides", Path(__file__).with_name("_fig2guides.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_guide(image, at, "sigma0")
