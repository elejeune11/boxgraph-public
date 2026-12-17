"""The prior's slowest transition rate: one transition per the slowest realistic time scale, k = 1/T."""


def run(inputs, settings):
    return {"k_min": 1.0 / inputs["T"]}


def symbolic():
    import sympy as sp
    T = sp.symbols("T", positive=True)
    return {"k_min": 1 / T}
