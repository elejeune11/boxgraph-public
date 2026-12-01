# n = side^2: indents in a square array.


def run(inputs, settings):
    return {"n": inputs["side"] * inputs["side"]}


def symbolic():
    import sympy as sp
    side = sp.symbols("side", positive=True)
    return {"n": side * side}
