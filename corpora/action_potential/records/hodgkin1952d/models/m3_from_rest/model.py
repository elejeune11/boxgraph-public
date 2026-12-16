# Eqns. (14), (15), (17) at constant voltage: m rises from m0 = 0 (neglected, p. 512-513) as
# m = m_oo (1 - exp(-t/tau_m)); the sodium conductance is proportional to m^3 (eqn. 14), the
# proportion of sites occupied simultaneously by three activating molecules (p. 512).
# Outputs m^3 at time t and its steady value m_oo^3.
import math


def run(inputs, settings):
    a, b, t = inputs["alpha_m"], inputs["beta_m"], inputs["t"]
    m_inf = a / (a + b)
    m = m_inf * (1.0 - math.exp(-(a + b) * t))
    return {"m3": m**3, "m3_inf": m_inf**3}


def symbolic():
    import sympy as sp
    a, b, t = sp.symbols("alpha_m beta_m t", positive=True)
    m_inf = a / (a + b)
    return {"m3": (m_inf * (1 - sp.exp(-(a + b) * t)))**3, "m3_inf": m_inf**3}
