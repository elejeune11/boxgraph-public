# Eq. 2: k_off = k0_off exp(gamma F / kb T). gamma in nm, F in N, kT in J.
import math


def run(inputs, settings):
    x = inputs["gamma"] * 1e-9 * inputs["F"] / inputs["kT"]  # nm -> m
    return {"k_off": inputs["k0_off"] * math.exp(x)}


def symbolic():
    import sympy as sp
    k0_off, gamma, F, kT = sp.symbols("k0_off gamma F kT", positive=True)
    return {"k_off": k0_off * sp.exp(gamma * sp.Rational(1, 10**9) * F / kT)}
