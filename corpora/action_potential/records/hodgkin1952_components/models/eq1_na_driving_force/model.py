# Eq. 1: gNa = INa/(V - VNa). The paper divides sodium current by (V - VNa);
# this model gives that divisor, in mV.


def run(inputs, settings):
    return {"V_minus_VNa": inputs["V"] - inputs["VNa"]}


def symbolic():
    import sympy as sp
    V, VNa = sp.symbols("V VNa", real=True)
    return {"V_minus_VNa": V - VNa}
