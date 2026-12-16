# gNa = INa / (V - VNa); mA/cm^2 per mV is S/cm^2, so x 1000 for mS/cm^2.
def run(inputs, settings):
    return {"gNa": 1000.0 * inputs["INa"] / (inputs["V"] - inputs["VNa"])}


def symbolic():
    import sympy as sp
    INa, V, VNa = sp.symbols("INa V VNa")
    return {"gNa": 1000 * INa / (V - VNa)}
