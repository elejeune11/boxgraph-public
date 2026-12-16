# Sea water current = INa + Io; choline current = r INa + Io (independence principle,
# choline form r = -1/(exp((V - VNa)/24) - 1)); so INa = (I_sea - I_choline)/(1 - r).
import math


def run(inputs, settings):
    e = math.exp((inputs["V"] - inputs["VNa"]) / inputs["RTF"])
    r = -1.0 / (e - 1.0)
    return {"f": 1.0 / (1.0 - r)}


def symbolic():
    import sympy as sp
    V, VNa = sp.symbols("V VNa", real=True)
    RTF = sp.symbols("RTF", positive=True)
    r = -1 / (sp.exp((V - VNa) / RTF) - 1)
    return {"f": 1 / (1 - r)}
