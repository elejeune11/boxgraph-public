def run(inputs, settings):
    return {"q": inputs["z1"] + (inputs["n"] - 4) * inputs["zm"] + inputs["zp"] + inputs["zl"]}


def symbolic():
    import sympy as sp
    n, z1, zm, zp, zl = sp.symbols("n z1 zm zp zl", positive=True)
    return {"q": z1 + (n - 4) * zm + zp + zl}
