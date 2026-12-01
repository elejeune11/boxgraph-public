# Dilution of the stocks in the mix of Supplementary Table 1. The total volume is taken as the sum of
# the three listed volumes; the initiators (0.1% APS and 0.2% TEMED by volume, Methods) are left out.


def run(inputs, settings):
    V = inputs["V_AA"] + inputs["V_bis"] + inputs["V_PBS"]
    return {"AA": inputs["c_AA"] * inputs["V_AA"] / V, "bis": inputs["c_bis"] * inputs["V_bis"] / V}


def symbolic():
    import sympy as sp
    cA, cB, VA, VB, VP = sp.symbols("c_AA c_bis V_AA V_bis V_PBS", positive=True)
    V = VA + VB + VP
    return {"AA": cA * VA / V, "bis": cB * VB / V}
