def run(inputs, settings):
    return {"MRR": (inputs["CFVR"] / inputs["FFR"]) * (inputs["Pa_rest"] / inputs["Pa_hyper"])}


def symbolic():
    import sympy as sp
    CFVR, FFR, Pa_rest, Pa_hyper = sp.symbols("CFVR FFR Pa_rest Pa_hyper", positive=True)
    return {"MRR": (CFVR / FFR) * (Pa_rest / Pa_hyper)}
