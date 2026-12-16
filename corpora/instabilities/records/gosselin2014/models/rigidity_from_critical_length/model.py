# Eq. 1, l = (B / (zeta_par U))^(1/3), with l = Lcr / ratio, solved for B.
def run(inputs, settings):
    ell = inputs["Lcr"] / inputs["ratio"]  # um
    return {"B": inputs["zetaU"] * ell ** 3}  # N/um * um^3 = N um^2


def symbolic():
    import sympy as sp
    Lcr, ratio, zetaU = sp.symbols("Lcr ratio zetaU", positive=True)
    return {"B": zetaU * (Lcr / ratio) ** 3}
