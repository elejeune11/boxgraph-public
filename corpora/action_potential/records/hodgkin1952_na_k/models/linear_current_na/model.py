# INa = gNa (V - VNa); mS/cm^2 times mV is uA/cm^2, so / 1000 for mA/cm^2.
def run(inputs, settings):
    return {"INa": inputs["gNa"] * (inputs["V"] - inputs["VNa"]) / 1000.0}


def symbolic():
    import sympy as sp
    gNa = sp.Symbol("gNa", positive=True)
    V, VNa = sp.symbols("V VNa", real=True)
    return {"INa": gNa * (V - VNa) / 1000}
