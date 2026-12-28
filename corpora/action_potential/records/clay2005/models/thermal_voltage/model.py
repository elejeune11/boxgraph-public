# kT/q in mV at temperature T in K (p. 61). k and q are the exact SI values.
def run(inputs, settings):
    return {"kTq": 1e3 * 1.380649e-23 * inputs["T"] / 1.602176634e-19}


def symbolic():
    import sympy as sp
    T = sp.Symbol("T", positive=True)
    return {"kTq": 1e3 * sp.Float("1.380649e-23") / sp.Float("1.602176634e-19") * T}
