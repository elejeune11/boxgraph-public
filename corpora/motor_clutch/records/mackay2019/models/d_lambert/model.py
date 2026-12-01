import math


def run(inputs, settings):
    from scipy.special import lambertw
    c, t0, fh, th = inputs["c"], inputs["tau0"], inputs["fhat"], inputs["tauhat"]
    q = t0 * math.exp(c * fh) - th
    z = -c * fh * t0 * math.exp(-c * fh * th / q) / q
    # the printed W(.) without a branch; the principal branch gives d > 0 (the other gives d = -c)
    return {"d": c * th / q + lambertw(z, settings.get("branch", 0)).real / fh}
