# TCA = (pi/4)(D_R^2 + D_L^2 + D_C^2) in mm^2 from diameters in mm; shares in percent.
import math


def run(inputs, settings):
    a = {k: math.pi / 4 * inputs[k] ** 2 for k in ("D_R", "D_L", "D_C")}
    tca = sum(a.values())
    return {"TCA": tca,
            "share_R": 100 * a["D_R"] / tca,
            "share_L": 100 * a["D_L"] / tca,
            "share_C": 100 * a["D_C"] / tca}


def symbolic():
    import sympy as sp
    DR, DL, DC = sp.symbols("D_R D_L D_C", positive=True)
    tca = sp.pi / 4 * (DR**2 + DL**2 + DC**2)
    return {"TCA": tca,
            "share_R": 100 * sp.pi / 4 * DR**2 / tca,
            "share_L": 100 * sp.pi / 4 * DL**2 / tca,
            "share_C": 100 * sp.pi / 4 * DC**2 / tca}
