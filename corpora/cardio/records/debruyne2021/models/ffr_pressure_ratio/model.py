def run(inputs, settings):
    return {"FFR": inputs["Pd_hyper"] / inputs["Pa_hyper"]}


def symbolic():
    import sympy as sp
    Pd_hyper, Pa_hyper = sp.symbols("Pd_hyper Pa_hyper", positive=True)
    return {"FFR": Pd_hyper / Pa_hyper}
