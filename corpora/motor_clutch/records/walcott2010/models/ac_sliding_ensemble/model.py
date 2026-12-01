# b = N kappa ka / (k0d (k0d + ka)) [pN s/nm]; v = F / b [nm/s].


def run(inputs, settings):
    F, N, kappa, ka, k0d = (inputs[k] for k in ("F", "N", "kappa", "ka", "k0d"))
    b = N * kappa * ka / (k0d * (k0d + ka))
    return {"v": F / b, "b": b}


def symbolic():
    import sympy as sp
    F, N, kappa, ka, k0d = sp.symbols("F N kappa ka k0d", positive=True)
    b = N * kappa * ka / (k0d * (k0d + ka))
    return {"v": F / b, "b": b}
