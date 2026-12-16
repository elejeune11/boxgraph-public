# level of line k = bias + k * half-width (mL/min)
def run(inputs, settings):
    return {"level": inputs["bias"] + inputs["k"] * inputs["half"]}


def symbolic():
    import sympy as sp
    bias, half, k = sp.symbols("bias half k")
    return {"level": bias + k * half}
