# f_c taken as inversely proportional to the slope factor; the unknown prefactor cancels in the ratio.


def run(inputs, settings):
    return {"ratio": inputs["ka"] / inputs["dT"]}


def symbolic():
    import sympy as sp
    ka, dT = sp.symbols("ka dT", positive=True)
    return {"ratio": ka / dT}
