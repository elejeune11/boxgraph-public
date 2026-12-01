def run(inputs, settings):
    return {"xbeta": inputs["kBT"] / inputs["fbeta"]}


def symbolic():
    import sympy as sp
    kBT, fbeta = sp.symbols("kBT fbeta", positive=True)
    return {"xbeta": kBT / fbeta}
