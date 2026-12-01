import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_equilibria_eq7", os.path.join(_here, "..", "equilibria_eq7", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def run(inputs, settings):
    # the levels do not depend on t: they are the fixed points of Eq. 6 at the applied force
    out = _eq.run({k: inputs[k] for k in ("Phi", "Nt", "gamma", "phi_c", "phi_s")}, settings)
    return {"Ns": out["Ns"], "Nu": out["Nu"]}
