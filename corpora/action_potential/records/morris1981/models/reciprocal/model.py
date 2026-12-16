# lambdabar = 1/x for a rate constant the paper prints as the fraction 1/x.


def run(inputs, settings):
    return {"rate": 1.0 / inputs["x"]}


def symbolic():
    import sympy as sp
    x = sp.symbols("x", positive=True)
    return {"rate": 1 / x}
