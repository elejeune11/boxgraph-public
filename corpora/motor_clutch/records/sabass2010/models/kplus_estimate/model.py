"""k+ ≈ K_bulk x k- x 1/theta x Phi_b, with the paper's grouped factor K_bulk k- (nm^3/s)
and 1/theta in nm^-1 as in the evaluated line ('10^-4 nm^-1')."""


def run(inputs, settings):
    # nm^3/s * 1/nm * 1/nm^2 = 1/s
    return {"kplus": inputs["Kk"] * inputs["inv_theta"] * inputs["phi"]}


def symbolic():
    import sympy as sp
    Kk, inv_theta, phi = sp.symbols("Kk inv_theta phi", positive=True)
    return {"kplus": Kk * inv_theta * phi}
