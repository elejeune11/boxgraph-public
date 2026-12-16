def run(inputs, settings):
    # mV / (mA/cm2) = ohm*cm2
    return {"R": inputs["V"] / inputs["I"]}


def symbolic():
    import sympy as sp
    V, I = sp.symbols("V I", positive=True)
    return {"R": V / I}
