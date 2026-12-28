"""Fig. 4, bottom panel (p. 8): the open circle of the step to 30 mV alone (one of those of fig4_model), so that it can be compared with the model run on that step's own current"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    _p = importlib.util.spec_from_file_location("clay2005_f4m", Path(__file__).with_name("fig4_model.py"))
    F = importlib.util.module_from_spec(_p)
    _p.loader.exec_module(F)
    i = {"30": -3, "50": -1}["30"]
    return [sorted(F.read(image, []), key=lambda p: p["x"])[i]]
