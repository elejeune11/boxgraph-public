# The propagated action potential as the paper computes it (pp. 522-524): eqn. (31),
#   d2V/dt2 = K { dV/dt + (1/C_M) [gK n^4 (V - V_K) + gNa m^3 h (V - V_Na) + gl (V - V_l)] },
# with the subsidiary eqns. (7), (15), (16) unchanged. K is not known in advance: a guessed K is
# inserted and the solution started from the resting state at the foot of the spike, with V
# displaced by V_start (0.1 mV, depolarization) and dV/dt = mu V, mu the positive root of eqn. (32),
#   mu^2 - K mu - K g0 / C_M = 0, g0 the resting conductance.
# V then goes off towards +oo or -oo according as K was too small or too large; the correct K is
# the boundary between the two, found here by bisection (setting k_tol) between k_lo and k_hi.
import importlib.util
import math
from pathlib import Path

from scipy.integrate import solve_ivp

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def _side(p, K, settings):
    q = hh.phi(p)
    n0, m0, h0 = (float(x) for x in hh.steady(0.0))
    g0 = p["gK"] * n0 ** 4 + p["gNa"] * m0 ** 3 * h0 + p["gl"]
    mu = (K + math.sqrt(K * K + 4 * K * g0 / p["CM"])) / 2
    V0 = -p["V_start"]                      # a depolarization is a negative V

    def f(t, y):
        V, W, n, m, h = y
        an, bn, am, bm, ah, bh = (float(x) for x in hh.rates(V))
        INa, IK, Il = hh.currents(p, V, n, m, h)
        return [W, K * (W + (INa + IK + Il) / p["CM"]), q * (an * (1 - n) - bn * n),
                q * (am * (1 - m) - bm * m), q * (ah * (1 - h) - bh * h)]

    def away(t, y):
        return abs(y[0]) - settings.get("v_away", 150.0)
    away.terminal = True
    s = solve_ivp(f, (0, settings.get("t_max", 20.0)), [V0, mu * V0, n0, m0, h0], method="LSODA",
                  rtol=settings.get("rtol", 1e-10), atol=1e-12, max_step=settings.get("dt", 0.01), events=away)
    return 1 if s.y[0, -1] > 0 else -1     # +1: V -> +oo (K too small); -1: V -> -oo (K too large)


def run(inputs, settings):
    p = dict(inputs)
    lo, hi = float(settings.get("k_lo", 5.0)), float(settings.get("k_hi", 20.0))
    slo, shi = _side(p, lo, settings), _side(p, hi, settings)
    if slo == shi:
        return {"K": None}
    while hi - lo > float(settings.get("k_tol", 1e-4)):
        mid = 0.5 * (lo + hi)
        if _side(p, mid, settings) == slo:
            lo = mid
        else:
            hi = mid
    return {"K": 0.5 * (lo + hi)}
