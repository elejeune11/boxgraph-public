# The apex at which a spike is drawn: v is set to the apex (+30 mV) at the detected spike before it
# is reset to c (Fig. 3 caption), so every drawn spike peaks at v_peak whatever its number n.


def run(inputs, settings):
    return {"apex": inputs["v_peak"]}


def symbolic():
    import sympy as sp
    v_peak, n = sp.symbols("v_peak n", real=True)
    return {"apex": v_peak + 0 * n}
