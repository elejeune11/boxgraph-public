def run(inputs, settings):
    # ohm*cm2 x uF/cm2 = us; mV / (ohm*cm2) = mA/cm2
    tau = inputs["R"] * inputs["C"]
    ta = inputs["tau_a"]
    A = (inputs["V"] / inputs["R"]) / (1.0 - ta / tau)
    return {"A": A, "k": 1.0 / tau, "tau": tau}


def symbolic():
    import sympy as sp
    C, R, V, ta = sp.symbols("C R V tau_a", positive=True)
    tau = R * C
    return {"A": (V / R) / (1 - ta / tau), "k": 1 / tau, "tau": tau}
