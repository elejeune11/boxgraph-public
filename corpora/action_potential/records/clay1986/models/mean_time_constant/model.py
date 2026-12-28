# Arithmetic mean of four time constants, ms.


def run(inputs, settings):
    return {"tau": (inputs["tau_a"] + inputs["tau_b"] + inputs["tau_c"] + inputs["tau_d"]) / 4}


def symbolic():
    import sympy as sp
    a, b, c, d = sp.symbols("tau_a tau_b tau_c tau_d", positive=True)
    return {"tau": (a + b + c + d) / 4}
