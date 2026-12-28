# Hodgkin and Huxley's V is positive for hyperpolarization; their zero is taken as E = Ezero.


def run(inputs, settings):
    return {"E": inputs["Ezero"] - inputs["V"]}


def symbolic():
    import sympy as sp
    V, Ezero = sp.symbols("V Ezero", real=True)
    return {"E": Ezero - V}
