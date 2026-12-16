# MVR = Pd / Q. Ports: Pd in mmHg, Q in mL/min, MVR in mmHg s/mL (the unit the paper prints), so Q is turned into mL/s.
def run(inputs, settings):
    return {"MVR": inputs["Pd"] / (inputs["Q"] / 60.0)}


def symbolic():
    import sympy as sp
    Pd, Q = sp.symbols("Pd Q", positive=True)
    return {"MVR": 60 * Pd / Q}
