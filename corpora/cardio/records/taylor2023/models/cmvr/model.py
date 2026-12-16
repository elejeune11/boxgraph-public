# CMVR = 1000 Pd / Q: Pd in mmHg, Q in mL/min, CMVR in mmHg min/L (Wood units). The paper's factor 1,000 is the
# mL -> L conversion that makes mmHg min/mL into Wood units.
def run(inputs, settings):
    return {"CMVR": 1000.0 * inputs["Pd"] / inputs["Q"]}


def symbolic():
    import sympy as sp
    Pd, Q = sp.symbols("Pd Q", positive=True)
    return {"CMVR": 1000 * Pd / Q}
