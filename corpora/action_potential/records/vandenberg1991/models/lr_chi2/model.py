# Likelihood-ratio statistic for nested models: twice the difference of maximum log(likelihood)s.
def run(inputs, settings):
    return {"chi2": 2.0 * (inputs["LL_general"] - inputs["LL_sub"])}


def symbolic():
    import sympy as sp
    g, s = sp.symbols("LL_general LL_sub", real=True)
    return {"chi2": 2 * (g - s)}
