def run(inputs, settings):
    return {"improvement": 100.0 * (inputs["r_lut"] / inputs["r_raw"] - 1.0)}


def symbolic():
    import sympy as sp
    r_raw, r_lut = sp.symbols("r_raw r_lut", positive=True)
    return {"improvement": 100 * (r_lut / r_raw - 1)}
