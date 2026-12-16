# The rate constants derived from the parameters of eqn. (11) (p. 509-510):
#   n_oo = (g_Koo / gbar_K)^(1/4) (eqn. 6), alpha_n = n_oo / tau_n, beta_n = (1 - n_oo) / tau_n.


def run(inputs, settings):
    n = (inputs["gKinf"] / inputs["gKbar"]) ** 0.25
    return {"n_inf": n, "alpha_n": n / inputs["tau_n"], "beta_n": (1 - n) / inputs["tau_n"]}


def symbolic():
    import sympy as sp
    g, gbar, tau = sp.symbols("gKinf gKbar tau_n", positive=True)
    n = (g / gbar) ** sp.Rational(1, 4)
    return {"n_inf": n, "alpha_n": n / tau, "beta_n": (1 - n) / tau}
