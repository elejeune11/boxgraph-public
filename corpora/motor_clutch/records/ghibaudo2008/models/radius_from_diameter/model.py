# Eq. 1 is written with the pillar radius r; the paper prints pillar diameters (p. 3).


def run(inputs, settings):
    return {"r": inputs["d"] / 2.0}


def symbolic():
    import sympy as sp
    d = sp.symbols("d", positive=True)
    return {"r": d / 2}
