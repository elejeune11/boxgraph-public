# The analysis of Table 2 (pp. 513-516): from g'_Na (the conductance the fit of eqn. 19 would reach
# without inactivation), tau_m, tau_h and h_oo at each depolarization,
#   m_oo = (g'_Na / g'_Na(-oo))^(1/3)  (m_oo -> 1 at large depolarizations, p. 515),
#   alpha_m = m_oo / tau_m,  beta_m = (1 - m_oo) / tau_m,
#   alpha_h = h_oo / tau_h,  beta_h = (1 - h_oo) / tau_h.
# Curves in, curves out, indexed by V (mV).


def run(inputs, settings):
    def table(c):
        return dict(zip(c["x"], c["y"]))
    g, tm, hi, th = (table(inputs[k]) for k in ("gNa_p", "tau_m", "h_inf", "tau_h"))
    xs = [x for x in inputs["gNa_p"]["x"] if x in tm and x in hi and x in th]
    m = [(g[x] / inputs["gNa_p_max"]) ** (1 / 3) for x in xs]
    return {"m_inf": {"x": xs, "y": m},
            "alpha_m": {"x": xs, "y": [mi / tm[x] for mi, x in zip(m, xs)]},
            "beta_m": {"x": xs, "y": [(1 - mi) / tm[x] for mi, x in zip(m, xs)]},
            "alpha_h": {"x": xs, "y": [hi[x] / th[x] for x in xs]},
            "beta_h": {"x": xs, "y": [(1 - hi[x]) / th[x] for x in xs]}}
