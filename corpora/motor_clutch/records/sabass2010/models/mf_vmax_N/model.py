"""The mean-field location of maximal friction (mf_vmax) as a function of N: the total friction
N f* is linear in N (as the paper states), so its maximum lies where that of f* does."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_vmax", os.path.join(os.path.dirname(__file__), "..", "mf_vmax", "model.py"))
MV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MV)


def run(inputs, settings):
    if inputs["N"] <= 0:
        return {"vmax": None}
    v, _ = MV.vmax(inputs["kp"])
    return {"vmax": v}
