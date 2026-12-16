# Mean spacing of ions at number density n: the cube root of the volume per ion, d = n^(-1/3).
N_A = 6.02214076e23  # 1/mol


def run(inputs, settings):
    n_per_m3 = inputs["c"] * 1000.0 * N_A  # mol/L -> mol/m^3 -> ions/m^3
    return {"d": n_per_m3 ** (-1.0 / 3.0) * 1e10}  # m -> angstrom


def symbolic():
    import sympy as sp
    c = sp.symbols("c", positive=True)
    return {"d": (c * 1000 * sp.Float(N_A)) ** sp.Rational(-1, 3) * 10**10}
