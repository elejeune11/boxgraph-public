"""The mean-field location of maximal friction (mf_vmax) as a function of xi*: the paper states
that in the mean field it does not depend on xi*, so xi* is taken and not used."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_vmax", os.path.join(os.path.dirname(__file__), "..", "mf_vmax", "model.py"))
MV = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MV)


def run(inputs, settings):
    v, _ = MV.vmax(inputs["kp"])
    return {"vmax": v}
