def run(inputs, settings):
    # g in mS/cm^2 -> R in ohm cm^2
    return {"R": 1000.0 / inputs["g"]}


def symbolic():
    import sympy as sp
    g = sp.Symbol("g", positive=True)
    return {"R": 1000 / g}
