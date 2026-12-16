# Q = 1.08 (T/Ti) Qi, as the Fig. 1 inset prints it (the temperature ratio is the inverse of the text's).


def run(inputs, settings):
    if inputs["Ti"] == 0:
        return {"Q": None}
    return {"Q": inputs["c"] * (inputs["T"] / inputs["Ti"]) * inputs["Qi"]}


def symbolic():
    import sympy as sp
    c, Ti, T, Qi = sp.symbols("c Ti T Qi", positive=True)
    return {"Q": c * (T / Ti) * Qi}
