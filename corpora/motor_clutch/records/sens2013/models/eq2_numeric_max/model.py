import math

from scipy.optimize import minimize_scalar


def _force(logr, ron):
    # Eq. 2 in units of N f*, with r = exp(logr) > 1
    return ron * logr / (ron + math.exp(logr))


def run(inputs, settings):
    ron = inputs["ron"]
    hi = max(5.0, 2 * math.log(ron + 2) + 5)
    res = minimize_scalar(lambda x: -_force(x, ron), bounds=(1e-9, hi), method="bounded",
                          options={"xatol": settings.get("xatol", 1e-12)})
    logr = res.x
    r = math.exp(logr)
    return {"Fmax": inputs["N"] * inputs["fstar"] * _force(logr, ron),
            "vstar": inputs["vbeta"] * r * logr}
