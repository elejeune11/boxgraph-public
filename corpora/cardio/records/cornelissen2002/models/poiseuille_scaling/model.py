# "The law of Poiseuille dictates an inverse fourth-power relation between resistance and diameter"
# (p. 12): a fractional reduction r of all diameters raises the resistance by (1 - r)^-4 - 1.
# Ports dimensionless (fractions).


def run(inputs, settings):
    return {"dR": (1.0 - inputs["r"]) ** -4 - 1.0}


def symbolic():
    import sympy as sp
    r = sp.symbols("r", positive=True)
    return {"dR": (1 - r) ** -4 - 1}
