# Shift of the N_inf curve along the voltage axis: the difference of the two half-activation potentials.


def run(inputs, settings):
    return {"shift": inputs["V3_new"] - inputs["V3_old"]}


def symbolic():
    import sympy as sp
    V3_new, V3_old = sp.symbols("V3_new V3_old")
    return {"shift": V3_new - V3_old}
