# Traction stress (Eq. 7) and bound fraction from Eq. 9 with the slip bond of Eq. 3; solver shared with
# traction_twopath.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "li2010_solver", os.path.join(_HERE, "..", "traction_twopath", "_solver.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def run(inputs, settings):
    i = inputs
    ku = S.ku_slip(i["ku0"], i["gamma"])
    r = S.solve(i["v0"], ku, i["kl"], i["kr"], i["d0"], i["lam"] * S.LAM_N_S_PER_M_TO_PN_S_PER_NM,
                i["x0"], i["kb0"], i["rho_r"], settings["dx"], settings["x_max"])
    return {"F": r["F"], "bound": r["bound"]}
