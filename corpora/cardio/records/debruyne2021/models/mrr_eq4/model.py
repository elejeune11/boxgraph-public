def run(inputs, settings):
    return {"MRR": (inputs["CFR"] / inputs["FFR"]) * (inputs["Pa_rest"] / inputs["Pa_hyper"])}


def symbolic():
    import sympy as sp
    CFR, FFR, Pa_rest, Pa_hyper = sp.symbols("CFR FFR Pa_rest Pa_hyper", positive=True)
    return {"MRR": (CFR / FFR) * (Pa_rest / Pa_hyper)}
