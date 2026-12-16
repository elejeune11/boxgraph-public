# The paper's single-vessel wall shear stress (rota2023 p. 10, tau = 4 mu v / r; Fig. S2: r = 15 um carrying
# v = 500 um/s) with the viscosity the released code uses, muVES_Velocity.m line 22: mu = 1e-3 Pa s (also
# muVES_3D.m line 767). The code itself computes no wall shear stress; it computes v = Q / (pi r^2) (line 175)
# from Poiseuille resistances 8 mu L / (pi r^4) (line 84). dtau is the paper's dWSS = dp/(2 l) dr (p. 8) with
# dp = 8 mu l v / r^2, the pressure that gives v at r (Poiseuille, as line 84 and 175): dtau = 4 mu v dr / r^2.
# Units: mu Pa s, v um/s, r and dr um; tau and dtau in mPa.


def run(inputs, settings):
    mu, v, r, dr = inputs["mu"], inputs["v"] * 1e-6, inputs["r"] * 1e-6, inputs["dr"] * 1e-6
    return {"tau": 4 * mu * v / r * 1e3, "dtau": 4 * mu * v * dr / r ** 2 * 1e3}


def symbolic():
    import sympy as sp
    mu, v, r, dr = sp.symbols("mu v r dr", positive=True)
    return {"tau": 4 * mu * v * sp.Rational(1, 10**6) / (r * sp.Rational(1, 10**6)) * 1000,
            "dtau": 4 * mu * v * dr / r ** 2 * sp.Rational(1, 10**6) * 1000}
