# Wall shear stress tau = 8 v eta / d (p. 10, as used by Stepp et al.) at constant viscosity: the
# diameter ratio is the velocity ratio over the shear ratio, "60% (2.1/1.3)" (p. 11).
# Ports dimensionless (ratios; the increase as a fraction).


def run(inputs, settings):
    return {"dd": inputs["v_ratio"] / inputs["tau_ratio"] - 1.0}


def symbolic():
    import sympy as sp
    v_ratio, tau_ratio = sp.symbols("v_ratio tau_ratio", positive=True)
    return {"dd": v_ratio / tau_ratio - 1}
