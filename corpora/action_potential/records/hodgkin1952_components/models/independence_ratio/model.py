# Fig. 7 legend: (I'Na)/(INa) = (c exp((V - VNa)/24) - 1)/(exp((V - VNa)/24) - 1);
# c = 0 gives the printed choline form -1/(exp((V - VNa)/24) - 1).
import math


def run(inputs, settings):
    e = math.exp((inputs["V"] - inputs["VNa"]) / inputs["RTF"])
    return {"ratio": (inputs["c"] * e - 1.0) / (e - 1.0)}


def symbolic():
    import sympy as sp
    V, VNa, c = sp.symbols("V VNa c", real=True)
    RTF = sp.symbols("RTF", positive=True)
    e = sp.exp((V - VNa) / RTF)
    return {"ratio": (c * e - 1) / (e - 1)}
