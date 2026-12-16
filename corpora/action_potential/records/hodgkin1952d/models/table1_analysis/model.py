# The analysis of Table 1 (p. 509): from the final potassium conductance g_Koo at each
# depolarization and the time constant tau_n used to fit eqn. (11),
#   n_oo = (g_Koo / gbar_K)^(1/4)  (eqn. 6),   alpha_n = n_oo / tau_n,   beta_n = (1 - n_oo) / tau_n
# (from eqns. 9 and 10). Curves in, curves out, indexed by V (mV).


def run(inputs, settings):
    g, tau = inputs["gKinf"], inputs["tau_n"]
    tmap = dict(zip(tau["x"], tau["y"]))
    xs = [x for x in g["x"] if x in tmap]
    n = [(gy / inputs["gKbar"]) ** 0.25 for x, gy in zip(g["x"], g["y"]) if x in tmap]
    t = [tmap[x] for x in xs]
    return {"n_inf": {"x": xs, "y": n},
            "alpha_n": {"x": xs, "y": [a / b for a, b in zip(n, t)]},
            "beta_n": {"x": xs, "y": [(1 - a) / b for a, b in zip(n, t)]}}
