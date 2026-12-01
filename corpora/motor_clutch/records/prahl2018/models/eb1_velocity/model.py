# v = mean length change per frame / frame interval.


def run(inputs, settings):
    return {"v": inputs["dL"] / inputs["dt"]}


def symbolic():
    import sympy as sp
    dL, dt = sp.symbols("dL dt", positive=True)
    return {"v": dL / dt}
