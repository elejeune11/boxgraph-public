def run(inputs, settings):
    return {"MRR": inputs["RRR"] * (inputs["Pa_rest"] / inputs["Pd_rest"])}


def symbolic():
    import sympy as sp
    RRR, Pa_rest, Pd_rest = sp.symbols("RRR Pa_rest Pd_rest", positive=True)
    return {"MRR": RRR * (Pa_rest / Pd_rest)}
