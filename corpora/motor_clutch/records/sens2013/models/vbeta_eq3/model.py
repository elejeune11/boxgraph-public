def run(inputs, settings):
    # (1/s) * pN / (pN/nm) = nm/s
    return {"vbeta": inputs["koff0"] * inputs["fstar"] / inputs["kb"]}


def symbolic():
    import sympy as sp
    koff0, fstar, kb = sp.symbols("koff0 fstar kb", positive=True)
    return {"vbeta": koff0 * fstar / kb}
