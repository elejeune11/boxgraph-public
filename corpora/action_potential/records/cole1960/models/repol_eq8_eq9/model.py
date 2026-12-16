import math


def _lookup(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) <= 1e-9 * max(1.0, abs(x)):
            return yi
    raise ValueError(f"no value at x = {x}")


def max_difference(a, p, x, k, dt, t_max):
    """max over t/tau of |[a + (1 - a) e^-t]^p - exp(-x k t)|, t in units of the Eq. 8 tau.
    k is the Eq. 9 rate in units of 1/tau (1 as printed; tau/tau_x when Eq. 9 uses tau_x)."""
    n = int(round(t_max / dt))
    worst = 0.0
    for i in range(n + 1):
        t = i * dt
        worst = max(worst, abs((a + (1 - a) * math.exp(-t)) ** p - math.exp(-x * k * t)))
    return worst


def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    ys = [100.0 * max_difference(_lookup(inputs["n0_over_ninf"], x), inputs["p"], x, 1.0,
                                 settings["dt"], settings["t_max"]) for x in xs]
    return {"diff": {"x": xs, "y": ys}}
