# Table 1, col. 3 (p. 509): n_oo = (g_Koo / gbar_K)^(1/4), from eqn. (6).


def run(inputs, settings):
    return {"n_inf": (inputs["gKinf"] / inputs["gKbar"]) ** 0.25}


def symbolic():
    import sympy as sp
    g, gbar = sp.symbols("gKinf gKbar", positive=True)
    return {"n_inf": (g / gbar) ** sp.Rational(1, 4)}
