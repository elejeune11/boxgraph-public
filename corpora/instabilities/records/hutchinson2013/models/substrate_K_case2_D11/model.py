# Variant of substrate_K_eq2_17: signs reversed as in substrate_K_signfix, and in case 2 the
# factor (D12/D22) multiplying D1bg replaced by (D12/D11), which is what substituting the printed
# t1^(2) = D1bg t_b t_g / D11 (p. 6) into (2.15) gives.
import importlib.util
from pathlib import Path


def _printed():
    p = Path(__file__).resolve().parent.parent / "substrate_K_eq2_17" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_substrate_K", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    P = _printed()
    r = float(inputs["r"])
    D, D3 = P.tensors(r, P.coeff_model().run({"r": r}, settings))
    return {"K_case1": -P.K_case1(D, D3), "K_case2": -P.K_case2(D, D3, D[0][1] / D[0][0])}
