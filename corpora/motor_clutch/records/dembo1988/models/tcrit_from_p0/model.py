# p0 of Eq. 36 solved for T_crit; c.g.s.: cm/s * poise (dyn s/cm^2) * cm/cm = dyn/cm.
def run(inputs, settings):
    return {"Tcrit": 8.0 * inputs["p0"] * inputs["eta"] * inputs["Dg"] / inputs["Dv"]}


def symbolic():
    import sympy as sp
    p0, eta, Dg, Dv = sp.symbols("p0 eta Dg Dv", positive=True)
    return {"Tcrit": 8 * p0 * eta * Dg / Dv}
