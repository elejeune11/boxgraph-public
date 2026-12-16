# Q = 1.08 (Ti/T) Qi; the same ports as debruyne2021/thermo_flow_eq5.


def run(inputs, settings):
    if inputs["T"] == 0:
        return {"Q": None}
    return {"Q": inputs["c"] * (inputs["Ti"] / inputs["T"]) * inputs["Qi"]}


def symbolic():
    import sympy as sp
    c, Ti, T, Qi = sp.symbols("c Ti T Qi", positive=True)
    return {"Q": c * (Ti / T) * Qi}
