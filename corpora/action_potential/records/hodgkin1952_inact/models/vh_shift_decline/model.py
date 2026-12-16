def run(inputs, settings):
    # V is measured from rest (depolarization negative); with the h(V) curve fixed on the
    # absolute potential, a fall of the resting potential by d raises V_h by d. mV throughout.
    return {"decline": inputs["Vh_used"] - inputs["Vh_fresh"]}


def symbolic():
    import sympy as sp
    Vh_fresh, Vh_used = sp.symbols("Vh_fresh Vh_used", real=True)
    return {"decline": Vh_used - Vh_fresh}
