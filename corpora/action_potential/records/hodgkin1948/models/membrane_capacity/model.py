# C = tau / R. tau in ms, R in ohm*cm^2, C in uF/cm^2:
# C [F/cm^2] = tau[ms]*1e-3 / R; in uF/cm^2 multiply by 1e6, so C = tau*1e3 / R.


def run(inputs, settings):
    return {"C": inputs["tau"] * 1e3 / inputs["R"]}


def symbolic():
    import sympy as sp
    tau, R = sp.symbols("tau R", positive=True)
    return {"C": tau * 1000 / R}
