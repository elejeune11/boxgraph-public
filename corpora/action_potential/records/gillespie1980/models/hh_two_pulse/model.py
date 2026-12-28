# Sodium current of the Hodgkin-Huxley (1952) equations in the test pulse of a two-pulse programme:
# holding potential (steady state) -> conditioning pulse of dt_cond -> gap at the holding potential -> test pulse.
# The clamp is perfect (no series resistance), so m and h relax exponentially in each segment and are
# computed exactly; only the peak is searched for (n_scan points over t_scan msec, then refined).
# With v = V - E0 the depolarization from rest (mV), rates in 1/msec at T_ref, as the 1952 paper gives them:
#   alpha_m = 0.1 (25 - v)/(exp((25 - v)/10) - 1),  beta_m = 4 exp(-v/18)
#   alpha_h = 0.07 exp(-v/20),                      beta_h = 1/(exp((30 - v)/10) + 1)
# m rates are multiplied by q10_m^((T - T_ref)/10); h rates by q10_h^((T - T_ref)/10)/divisor.
# I_Na = gbar_Na m^3 h (V - V_Na); I_peak is the inward peak as a positive number.
import math


def _lin(x):
    return 1 - x / 2 if abs(x) < 1e-9 else x / math.expm1(x)


def _gates(v, phi_m, phi_h):
    am, bm = phi_m * _lin((25 - v) / 10), phi_m * 4 * math.exp(-v / 18)
    ah, bh = phi_h * 0.07 * math.exp(-v / 20), phi_h / (math.exp((30 - v) / 10) + 1)
    return am / (am + bm), 1 / (am + bm), ah / (ah + bh), 1 / (ah + bh)


def run(inputs, settings):
    from scipy.optimize import minimize_scalar

    p = inputs
    x = (p["T"] - p["T_ref"]) / 10
    phi_m, phi_h = p["q10_m"] ** x, p["q10_h"] ** x / p["divisor"]
    m, _, h, _ = _gates(p["E_hold"] - p["E0"], phi_m, phi_h)
    for V, t in ((p["V_cond"], p["dt_cond"]), (p["E_hold"], p["gap"])):
        mi, tm, hi, th = _gates(V - p["E0"], phi_m, phi_h)
        m, h = mi + (m - mi) * math.exp(-t / tm), hi + (h - hi) * math.exp(-t / th)
    mi, tm, hi, th = _gates(p["V_test"] - p["E0"], phi_m, phi_h)

    def current(t):
        return (p["gbar_Na"] * (mi + (m - mi) * math.exp(-t / tm)) ** 3
                * (hi + (h - hi) * math.exp(-t / th)) * (p["V_test"] - p["V_Na"]))  # mS/cm2 * mV = uA/cm2

    n, span = int(settings["n_scan"]), float(settings["t_scan"])
    k = min(range(n + 1), key=lambda i: current(i * span / n))
    r = minimize_scalar(current, bounds=(max(0.0, (k - 1) * span / n), (k + 1) * span / n), method="bounded",
                        options={"xatol": 1e-9})
    return {"I_peak": -float(r.fun), "t_peak": float(r.x)}
