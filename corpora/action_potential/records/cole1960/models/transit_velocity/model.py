def run(inputs, settings):
    return {"v": inputs["d"] / inputs["t"]}


def symbolic():
    import sympy as sp
    d, t = sp.symbols("d t", positive=True)
    return {"v": d / t}
