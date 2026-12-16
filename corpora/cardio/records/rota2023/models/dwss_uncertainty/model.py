def run(inputs, settings):
    dp = inputs["dp"]                 # Pa
    length = inputs["l"]              # um
    dr = inputs["dr"]                 # um (the ratio dr / l is unit-free)
    return {"dwss": dp / (2.0 * length) * dr * 1e3}


def symbolic():
    import sympy as sp
    dp, l, dr = sp.symbols("dp l dr", positive=True)
    return {"dwss": dp / (2 * l) * dr * 10**3}
