# The nullclines of the (V, m) reduced system of FitzHugh (T&P, 1960), drawn in Fig. 6 (right):
# the HH equations of ../hh_step_trace (HH 1952 constants and sign convention: V the displacement
# from rest in mV, depolarization negative) with h and n held at their resting values.
#   which = "m": dm/dt = 0, m = alpha_m / (alpha_m + beta_m) (independent of temperature);
#   which = "V": dV/dt = 0 with I = 0, the m that makes the ionic current vanish,
#                m^3 = -(g_K n^4 (V - V_K) + g_L (V - V_L)) / (g_Na h (V - V_Na)).
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    V = inputs["V"]
    if settings["which"] == "m":
        am, bm, _, _, _, _ = hh.rates(V)
        return {"m": am / (am + bm)}
    if settings["which"] == "V":
        _, _, h, n = hh.resting_state()
        num = -(hh.G_K * n ** 4 * (V - hh.V_K) + hh.G_L * (V - hh.V_L))
        m3 = num / (hh.G_NA * h * (V - hh.V_NA))
        if m3 < 0:
            raise ValueError(f"no V nullcline with m >= 0 at V = {V}")
        return {"m": m3 ** (1.0 / 3.0)}
    raise ValueError(settings["which"])
