# Charge in each exponential component = initial amplitude x time constant (the paper's rule, p. 10).


def run(inputs, settings):
    qf = inputs["I_f"] * inputs["tau_f"]
    qs = inputs["I_s"] * inputs["tau_s"]
    return {"frac": qf / (qf + qs)}


def symbolic():
    import sympy as sp
    I_f, tau_f, I_s, tau_s = sp.symbols("I_f tau_f I_s tau_s", positive=True)
    return {"frac": I_f * tau_f / (I_f * tau_f + I_s * tau_s)}
