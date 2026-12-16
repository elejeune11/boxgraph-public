def run(inputs, settings):
    return {"Q_new": inputs["Q"] * (1.0 + inputs["f"])}


def symbolic():
    import sympy as sp
    Q, f = sp.symbols("Q f", positive=True)
    return {"Q_new": Q * (1 + f)}
