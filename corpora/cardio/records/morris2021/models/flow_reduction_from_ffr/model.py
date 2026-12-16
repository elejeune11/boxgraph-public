# The Discussion reads FFR as the fraction of undiseased flow that remains: "An FFR of 0.75 indicates a 25%
# reduction of flow in that artery, compared with the undiseased state".
def run(inputs, settings):
    return {"pct": 100.0 * (1.0 - inputs["FFR"])}


def symbolic():
    import sympy as sp
    FFR = sp.symbols("FFR", positive=True)
    return {"pct": 100 * (1 - FFR)}
