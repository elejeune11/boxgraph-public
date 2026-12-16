# gNa = INa / (EM - ENa); mA/cm^2 per mV is mho/cm^2, so x 1000 for mmho/cm^2.
def run(inputs, settings):
    return {"gNa": 1000.0 * inputs["INa"] / (inputs["EM"] - inputs["ENa"])}


def symbolic():
    import sympy as sp
    INa, EM, ENa = sp.symbols("INa EM ENa")
    return {"gNa": 1000 * INa / (EM - ENa)}
