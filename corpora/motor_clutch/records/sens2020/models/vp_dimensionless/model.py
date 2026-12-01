def run(inputs, settings):
    return {"vpbar": inputs["vp"] / inputs["vbeta"]}


def symbolic():
    import sympy as sp
    vp, vb = sp.symbols("vp vbeta", positive=True)
    return {"vpbar": vp / vb}
