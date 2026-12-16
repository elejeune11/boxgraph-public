# p. 523: "multiply all alpha's and beta's by a factor phi = 3^((T' - 6.3)/10), this being correct
# for a Q10 of 3": phi = Q10 ** ((T - T_ref) / 10), temperatures in degC.


def run(inputs, settings):
    return {"phi": inputs["Q10"] ** ((inputs["T"] - inputs["T_ref"]) / 10.0)}


def symbolic():
    import sympy as sp
    Q10, T, T_ref = sp.symbols("Q10 T T_ref", positive=True)
    return {"phi": Q10 ** ((T - T_ref) / 10)}
