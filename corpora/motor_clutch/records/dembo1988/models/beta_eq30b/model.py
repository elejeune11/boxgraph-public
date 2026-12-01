# Eq. 30b: cm^-2 * erg^2 / (erg * dyn/cm) = (erg/cm^2)/(dyn/cm) = dimensionless.
def run(inputs, settings):
    return {"beta": inputs["Atotal"] * inputs["Bz"] ** 2 / (inputs["Mb"] * inputs["kappa"])}


def symbolic():
    import sympy as sp
    Atotal, Bz, Mb, kappa = sp.symbols("Atotal Bz Mb kappa", positive=True)
    return {"beta": Atotal * Bz**2 / (Mb * kappa)}
