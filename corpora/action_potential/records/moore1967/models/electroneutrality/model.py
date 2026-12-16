# Charge balance of a bathing solution: chloride equals the net charge of the other ions (all in mM).


def run(inputs, settings):
    cations = inputs["Na"] + inputs["Li"] + inputs["K"] + inputs["Cs"] + inputs["Rb"] + 2 * inputs["Ca"] + 2 * inputs["Mg"]
    return {"Cl": cations - 2 * inputs["SO4"] - inputs["HCO3"]}


def symbolic():
    import sympy as sp
    Na, Li, K, Cs, Rb, Ca, Mg, SO4, HCO3 = sp.symbols("Na Li K Cs Rb Ca Mg SO4 HCO3", nonnegative=True)
    return {"Cl": Na + Li + K + Cs + Rb + 2 * Ca + 2 * Mg - 2 * SO4 - HCO3}
