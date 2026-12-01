def run(inputs, settings):
    return {"kb0": 1.0 / (inputs["K"] * inputs["tau"])}


def symbolic():
    import sympy as sp
    tau, K = sp.symbols("tau K", positive=True)
    return {"kb0": 1 / (K * tau)}
