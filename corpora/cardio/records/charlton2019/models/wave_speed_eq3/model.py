import math


def run(inputs, settings):
    age = inputs["age"]
    k3 = inputs["c0"] + inputs["c1"] * age + inputs["c2"] * age ** 2
    rd = inputs["Rd"]
    eh = rd * (inputs["k1"] * math.exp(inputs["k2"] * rd) + k3)
    return {"k3": k3, "cd": math.sqrt(2.0 * eh / (3.0 * inputs["rho"] * rd))}


def symbolic():
    import sympy as sp
    k1, rho, Rd = sp.symbols("k1 rho Rd", positive=True)
    k2, c0, c1, c2, age = sp.symbols("k2 c0 c1 c2 age")
    k3 = c0 + c1 * age + c2 * age ** 2
    eh = Rd * (k1 * sp.exp(k2 * Rd) + k3)
    return {"k3": k3, "cd": sp.sqrt(2 * eh / (3 * rho * Rd))}
