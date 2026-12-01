"""Fig. 4 main panel (PDF p. 4): P(x, t = 100), the red curve (rightmost, spike at x = 100).

Read only for x >= 42, where the red line is not hidden under the curves of earlier times.
Reading by the shared code in _fig4.py (see its docstring for the calibration, colours and intervals).
"""
import importlib.util
from pathlib import Path

SPEC = {"curve": "red"}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_fig4", Path(__file__).with_name("_fig4.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_main(image, at, SPEC)
