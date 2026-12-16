def run(inputs, settings):
    return {"dEr": inputs["dEr_choline"] * (1.0 - inputs["ratio"])}


def symbolic():
    import sympy as sp
    d0, ratio = sp.symbols("dEr_choline ratio", real=True)
    return {"dEr": d0 * (1 - ratio)}
