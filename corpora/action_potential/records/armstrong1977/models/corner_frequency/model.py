import math

# tau in ms -> f_c in Hz: 1/(2 pi tau[s]) = 1000/(2 pi tau[ms])


def run(inputs, settings):
    return {"f_c": 1000.0 / (2.0 * math.pi * inputs["tau"])}


def symbolic():
    import sympy as sp
    tau = sp.symbols("tau", positive=True)
    return {"f_c": 1000 / (2 * sp.pi * tau)}
