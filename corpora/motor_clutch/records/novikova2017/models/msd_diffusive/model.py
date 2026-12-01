def run(inputs, settings):
    return {"msd": 2.0 * inputs["vc"] ** 2 * inputs["tau_p"] * inputs["t"]}


def symbolic():
    import sympy as sp
    vc, tau_p, t = sp.symbols("vc tau_p t", positive=True)
    return {"msd": 2 * vc**2 * tau_p * t}
