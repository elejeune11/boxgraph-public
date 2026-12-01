PN_PER_NM2_IN_KPA = 1e3  # 1 pN/nm^2 = 1e-12 N / 1e-18 m^2 = 1e6 Pa = 1e3 kPa


def run(inputs, settings):
    return {"E": inputs["kb"] / inputs["a"] * PN_PER_NM2_IN_KPA}


def symbolic():
    import sympy as sp
    kb, a = sp.symbols("kb a", positive=True)
    return {"E": kb / a * PN_PER_NM2_IN_KPA}
