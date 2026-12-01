"""Dimensionless speed and viscous friction coefficient: v* = v r/k-, xi* = xi k-/kappa."""


def run(inputs, settings):
    return {"v_star": inputs["v"] * inputs["r"] / inputs["kminus"],
            "xi_star": inputs["xi"] * inputs["kminus"] / inputs["kappa"]}


def symbolic():
    import sympy as sp
    v, r, kminus, xi, kappa = sp.symbols("v r kminus xi kappa", positive=True)
    return {"v_star": v * r / kminus, "xi_star": xi * kminus / kappa}
