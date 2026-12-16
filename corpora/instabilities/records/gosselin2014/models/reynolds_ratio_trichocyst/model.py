# The two printed definitions, ReL = rho U L / mu and Red = rho U d / mu, share rho, U and mu,
# so Red = ReL * d / L. The trichocyst is printed by its radius r; its diameter is d = 2 r.
def run(inputs, settings):
    d_um = 2.0 * inputs["r"] * 1e-3  # nm -> um
    return {"Red": inputs["ReL"] * d_um / inputs["L"]}


def symbolic():
    import sympy as sp
    ReL, r, L = sp.symbols("ReL r L", positive=True)
    return {"Red": ReL * 2 * r * sp.Rational(1, 1000) / L}
