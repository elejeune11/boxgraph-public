def run(inputs, settings):
    return {"dE21": inputs["fcross"] / inputs["f12"]}


def symbolic():
    import sympy as sp
    fcross, f12 = sp.symbols("fcross f12", positive=True)
    return {"dE21": fcross / f12}
