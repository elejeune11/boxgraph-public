# p. 513: g'_Na = gbar_Na m_oo^3 h_0, the conductance reached if h stayed at its resting value h_0.
# At large depolarizations m_oo -> 1, so g'_Na(-oo) = gbar_Na h_0, i.e. h_0 = g'_Na(-oo) / gbar_Na
# (gbar_Na = 70.7 m.mho/cm2 for this axon, Fig. 6 legend).


def run(inputs, settings):
    return {"h0": inputs["gNa_p_max"] / inputs["gNa_bar"]}


def symbolic():
    import sympy as sp
    g, gbar = sp.symbols("gNa_p_max gNa_bar", positive=True)
    return {"h0": g / gbar}
