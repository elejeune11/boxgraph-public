import math


def run(inputs, settings):
    """Solve [1 - exp(-t/tau)]^p = level for t."""
    return {"t_half": -inputs["tau"] * math.log(1 - inputs["level"] ** (1.0 / inputs["p"]))}


def symbolic():
    import sympy as sp
    tau, p, level = sp.symbols("tau p level", positive=True)
    return {"t_half": -tau * sp.log(1 - level ** (1 / p))}
