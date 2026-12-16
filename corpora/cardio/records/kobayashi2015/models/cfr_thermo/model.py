def run(inputs, settings):
    return {"CFR": inputs["Tmn_rest"] / inputs["Tmn_hyp"]}


def symbolic():
    import sympy as sp
    Tmn_rest, Tmn_hyp = sp.symbols("Tmn_rest Tmn_hyp", positive=True)
    return {"CFR": Tmn_rest / Tmn_hyp}
