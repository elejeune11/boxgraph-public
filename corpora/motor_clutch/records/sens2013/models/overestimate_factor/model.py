import math

from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import lambertw


def _eq6(vt, ron, ea, er):
    def g(x):
        return math.exp((1.0 - math.exp(x)) / vt)

    upper = math.log(1.0 + 700.0 * vt)
    num = quad(lambda x: x * g(x), 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    gam = quad(g, 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    return ron * num / (vt + ron * gam)


def run(inputs, settings):
    ron = inputs["ron"]
    ea, er = settings.get("epsabs", 1e-13), settings.get("epsrel", 1e-11)
    # maximum of Eq. 2: N f* W(r_on/e) (the closed form of Eq. 4 is not used here: Eq. 2 maximised directly)
    def f2(logr):
        return ron * logr / (ron + math.exp(logr))

    hi2 = max(5.0, 2 * math.log(ron + 2) + 5)
    m2 = -minimize_scalar(lambda x: -f2(x), bounds=(1e-9, hi2), method="bounded",
                          options={"xatol": settings.get("xatol", 1e-9)}).fun
    # maximum of Eq. 6 over log v~, searched around the Eq. 2 optimum
    W = float(lambertw(ron / math.e).real)
    lv0 = math.log(ron * (1 + 1 / W))
    m6 = -minimize_scalar(lambda lv: -_eq6(math.exp(lv), ron, ea, er), bounds=(lv0 - 4, lv0 + 4),
                          method="bounded", options={"xatol": settings.get("xatol", 1e-9)}).fun
    return {"factor": m2 / m6}
