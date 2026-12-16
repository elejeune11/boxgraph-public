"""Change in RPP [%] = 100 (stress - rest) / rest."""


def run(inputs, settings):
    return {"dRPP": 100.0 * (inputs["RPP_stress"] - inputs["RPP_rest"]) / inputs["RPP_rest"]}


def symbolic():
    import sympy as sp
    s, r = sp.symbols("RPP_stress RPP_rest", positive=True)
    return {"dRPP": 100 * (s - r) / r}
