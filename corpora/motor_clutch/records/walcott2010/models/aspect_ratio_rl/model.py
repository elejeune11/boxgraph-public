# R_L = h/L; h in nm, L in um (1 um = 1000 nm).


def run(inputs, settings):
    return {"RL": inputs["h"] / (inputs["L"] * 1000.0)}


def symbolic():
    import sympy as sp
    h, L = sp.symbols("h L", positive=True)
    return {"RL": h / (L * 1000)}
