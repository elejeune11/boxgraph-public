def run(inputs, settings):
    s = inputs["dp"] / inputs["dp_ref"]
    return {"v": inputs["v_ref"] * s, "wss": inputs["wss_ref"] * s}


def symbolic():
    import sympy as sp
    v_ref, wss_ref, dp_ref, dp = sp.symbols("v_ref wss_ref dp_ref dp", positive=True)
    return {"v": v_ref * dp / dp_ref, "wss": wss_ref * dp / dp_ref}
