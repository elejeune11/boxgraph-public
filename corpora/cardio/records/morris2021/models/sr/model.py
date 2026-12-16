# SR = (Pa - Pd) / Q; Q in mL/min converted to mL/s for the output in mmHg s/mL.
def run(inputs, settings):
    return {"SR": (inputs["Pa"] - inputs["Pd"]) / (inputs["Q"] / 60.0)}


def symbolic():
    import sympy as sp
    Pa, Pd, Q = sp.symbols("Pa Pd Q", positive=True)
    return {"SR": 60 * (Pa - Pd) / Q}
