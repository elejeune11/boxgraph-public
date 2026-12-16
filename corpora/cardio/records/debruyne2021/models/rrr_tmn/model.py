def run(inputs, settings):
    return {"RRR": (inputs["Tmn_rest"] / inputs["Tmn_hyper"]) * (inputs["Pd_rest"] / inputs["Pd_hyper"])}


def symbolic():
    import sympy as sp
    Tmn_rest, Tmn_hyper, Pd_rest, Pd_hyper = sp.symbols("Tmn_rest Tmn_hyper Pd_rest Pd_hyper", positive=True)
    return {"RRR": (Tmn_rest / Tmn_hyper) * (Pd_rest / Pd_hyper)}
