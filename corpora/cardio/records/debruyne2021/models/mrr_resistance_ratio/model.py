def run(inputs, settings):
    return {"MRR": inputs["R_rest"] / inputs["R_hyper"]}


def symbolic():
    import sympy as sp
    R_rest, R_hyper = sp.symbols("R_rest R_hyper", positive=True)
    return {"MRR": R_rest / R_hyper}
