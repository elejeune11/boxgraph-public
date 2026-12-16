def run(inputs, settings):
    return {"reserve": inputs["stress"] / inputs["rest"]}


def symbolic():
    import sympy as sp

    stress, rest = sp.symbols("stress rest", positive=True)
    return {"reserve": stress / rest}
