# Vl gl + VK (gK)r = 0 at the resting potential in choline sea water.


def run(inputs, settings):
    return {"gKr": -inputs["Vl"] * inputs["gl"] / inputs["VK"]}


def symbolic():
    import sympy as sp
    Vl, gl, VK = sp.symbols("Vl gl VK", real=True)
    return {"gKr": -Vl * gl / VK}
