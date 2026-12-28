# The membrane of vb_membrane (sodium equations as printed) near its threshold (Fig. 8B).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def simulate(inputs, settings, printed):
    m = B.M.Membrane(inputs, B.M.KNx(inputs), B.NaVB(inputs, printed), "ghk", settings["accumulation"])
    return B.M.near_threshold(m, inputs, settings)


def run(inputs, settings):
    return simulate(inputs, settings, True)
