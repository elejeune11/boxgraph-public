def run(inputs, settings):
    # the mean of paired differences equals the difference of the means when both are over the same patients
    return {"dMR": inputs["MR_rest"] - inputs["MR_stress"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("MR_rest MR_stress", positive=True)
    return {"dMR": a - b}
