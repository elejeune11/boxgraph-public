# Charge on a capacity: nC/cm2 over uF/cm2 is mV. The sign of the charge (cathodal positive, as the
# labels of Figs. 8 and 9) carries to the displacement (depolarization positive).
def run(inputs, settings):
    return {"dV": inputs["Q"] / inputs["Cm"]}


def symbolic():
    import sympy as sp
    Q = sp.symbols("Q")
    Cm = sp.symbols("Cm", positive=True)
    return {"dV": Q / Cm}
