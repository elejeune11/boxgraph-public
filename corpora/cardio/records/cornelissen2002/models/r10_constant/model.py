# Resistance of the tenth compartment (p. 2): R10 = 30/(Q_i N_i), the pressure drop from the outflow
# of the ninth compartment to the outflow of the tree over the total flow of the dilated tree.
# Units: mmHg and ml/s in, mmHg*s/ml out.


def run(inputs, settings):
    return {"R10": (inputs["P_out9"] - inputs["Pout"]) / inputs["Q_total"]}


def symbolic():
    import sympy as sp
    P_out9, Pout, Q_total = sp.symbols("P_out9 Pout Q_total", positive=True)
    return {"R10": (P_out9 - Pout) / Q_total}
