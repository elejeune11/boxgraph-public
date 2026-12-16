# SR = MVR (1 - r) / r; the flow and the resistance unit cancel in the ratio, so SR keeps MVR's unit.
def run(inputs, settings):
    r0, r1 = inputs["PdPa"], inputs["FFR"]
    return {"SR_bl": inputs["MVR_bl"] * (1.0 - r0) / r0, "SR_hyp": inputs["MVR_hyp"] * (1.0 - r1) / r1}


def symbolic():
    import sympy as sp
    m0, m1, r0, r1 = sp.symbols("MVR_bl MVR_hyp PdPa FFR", positive=True)
    return {"SR_bl": m0 * (1 - r0) / r0, "SR_hyp": m1 * (1 - r1) / r1}
