# Plane strain film: r_F = 1/(1 - eps)^2 (Eq. 4.1), inverted for the strain at a given ratio.


def run(inputs, settings):
    return {"eps": 1.0 - inputs["r"] ** -0.5}


def symbolic():
    import sympy as sp
    r = sp.symbols("r", positive=True)
    return {"eps": 1 - r ** sp.Rational(-1, 2)}
