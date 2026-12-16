# Variant of bilayer_postbifurcation_A10: the closing formula for b with 4 lambda^F_1 in place of
# the printed 2 lambda^F_1, i.e. b = -(k_F h)^2 (B_F + mu_R B_S)/(4 lambda^F_1 eps_C (A_F + mu_R A_S)).
# Everything else is the printed model, loaded from its directory.
import importlib.util
from pathlib import Path


def _printed():
    p = Path(__file__).resolve().parent.parent / "bilayer_postbifurcation_A10" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_bilayer", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    out = _printed().run(inputs, settings)
    return {"b": out["b"] / 2}
