def run(inputs, settings):
    return {"dE": (inputs["VNa_low"] - inputs["VNa"]) + inputs["dEr"]}


def symbolic():
    import sympy as sp
    VNa_low, VNa, dEr = sp.symbols("VNa_low VNa dEr", real=True)
    return {"dE": (VNa_low - VNa) + dEr}
