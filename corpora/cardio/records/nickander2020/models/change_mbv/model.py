"""Rest-to-stress increase of MBV in percentage points: stress minus rest."""


def run(inputs, settings):
    return {"dX": inputs["X_stress"] - inputs["X_rest"]}


def symbolic():
    import sympy as sp
    s, r = sp.symbols("X_stress X_rest", positive=True)
    return {"dX": s - r}
