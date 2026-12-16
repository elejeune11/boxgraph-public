def run(inputs, settings):
    return {"K0": inputs["kf0"] / inputs["kb0"], "s": inputs["VT"] / (inputs["zf"] + inputs["zb"])}


def symbolic():
    import sympy as sp
    kf0, kb0, zf, zb, VT = sp.symbols("kf0 kb0 zf zb VT", positive=True)
    return {"K0": kf0 / kb0, "s": VT / (zf + zb)}
