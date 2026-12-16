# FFR = Pd / Pa (model ffr) with Pd = Pa - dP (model pressure_gradient), as the Limitations combine a minimum
# gradient and an assumed mean arterial pressure into an FFR bound.
def run(inputs, settings):
    return {"FFR": (inputs["Pa"] - inputs["dP"]) / inputs["Pa"]}


def symbolic():
    import sympy as sp
    Pa, dP = sp.symbols("Pa dP", positive=True)
    return {"FFR": (Pa - dP) / Pa}
