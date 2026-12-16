# v_i = 0.185 d_i^0.138  =>  Q_i = 0.145 d_i^2.138 (p. 2): flow is velocity times the lumen area
# pi d^2/4, so the flow prefactor is pi/4 times the velocity prefactor and the exponent rises by 2.
# All ports dimensionless (the paper states no units for v, d or Q here).
import math


def run(inputs, settings):
    return {"q_coef": math.pi / 4.0 * inputs["v_coef"], "q_exp": inputs["v_exp"] + 2.0}


def symbolic():
    import sympy as sp
    v_coef, v_exp = sp.symbols("v_coef v_exp", positive=True)
    return {"q_coef": sp.pi / 4 * v_coef, "q_exp": v_exp + 2}
