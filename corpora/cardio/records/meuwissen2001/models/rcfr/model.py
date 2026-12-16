def run(inputs, settings):
    return {"rCFR": inputs["CFR_target"] / inputs["CFR_ref"]}


def symbolic():
    import sympy as sp
    CFR_target, CFR_ref = sp.symbols("CFR_target CFR_ref", positive=True)
    return {"rCFR": CFR_target / CFR_ref}
