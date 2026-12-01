# Eq. 3: Fmyo = F0 (v0 - v)/(v0 + c v).


def run(inputs, settings):
    F0, v0, c, v = inputs["F0"], inputs["v0"], inputs["c"], inputs["v"]
    return {"Fmyo": F0 * (v0 - v) / (v0 + c * v)}


def symbolic():
    import sympy as sp
    F0, v0, c, v = sp.symbols("F0 v0 c v", positive=True)
    return {"Fmyo": F0 * (v0 - v) / (v0 + c * v)}
