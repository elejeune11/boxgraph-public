def run(inputs, settings):
    return {"MRR": inputs["CFR"] / inputs["FFR"]}


def symbolic():
    import sympy as sp
    CFR, FFR = sp.symbols("CFR FFR", positive=True)
    return {"MRR": CFR / FFR}
