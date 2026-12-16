# Coefficient K of the lowest-order nonlinear normal traction-deflection relation (2.17) of a
# pre-stretched neo-Hookean half-space, for case 1 (T1 = 0) and case 2 (U1 = 0), as printed on
# p. 6. D_ab = C_ab^-1 from (2.12); D_abg = D_am D_bn D_gk C_mnk (p. 5), with C_mnk(r) from the
# second-order half-space solution (model substrate_coefficients_A3, loaded below).
import importlib.util
import math
from pathlib import Path


def coeff_model():
    p = Path(__file__).resolve().parent.parent / "substrate_coefficients_A3" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_substrate_coefficients", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tensors(r, Cs):
    """D_ab (2.12) and the function D_abg (p. 5)."""
    den = 1 + r + 3 * r * r - r ** 3
    D = [[(r + 1) / den, r * (r - 1) / den], [r * (r - 1) / den, r * (r + 1) / den]]
    C3 = {}
    for a in (1, 2):
        C3[(a, 1, 1)] = Cs[f"C{a}11"]
        C3[(a, 2, 2)] = Cs[f"C{a}22"]
        C3[(a, 1, 2)] = C3[(a, 2, 1)] = Cs[f"C{a}12"]

    def D3(a, b, g):
        return sum(D[a - 1][m - 1] * D[b - 1][n - 1] * D[g - 1][k - 1] * C3[(m, n, k)]
                   for m in (1, 2) for n in (1, 2) for k in (1, 2))

    return D, D3


def K_case1(D, D3):
    D12, D22 = D[0][1], D[1][1]
    return math.pi * (D3(2, 2, 2) - D12 * D22) / D22 ** 2


def K_case2(D, D3, c):
    """pi [(D211 + c D111)(D12/D11)^2 - 2 (D212 + c D112)(D12/D11) + (D222 + c D122)] / Dbar22^2;
    printed with c = D12/D22."""
    D11, D12, D22 = D[0][0], D[0][1], D[1][1]
    Db = D22 - D12 ** 2 / D11
    a = D12 / D11
    return math.pi * ((D3(2, 1, 1) + c * D3(1, 1, 1)) * a ** 2
                      - 2 * (D3(2, 1, 2) + c * D3(1, 1, 2)) * a
                      + (D3(2, 2, 2) + c * D3(1, 2, 2))) / Db ** 2


def run(inputs, settings):
    r = float(inputs["r"])
    D, D3 = tensors(r, coeff_model().run({"r": r}, settings))
    return {"K_case1": K_case1(D, D3), "K_case2": K_case2(D, D3, D[0][1] / D[1][1])}
