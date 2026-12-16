def run(inputs, settings):
    return {"CFR": inputs["APV_hyp"] / inputs["APV_rest"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("APV_hyp APV_rest", positive=True)
    return {"CFR": a / b}
