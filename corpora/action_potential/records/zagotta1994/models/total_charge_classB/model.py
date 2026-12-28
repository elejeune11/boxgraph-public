# Scheme VIII (class B): each of the N subunits makes one transition of charge z1, then one concerted
# transition of charge z2 opens the channel. Total charge before opening: Z = N z1 + z2.


def run(inputs, settings):
    return {"Z": inputs["N"] * inputs["z1"] + inputs["z2"]}


def symbolic():
    import sympy as sp
    N, z1, z2 = sp.symbols("N z1 z2", positive=True)
    return {"Z": N * z1 + z2}
