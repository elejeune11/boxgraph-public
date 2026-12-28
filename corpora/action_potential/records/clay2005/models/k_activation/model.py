# n_oo^x(V) with n_oo = a_n/(a_n + b_n) (pp. 61-62, 69):
#   a_n = -an_A (V + Va)/(exp(-an_k (V + Va)) - 1),  b_n = Ab exp(-(V + Vb)/Sb); `shift` moves both (positive = hyperpolarizing).
import math


def value(V, p):
    u = V + p["Va"] + p["shift"]
    a = p["an_A"] / p["an_k"] if abs(u) < 1e-7 else -p["an_A"] * u / (math.exp(-p["an_k"] * u) - 1)
    b = p["Ab"] * math.exp(-(V + p["Vb"] + p["shift"]) / p["Sb"])
    return (a / (a + b)) ** p["x"]


def run(inputs, settings):
    return {"nx": value(inputs["V"], inputs)}


def symbolic():
    import sympy as sp
    V, Va, Vb, s = sp.symbols("V Va Vb shift", real=True)
    x, Ab, Sb, A, k = sp.symbols("x Ab Sb an_A an_k", positive=True)
    u = V + Va + s
    a = -A * u / (sp.exp(-k * u) - 1)
    b = Ab * sp.exp(-(V + Vb + s) / Sb)
    return {"nx": (a / (a + b)) ** x}
