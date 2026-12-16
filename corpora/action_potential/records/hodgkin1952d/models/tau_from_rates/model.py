# Eqn. (10): tau_n = 1 / (alpha_n + beta_n).


def run(inputs, settings):
    return {"tau_n": 1.0 / (inputs["alpha_n"] + inputs["beta_n"])}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("alpha_n beta_n", positive=True)
    return {"tau_n": 1 / (a + b)}
