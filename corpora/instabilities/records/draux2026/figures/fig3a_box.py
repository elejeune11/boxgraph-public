"""Fig. 3(a) (PDF p. 4): the red triangle with its error bar, the data of Box et al. (ref. 39).

Reading by the shared code in _fig3pts.py (see its docstring for the calibration and intervals).
"""
import importlib.util
from pathlib import Path


def read(image, at):
    spec = importlib.util.spec_from_file_location("draux2026__fig3pts", Path(__file__).with_name("_fig3pts.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_box(image, at)
