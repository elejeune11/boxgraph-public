# Eq. 6 of Cornelissen et al. 2002; log10_no is log10 of [NO] in mol/m^3 (the x axis of Fig. 4A).


def run(inputs, settings):
    no = 10.0 ** inputs["log10_no"]
    k = inputs["hs_trf"]
    return {"trf": 1.0 - no ** k / (inputs["no50"] ** k + no ** k)}


def symbolic():
    import sympy as sp
    x, k, no50 = sp.symbols("log10_no hs_trf no50", real=True)
    no = 10 ** x
    return {"trf": 1 - no ** k / (no50 ** k + no ** k)}
