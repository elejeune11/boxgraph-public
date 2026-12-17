# Prior of the DDM model in column k of Fig. S6b, by the exact enumeration of ddm_model_prior.
import importlib.util
import os

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ddm_model_prior", "model.py")
_spec = importlib.util.spec_from_file_location("ddm_model_prior_model", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)

# the columns of Fig. S6b, as its binary image shows them
COLUMNS = {
    1: frozenset({"dl", "bexp", "ndt"}),
    2: frozenset({"dc", "bc", "ndt"}),
    3: frozenset({"dc", "bexp", "ndt"}),
    4: frozenset({"dl", "bc", "ndt"}),
}


def run(inputs, settings):
    p = _base.model_probabilities(float(settings["c_leak_bc"]))
    k = int(round(inputs["k"]))
    return {"p": p.get(COLUMNS[k], 0.0)}
