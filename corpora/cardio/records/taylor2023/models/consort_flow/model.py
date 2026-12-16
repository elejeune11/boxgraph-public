# Sequential exclusions: each percentage is of the cases still in the flow at that box of Fig. 2.
def run(inputs, settings):
    N0, e1, e2, e3, e4 = (inputs[k] for k in ("N0", "e1", "e2", "e3", "e4"))
    return {
        "p1": 100.0 * e1 / N0,
        "p2": 100.0 * e2 / (N0 - e1),
        "p3": 100.0 * (e3 + e4) / (N0 - e1 - e2),
        "N": N0 - e1 - e2 - e3 - e4,
    }


def symbolic():
    import sympy as sp
    N0, e1, e2, e3, e4 = sp.symbols("N0 e1 e2 e3 e4", positive=True)
    return {"p1": 100 * e1 / N0, "p2": 100 * e2 / (N0 - e1), "p3": 100 * (e3 + e4) / (N0 - e1 - e2),
            "N": N0 - e1 - e2 - e3 - e4}
