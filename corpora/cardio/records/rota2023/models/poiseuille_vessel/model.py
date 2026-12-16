import math


def run(inputs, settings):
    dp = inputs["dp"]                 # Pa
    r = inputs["r"] * 1e-6            # m
    length = inputs["l"] * 1e-6       # m
    mu = inputs["mu"]                 # Pa s
    resistance = 128.0 * mu * length / (math.pi * (2.0 * r) ** 4)   # Pa s / m^3
    q = dp / resistance                                              # m^3/s
    v = q / (math.pi * r ** 2)                                       # m/s
    tau = 4.0 * mu * v / r                                           # Pa
    return {"v": v * 1e6, "tau": tau * 1e3}


def symbolic():
    import sympy as sp
    dp, r, l, mu = sp.symbols("dp r l mu", positive=True)
    rm, lm = r * sp.Rational(1, 10**6), l * sp.Rational(1, 10**6)
    v = dp * (2 * rm) ** 4 / (128 * mu * lm) / rm ** 2
    return {"v": v * 10**6, "tau": 4 * mu * v / rm * 10**3}
