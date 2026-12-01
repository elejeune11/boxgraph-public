# E = k_net / (c r0): the conversion the Methods describe in words (p. 8). Our code.
# pN/nm / nm = pN/nm^2 = 1e-12 N / 1e-18 m^2 = 1e6 Pa = 1e3 kPa


def run(inputs, settings):
    return {"E": 1000.0 * inputs["knet"] / (inputs["ksub_factor"] * inputs["r0"])}


def symbolic():
    import sympy as sp
    knet, r0, c = sp.symbols("knet r0 ksub_factor", positive=True)
    return {"E": 1000 * knet / (c * r0)}
