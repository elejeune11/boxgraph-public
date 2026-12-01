import math


def run(inputs, settings):
    scale = math.sqrt(2.0 * inputs["sigma_m"] * inputs["h"] * 1e-9 * inputs["koff0"] / inputs["a0"])  # m/s
    return {"vfront": scale * inputs["vfbar"] * 1e6}


def symbolic():
    import sympy as sp
    s, h, k, a0, vf = sp.symbols("sigma_m h koff0 a0 vfbar", positive=True)
    return {"vfront": sp.sqrt(2 * s * h * sp.Float(1e-9) * k / a0) * vf * 10**6}
