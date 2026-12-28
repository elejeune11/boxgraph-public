# The membrane of revised_membrane (with accumulation) near its threshold: single numbers, so that a run can sweep the pulse amplitude (Fig. 8C, D).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


def run(inputs, settings):
    return M.near_threshold(M.Membrane(inputs, M.KNx(inputs), M.NaHH(inputs), "ghk", settings["accumulation"]), inputs, settings)
