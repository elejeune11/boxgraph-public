# p. 517: V_h, the potential at which h_oo = 0.5 by eqn. (25) with eqns. (23) and (24),
# i.e. where alpha_h = beta_h; found by bisection between -60 and +60 mV.
import math


def _d(V):
    return 0.07 * math.exp(V / 20) - 1 / (math.exp((V + 30) / 10) + 1)


def run(inputs, settings):
    lo, hi = -60.0, 60.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if (_d(lo) > 0) == (_d(mid) > 0):
            lo = mid
        else:
            hi = mid
    return {"Vh": 0.5 * (lo + hi)}
