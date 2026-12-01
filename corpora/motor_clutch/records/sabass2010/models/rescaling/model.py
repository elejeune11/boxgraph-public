"""Section 4 rescaling: time with 1/k-, length with 1/r, force with kappa/r.
Reference force kappa/r, speed k-/r, viscous friction coefficient (kappa/r)/(k-/r) = kappa/k-."""


def run(inputs, settings):
    kappa, r, km = inputs["kappa"], inputs["r"], inputs["kminus"]
    return {"F_ref": kappa / r,          # pN/nm / (1/nm) = pN
            "v_ref": km / r,             # (1/s) / (1/nm) = nm/s
            "xi_ref": kappa / km}        # pN/nm / (1/s) = pN s/nm


def symbolic():
    import sympy as sp
    kappa, r, kminus = sp.symbols("kappa r kminus", positive=True)
    return {"F_ref": kappa / r, "v_ref": kminus / r, "xi_ref": kappa / kminus}
