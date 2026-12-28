def run(inputs, settings):
    return {"ratio": inputs["theta_new"] / inputs["theta_ref"]}


def symbolic():
    import sympy as sp
    theta_new, theta_ref = sp.symbols("theta_new theta_ref", positive=True)
    return {"ratio": theta_new / theta_ref}
