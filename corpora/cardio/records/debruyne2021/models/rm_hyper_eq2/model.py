# Eq. 2: R = Pd,hyper / Qmax; mmHg / (mL/min) -> Wood units is a factor 1000.


def run(inputs, settings):
    return {"R": inputs["Pd_hyper"] / inputs["Qmax"] * 1000.0}


def symbolic():
    import sympy as sp
    Pd_hyper, Qmax = sp.symbols("Pd_hyper Qmax", positive=True)
    return {"R": Pd_hyper / Qmax * 1000}
