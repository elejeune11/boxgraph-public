def run(inputs, settings):
    return {"msd": (inputs["vc"] * inputs["t"]) ** 2}


def symbolic():
    import sympy as sp
    vc, t = sp.symbols("vc t", positive=True)
    return {"msd": (vc * t) ** 2}
