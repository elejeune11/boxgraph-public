"""Binomial standard error of a proportion, SEM = sqrt(p(1-p)/n), solved for n. Ports are in percent."""


def run(inputs, settings):
    p = inputs["p"] / 100.0
    sem = inputs["sem"] / 100.0
    return {"n": p * (1.0 - p) / sem**2}


def symbolic():
    import sympy as sp
    p, sem = sp.symbols("p sem", positive=True)
    return {"n": (p / 100) * (1 - p / 100) / (sem / 100) ** 2}
