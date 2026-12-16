def run(inputs, settings):
    return {"beta": inputs["alpha"] / inputs["K"]}


def symbolic():
    import sympy as sp
    alpha, K = sp.symbols("alpha K", positive=True)
    return {"beta": alpha / K}
