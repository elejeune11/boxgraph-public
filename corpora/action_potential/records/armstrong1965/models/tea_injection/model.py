import math


def run(inputs, settings):
    # axon volume in cm^3 (= mL): pi (d/2)^2 L with d in um -> cm (1e-4)
    r_cm = 0.5 * inputs["d"] * 1e-4
    vol_uL = math.pi * r_cm ** 2 * inputs["L"] * 1000.0  # 1 cm^3 = 1000 uL
    # moles = V_inj [uL] * c_inj [M]; concentration in M = that / vol [uL]; -> mM
    return {"c": 1000.0 * inputs["V_inj"] * inputs["c_inj"] / vol_uL}


def symbolic():
    import sympy as sp
    V_inj, c_inj, d, L = sp.symbols("V_inj c_inj d L", positive=True)
    vol_uL = sp.pi * (d * sp.Rational(1, 20000)) ** 2 * L * 1000
    return {"c": 1000 * V_inj * c_inj / vol_uL}
