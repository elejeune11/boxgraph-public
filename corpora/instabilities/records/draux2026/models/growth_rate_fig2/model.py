# Fig. 2 caption: sigma-bar = -k-bar^3 + F-bar k-bar - 1/k-bar, the rescaled form of Eq. 5.


def run(inputs, settings):
    k, F = inputs["k"], inputs["F"]
    return {"sigma": -k ** 3 + F * k - 1.0 / k}


def symbolic():
    import sympy as sp
    k, F = sp.symbols("k F", positive=True)
    return {"sigma": -k ** 3 + F * k - 1 / k}
