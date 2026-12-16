def run(inputs, settings):
    return {"PPV": 100.0 * (inputs["VVI"] - inputs["LVI"]) / inputs["VVI"]}


def symbolic():
    import sympy as sp
    VVI, LVI = sp.symbols("VVI LVI", positive=True)
    return {"PPV": 100 * (VVI - LVI) / VVI}
