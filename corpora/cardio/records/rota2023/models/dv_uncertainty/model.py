def run(inputs, settings):
    dp = inputs["dp"]                 # Pa
    mu = inputs["mu"]                 # Pa s
    length = inputs["l"] * 1e-6       # m
    r = inputs["r"] * 1e-6            # m
    dr = inputs["dr"] * 1e-6          # m
    dv = dp / (8.0 * mu * length) * 2.0 * r * dr                    # m/s
    return {"dv": dv * 1e6}


def symbolic():
    import sympy as sp
    dp, mu, l, r, dr = sp.symbols("dp mu l r dr", positive=True)
    return {"dv": dp / (8 * mu * l / 10**6) * 2 * (r / 10**6) * (dr / 10**6) * 10**6}
