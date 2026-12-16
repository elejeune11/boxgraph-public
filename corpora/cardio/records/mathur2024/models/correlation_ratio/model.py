# Fold change of the correlation coefficient: r with non-linear kinetics over r with constant kinetics.


def run(inputs, settings):
    return {"ratio": inputs["r_nl"] / inputs["r_c"]}


def symbolic():
    import sympy as sp
    r_nl, r_c = sp.symbols("r_nl r_c", positive=True)
    return {"ratio": r_nl / r_c}
