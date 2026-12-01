# p2 >= 2 F_kappa: the largest F_kappa consistent with a value of p2.
def run(inputs, settings):
    return {"Fk_max": inputs["p2"] / 2.0}


def symbolic():
    import sympy as sp
    p2 = sp.Symbol("p2", positive=True)
    return {"Fk_max": p2 / 2}
