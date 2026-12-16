# Eq. 1: gNa = INa/(V - VNa). mA/cm^2 divided by mV is mho/cm^2; x 1000 gives mmho/cm^2.


def run(inputs, settings):
    return {"gNa": 1000.0 * inputs["INa"] / (inputs["V"] - inputs["VNa"])}


def symbolic():
    import sympy as sp
    INa, V, VNa = sp.symbols("INa V VNa", real=True)
    return {"gNa": 1000 * INa / (V - VNa)}
