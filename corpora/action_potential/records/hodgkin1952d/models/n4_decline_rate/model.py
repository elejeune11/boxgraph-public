# -(1/g_K) dg_K/dt from g_K = gbar_K n^4 (6) and dn/dt = alpha_n (1 - n) - beta_n n (7); rates in 1/msec.


def run(inputs, settings):
    a, b, n = inputs["alpha_n"], inputs["beta_n"], inputs["n"]
    return {"rate": 4.0 * (b - a * (1.0 - n) / n)}


def symbolic():
    import sympy as sp
    a, b, n = sp.symbols("alpha_n beta_n n", positive=True)
    return {"rate": 4 * (b - a * (1 - n) / n)}
