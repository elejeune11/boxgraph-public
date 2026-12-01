# Weak-state occupancy in the 1 <-> 2 equilibrium, S1/S2 = k21/k12, returned in percent.


def run(inputs, settings):
    return {"S1": 100.0 * inputs["k21_0"] / (inputs["k21_0"] + inputs["k12_0"])}


def symbolic():
    import sympy as sp
    k12_0, k21_0 = sp.symbols("k12_0 k21_0", positive=True)
    return {"S1": 100 * k21_0 / (k21_0 + k12_0)}
