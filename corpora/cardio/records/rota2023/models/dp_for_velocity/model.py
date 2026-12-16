def run(inputs, settings):
    v = inputs["v"] * 1e-6            # m/s
    r = inputs["r"] * 1e-6            # m
    length = inputs["l"] * 1e-6       # m
    mu = inputs["mu"]                 # Pa s
    return {"dp": 8.0 * mu * length * v / r ** 2}


def symbolic():
    import sympy as sp
    v, r, l, mu = sp.symbols("v r l mu", positive=True)
    return {"dp": 8 * mu * (l / 10**6) * (v / 10**6) / (r / 10**6) ** 2}
