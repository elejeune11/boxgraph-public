def run(inputs, settings):
    return {"MRR": (inputs["Qmax"] / inputs["Qrest"]) * (inputs["Pa_rest"] / inputs["Pd_hyper"])}


def symbolic():
    import sympy as sp
    Qmax, Qrest, Pa_rest, Pd_hyper = sp.symbols("Qmax Qrest Pa_rest Pd_hyper", positive=True)
    return {"MRR": (Qmax / Qrest) * (Pa_rest / Pd_hyper)}
