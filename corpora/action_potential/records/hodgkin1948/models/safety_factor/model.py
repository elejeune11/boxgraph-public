# Safety factor (p. 16): ratio of the action potential height to the critical level of
# depolarization. Both in mV, so the ratio is dimensionless.


def run(inputs, settings):
    return {"S": inputs["V_ap"] / inputs["V_crit"]}


def symbolic():
    import sympy as sp
    V_ap, V_crit = sp.symbols("V_ap V_crit", positive=True)
    return {"S": V_ap / V_crit}
