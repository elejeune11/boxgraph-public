# Time course of the 'membrane' action potential of Hodgkin & Huxley (1952d): eqn. (26) with I = 0
# after a short shock leaving V = -dep0 with n, m, h at their resting values (p. 522), integrated as
# in hh_membrane (whose rate functions and integrator are loaded), and read at time t (msec).
# Outputs at t: the depolarization -V (plotted upwards in the paper's figures, p. 525), the total
# conductance g_Na + g_K + g_l (Fig. 16A), g_K = gbar_K n^4 and h (Fig. 19), and g_Na (Fig. 17).
import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def at_time(p, settings, t):
    s = dict(settings)
    dt = float(settings.get("dt", 0.01))
    # integrate to a whole number of steps (+1e-9) so that the output grid of hh_membrane never
    # passes the end of the integration by a rounding error
    s["t_max"] = max(1, math.ceil(float(t) / dt - 1e-9)) * dt + 1e-9
    tt, V, n, m, h, _ = hh.simulate(p, s)
    Vt, nt, mt, ht = (float(np.interp(t, tt, a)) for a in (V, n, m, h))
    gNa = p["gNa"] * mt ** 3 * ht
    gK = p["gK"] * nt ** 4
    return {"depol": -Vt, "g": gNa + gK + p["gl"], "gK": gK, "gNa": gNa, "h": ht}


def run(inputs, settings):
    p = dict(inputs)
    t = p.pop("t")
    p["V0"] = -p.pop("dep0")
    p["V_cond"] = 0.0
    return at_time(p, settings, t)
