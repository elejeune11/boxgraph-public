import math

from scipy.integrate import quad


def run(inputs, settings):
    vt, ron = inputs["vt"], inputs["ron"]
    ea, er = settings.get("epsabs", 1e-13), settings.get("epsrel", 1e-11)

    # e^{1/v} e^{-e^x/v} = e^{(1 - e^x)/v}: combined so that no factor overflows
    def g(x):
        return math.exp((1.0 - math.exp(x)) / vt)

    # the integrand is negligible once (e^x - 1)/v exceeds ~700
    upper = math.log(1.0 + 700.0 * vt)
    num = quad(lambda x: x * g(x), 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    # e^{1/v} Gamma[0, 1/v] = Int_0^oo e^{(1 - e^x)/v} dx (substitute y = e^x/v)
    gam = quad(g, 0.0, upper, epsabs=ea, epsrel=er, limit=400)[0]
    return {"F": ron * num / (vt + ron * gam)}
