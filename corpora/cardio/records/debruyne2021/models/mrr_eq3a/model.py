def run(inputs, settings):
    return {"MRR": inputs["CFR"] * (inputs["Pa_rest"] / inputs["Pd_hyper"])}


def symbolic():
    import sympy as sp
    CFR, Pa_rest, Pd_hyper = sp.symbols("CFR Pa_rest Pd_hyper", positive=True)
    return {"MRR": CFR * (Pa_rest / Pd_hyper)}
