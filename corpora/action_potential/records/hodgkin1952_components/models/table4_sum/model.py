# Delta E_K = Delta E_r + Delta V_K (Table 4).


def run(inputs, settings):
    return {"dEK": inputs["dEr"] + inputs["dVK"]}


def symbolic():
    import sympy as sp
    dEr, dVK = sp.symbols("dEr dVK", real=True)
    return {"dEK": dEr + dVK}
