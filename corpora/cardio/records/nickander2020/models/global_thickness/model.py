"""Global thickness, GT = 0.05 + 1.60 LVM^0.84 LVEDV^-0.49, as printed (LVM g, LVEDV ml, GT mm)."""


def run(inputs, settings):
    return {"GT": 0.05 + 1.60 * inputs["LVM"] ** 0.84 * inputs["LVEDV"] ** -0.49}


def symbolic():
    import sympy as sp
    LVM, LVEDV = sp.symbols("LVM LVEDV", positive=True)
    return {"GT": sp.Rational(5, 100) + sp.Rational(160, 100) * LVM ** sp.Rational(84, 100) * LVEDV ** sp.Rational(-49, 100)}
