# Table 3 critical wavelength, as wrinkling_table3_conditions, with the abscissa of Figs. 7 and 9:
# the cube root of the 3D stiffness ratio.
import math


def _lcr_h(R, nu):
    kh = (12 / (R * (3 - nu) * (1 + nu))) ** (1 / 3)
    return 2 * math.pi / kh


def run(inputs, settings):
    R3 = inputs["Ef_Es_cbrt"] ** 3
    nus, nuf = inputs["nu_s3d"], inputs["nu_f3d"]
    return {
        "lcr_h_strain": _lcr_h(R3 * (1 - nus**2) / (1 - nuf**2), nus / (1 - nus)),
        "lcr_h_stress": _lcr_h(R3, nus),
    }


def symbolic():
    import sympy as sp
    c, ns, nf = sp.symbols("Ef_Es_cbrt nu_s3d nu_f3d", positive=True)

    def l(R, nu):
        return 2 * sp.pi * (R * (3 - nu) * (1 + nu) / 12) ** sp.Rational(1, 3)

    return {"lcr_h_strain": l(c**3 * (1 - ns**2) / (1 - nf**2), ns / (1 - ns)), "lcr_h_stress": l(c**3, ns)}
