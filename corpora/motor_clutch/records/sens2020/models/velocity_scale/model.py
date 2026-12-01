def run(inputs, settings):
    return {"vbeta": inputs["fb"] * inputs["koff0"] / inputs["kb"]}


def symbolic():
    import sympy as sp
    fb, koff0, kb = sp.symbols("fb koff0 kb", positive=True)
    return {"vbeta": fb * koff0 / kb}
