def run(inputs, settings):
    # nC/cm2 / mV = uF/cm2
    return {"Cm": inputs["Q"] / inputs["dV"]}


def symbolic():
    import sympy as sp
    Q, dV = sp.symbols("Q dV", positive=True)
    return {"Cm": Q / dV}
