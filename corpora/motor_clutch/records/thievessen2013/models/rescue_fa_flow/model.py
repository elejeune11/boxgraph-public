# Same reading as rescue_lp_flow, for flow within maturing FA. Inputs um/min; output percent.


def run(inputs, settings):
    ko, var, ref = inputs["x_ko"], inputs["x_variant"], inputs["x_reference"]
    return {"rescue": 100.0 * (ko - var) / (ko - ref)}


def symbolic():
    import sympy as sp
    ko, var, ref = sp.symbols("x_ko x_variant x_reference", positive=True)
    return {"rescue": 100 * (ko - var) / (ko - ref)}
