# Equivalent gating charge of one transition: the sum of the voltage dependences
# (valence x electrical distance) of its forward and reverse rates, in elementary charges.
def run(inputs, settings):
    return {"q_eq": inputs["q_f"] * inputs["x_f"] + inputs["q_r"] * inputs["x_r"]}


def symbolic():
    import sympy as sp
    qf, xf, qr, xr = sp.symbols("q_f x_f q_r x_r", positive=True)
    return {"q_eq": qf * xf + qr * xr}
