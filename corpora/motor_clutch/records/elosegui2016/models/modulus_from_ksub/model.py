# E = k_sub / (c r_a): the conversion the Supplementary Note describes in words (p. 23). Our code.
# pN/nm / nm = pN/nm^2 = 1e-12 N / 1e-18 m^2 = 1e6 Pa = 1e3 kPa


def run(inputs, settings):
    return {"E": 1000.0 * inputs["ksub"] / (inputs["ksub_factor"] * inputs["ra"])}


def symbolic():
    import sympy as sp
    ksub, ra, c = sp.symbols("ksub ra ksub_factor", positive=True)
    return {"E": 1000 * ksub / (c * ra)}
