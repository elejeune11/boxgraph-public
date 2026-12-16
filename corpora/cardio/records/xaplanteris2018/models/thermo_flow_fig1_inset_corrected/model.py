# Corrected variant of the Fig. 1 inset: Q = 1.08 (Ti/T) Qi.


def run(inputs, settings):
    if inputs["T"] == 0:
        return {"Q": None}
    return {"Q": inputs["c"] * (inputs["Ti"] / inputs["T"]) * inputs["Qi"]}


def symbolic():
    import sympy as sp
    c, Ti, T, Qi = sp.symbols("c Ti T Qi", positive=True)
    return {"Q": c * (Ti / T) * Qi}
