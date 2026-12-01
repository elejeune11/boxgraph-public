import math

from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import lambertw


def _eq6(vt, ron, ea, er):
    # Eq. 6 in units of N f*; e^{1/v} folded into the integrands so nothing overflows
    def g(x):
        return math.exp((1.0 - math.exp(x)) / vt)

    upper = math.log(1.0 + 700.0 * vt)
    num = quad(lambda x: x * g(x), 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    gam = quad(g, 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    return ron * num / (vt + ron * gam)


def run(inputs, settings):
    ron = inputs["ron"]
    ea, er = settings.get("epsabs", 1e-13), settings.get("epsrel", 1e-11)
    # search in log v~ around the Eq. 2 optimum
    W = float(lambertw(ron / math.e).real)
    lv0 = math.log(ron * (1 + 1 / W))
    res = minimize_scalar(lambda lv: -_eq6(math.exp(lv), ron, ea, er), bounds=(lv0 - 4, lv0 + 4),
                          method="bounded", options={"xatol": settings.get("xatol", 1e-9)})
    return {"Fmax": inputs["N"] * inputs["fstar"] * (-res.fun),
            "vstar": inputs["vbeta"] * math.exp(res.x)}
