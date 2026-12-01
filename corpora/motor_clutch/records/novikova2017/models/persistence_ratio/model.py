def run(inputs, settings):
    return {"ratio": inputs["tau_stiff"] / inputs["tau_soft"]}


def symbolic():
    import sympy as sp
    tau_soft, tau_stiff = sp.symbols("tau_soft tau_stiff", positive=True)
    return {"ratio": tau_stiff / tau_soft}
