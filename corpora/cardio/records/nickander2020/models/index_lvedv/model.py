"""LVEDVI = LVEDV / BSA (the units of the ports make the division direct)."""


def run(inputs, settings):
    return {"Xi": inputs["X"] / inputs["BSA"]}


def symbolic():
    import sympy as sp
    X, BSA = sp.symbols("X BSA", positive=True)
    return {"Xi": X / BSA}
