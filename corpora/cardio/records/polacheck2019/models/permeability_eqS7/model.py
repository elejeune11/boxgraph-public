"""Eq. S7: P_D = (2 r_vessel / I_vessel) dI_ECM/dt, returned in cm/s.

dI_ECM/dt is in intensity units per second and I_vessel in the same intensity units,
so their ratio is 1/s."""


def run(inputs, settings):
    r_cm = inputs["r_vessel"] * 1e-4  # um -> cm
    return {"P_D": 2.0 * r_cm * inputs["dIECM_dt"] / inputs["I_vessel"]}


def symbolic():
    import sympy as sp
    r, I, dI = sp.symbols("r_vessel I_vessel dIECM_dt", positive=True)
    return {"P_D": 2 * r / 10**4 * dI / I}
