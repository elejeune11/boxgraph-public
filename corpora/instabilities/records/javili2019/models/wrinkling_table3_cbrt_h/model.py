# Table 3 critical wavelength times the film thickness h (l_cr in the unit of h), against the cube root
# of the 3D stiffness ratio, as plotted in Fig. 9.
import math


def _lcr_h(R, nu):
    kh = (12 / (R * (3 - nu) * (1 + nu))) ** (1 / 3)
    return 2 * math.pi / kh


def run(inputs, settings):
    R3 = inputs["Ef_Es_cbrt"] ** 3
    nus, nuf, h = inputs["nu_s3d"], inputs["nu_f3d"], inputs["h"]
    return {
        "l_cr_strain": h * _lcr_h(R3 * (1 - nus**2) / (1 - nuf**2), nus / (1 - nus)),
        "l_cr_stress": h * _lcr_h(R3, nus),
    }


def symbolic():
    import sympy as sp
    c, ns, nf, h = sp.symbols("Ef_Es_cbrt nu_s3d nu_f3d h", positive=True)

    def l(R, nu):
        return 2 * sp.pi * (R * (3 - nu) * (1 + nu) / 12) ** sp.Rational(1, 3)

    return {"l_cr_strain": h * l(c**3 * (1 - ns**2) / (1 - nf**2), ns / (1 - ns)), "l_cr_stress": h * l(c**3, ns)}
