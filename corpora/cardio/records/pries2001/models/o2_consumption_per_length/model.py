# Tissue region w x h (um^2) around each vessel consuming at M0 (cm3 O2 per cm3 tissue per min).
# Per um of vessel length the tissue volume is w*h um^3 = w*h*1e-12 cm^3.


def run(inputs, settings):
    return {"q": inputs["M0"] * inputs["w"] * inputs["h"] * 1e-12}


def symbolic():
    import sympy as sp
    M0, w, h = sp.symbols("M0 w h", positive=True)
    return {"q": M0 * w * h * sp.Rational(1, 10**12)}
