# Ratio of the two printed apparent dissociation constants. Units: uM in, dimensionless out.


def run(inputs, settings):
    return {"fold": inputs["kd_wt"] / inputs["kd_dab"]}


def symbolic():
    import sympy as sp
    kd_wt, kd_dab = sp.symbols("kd_wt kd_dab", positive=True)
    return {"fold": kd_wt / kd_dab}
