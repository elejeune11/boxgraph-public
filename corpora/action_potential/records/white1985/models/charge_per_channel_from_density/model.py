def run(inputs, settings):
    return {"q": inputs["Q_max"] / inputs["N"]}


def symbolic():
    import sympy as sp
    Q, N = sp.symbols("Q_max N", positive=True)
    return {"q": Q / N}
