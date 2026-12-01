import math


def run(inputs, settings):
    n = int(settings.get("n_theta", 1000))
    h = math.pi / n
    s = sum(abs(math.cos((k + 0.5) * h)) for k in range(n)) * h
    return {"FOI": s / math.pi}


def symbolic():
    import sympy as sp
    th = sp.symbols("theta", real=True)
    val = (sp.integrate(sp.cos(th), (th, 0, sp.pi / 2)) - sp.integrate(sp.cos(th), (th, sp.pi / 2, sp.pi))) / sp.pi
    return {"FOI": val}
