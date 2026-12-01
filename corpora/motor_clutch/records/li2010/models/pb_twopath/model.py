# Pb_ss(x) of Eq. 9 at one extension x, two-pathway catch bond (Eq. 2); solver shared with traction_twopath.
import importlib.util
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "li2010_solver", os.path.join(_HERE, "..", "traction_twopath", "_solver.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def run(inputs, settings):
    i = inputs
    ku = S.ku_twopath(i["ku1"], i["gamma1"], i["ku2"], i["gamma2"])
    r = S.solve(i["v0"], ku, i["kl"], i["kr"], i["d0"], i["lam"] * S.LAM_N_S_PER_M_TO_PN_S_PER_NM,
                i["x0"], i["kb0"], 1.0, settings["dx"], settings["x_max"])
    return {"Pb": float(np.interp(i["x"], r["x"], r["pb"]))}
