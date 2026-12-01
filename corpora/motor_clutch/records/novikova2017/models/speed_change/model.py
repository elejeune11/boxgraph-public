def run(inputs, settings):
    a, b = inputs["v_soft"], inputs["v_stiff"]
    return {"factor": b / a, "decrease": 100.0 * (a - b) / a}


def symbolic():
    import sympy as sp
    v_soft, v_stiff = sp.symbols("v_soft v_stiff", positive=True)
    return {"factor": v_stiff / v_soft, "decrease": 100 * (v_soft - v_stiff) / v_soft}
