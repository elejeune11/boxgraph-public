# Table 2, m_oo column (p. 515): m_oo = (g'_Na / g'_Na(-oo))^(1/3).


def run(inputs, settings):
    return {"m_inf": (inputs["gNa_p"] / inputs["gNa_p_max"]) ** (1 / 3)}


def symbolic():
    import sympy as sp
    g, gmax = sp.symbols("gNa_p gNa_p_max", positive=True)
    return {"m_inf": (g / gmax) ** sp.Rational(1, 3)}
