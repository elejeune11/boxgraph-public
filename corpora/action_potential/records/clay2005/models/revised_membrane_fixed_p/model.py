# Variant of revised_membrane: gK' of Eq. 4 is multiplied by Ks/Ko while K+ accumulates, which keeps the K+ permeability constant.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


def run(inputs, settings):
    m = M.Membrane(inputs, M.KNx(inputs), M.NaHH(inputs), "ghk", True, fixed_p=True)
    return M.pulse(m, inputs, settings, True)
