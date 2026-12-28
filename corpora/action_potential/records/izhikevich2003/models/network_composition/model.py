# The network of the printed program has Ne excitatory and Ni inhibitory neurons (p. 3): their ratio
# and their sum, which the text prints as "4 to 1" and "1000".


def run(inputs, settings):
    return {"ratio": inputs["Ne"] / inputs["Ni"], "total": inputs["Ne"] + inputs["Ni"]}


def symbolic():
    import sympy as sp
    Ne, Ni = sp.symbols("Ne Ni", positive=True)
    return {"ratio": Ne / Ni, "total": Ne + Ni}
