# Eq. 42.


def run(inputs, settings):
    E, nu, k = inputs["Es"], inputs["nu_s"], inputs["k"]
    return {"K": 2 * E / ((3 - nu) * (1 + nu)) * k}


def symbolic():
    import sympy as sp
    E, nu, k = sp.symbols("Es nu_s k", positive=True)
    return {"K": 2 * E / ((3 - nu) * (1 + nu)) * k}
