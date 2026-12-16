def run(inputs, settings):
    return {"z": inputs["zf"] + inputs["zb"]}


def symbolic():
    import sympy as sp
    zf, zb = sp.symbols("zf zb", positive=True)
    return {"z": zf + zb}
