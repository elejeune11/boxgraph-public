# Eq. 5: Q = 1.08 (Ti/T) Qi. Ti and T are both relative to blood temperature (both negative),
# so their ratio is positive. Q is in the unit of Qi (mL/min).


def run(inputs, settings):
    return {"Q": inputs["c"] * (inputs["Ti"] / inputs["T"]) * inputs["Qi"]}


def symbolic():
    import sympy as sp
    c, Ti, T, Qi = sp.symbols("c Ti T Qi", positive=True)
    return {"Q": c * (Ti / T) * Qi}
