# E_hi = E_lo + G w; G in Pa/um times w in um gives Pa, divided by 1000 for kPa.


def run(inputs, settings):
    return {"E_hi": inputs["E_lo"] + inputs["G"] * inputs["w"] / 1000.0}


def symbolic():
    import sympy as sp
    E_lo, G, w = sp.symbols("E_lo G w", positive=True)
    return {"E_hi": E_lo + G * w / 1000}
