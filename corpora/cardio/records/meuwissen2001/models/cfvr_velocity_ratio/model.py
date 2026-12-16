def run(inputs, settings):
    return {"CFR": inputs["APV_hyper"] / inputs["APV_base"]}


def symbolic():
    import sympy as sp
    APV_hyper, APV_base = sp.symbols("APV_hyper APV_base", positive=True)
    return {"CFR": APV_hyper / APV_base}
