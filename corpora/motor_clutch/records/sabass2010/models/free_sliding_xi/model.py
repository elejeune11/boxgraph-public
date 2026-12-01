"""With all bonds open the slider moves at v = F_D/xi (p. 3); the section-4 estimate of xi
uses the lamellipodium, where 'we hardly have any adhesion sites': xi = F_D/v."""


def run(inputs, settings):
    return {"xi": inputs["FD"] / inputs["v"]}      # pN / (nm/s) = pN s/nm


def symbolic():
    import sympy as sp
    FD, v = sp.symbols("FD v", positive=True)
    return {"xi": FD / v}
