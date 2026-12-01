"""Fig. 3 main panel (PDF p. 3): DI_x(t), the blue dashed line (v_c falling 80 -> 20 um/h across the gradient).

Reading by the shared code in _fig3.py (see its docstring for the calibration, colours and intervals).
"""
import importlib.util
from pathlib import Path

SPEC = {"curve": "blue"}


def read(image, at):
    spec = importlib.util.spec_from_file_location("novikova2017_fig3", Path(__file__).with_name("_fig3.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_main(image, at, SPEC)
