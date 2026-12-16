def run(inputs, settings):
    return {"RRR": inputs["CFR"] * (inputs["Pd_rest"] / inputs["Pd_hyper"])}


def symbolic():
    import sympy as sp
    CFR, Pd_rest, Pd_hyper = sp.symbols("CFR Pd_rest Pd_hyper", positive=True)
    return {"RRR": CFR * (Pd_rest / Pd_hyper)}
