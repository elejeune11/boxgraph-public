# Eq. 5: bact = Nact ks kf/(ks + kf) * ka/k0d * 1/(ka + k0d).  pN/nm * (1/s)/(1/s) / (1/s) = pN s/nm.


def run(inputs, settings):
    Nact, ks, kf, ka, k0d = (inputs[k] for k in ("Nact", "ks", "kf", "ka", "k0d"))
    return {"bact": Nact * ks * kf / (ks + kf) * ka / k0d / (ka + k0d)}


def symbolic():
    import sympy as sp
    Nact, ks, kf, ka, k0d = sp.symbols("Nact ks kf ka k0d", positive=True)
    return {"bact": Nact * ks * kf / (ks + kf) * ka / k0d / (ka + k0d)}
