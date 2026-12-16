# The HH equations of ../hh_step_trace (HH 1952 constants and convention) from rest with a
# rectangular current pulse I (uA/cm2; positive = anodal, hyperpolarizing in HH's convention)
# lasting tp ms, then I = 0 (Fig. 9: "I = +5 uA/cm2 rectangular pulse (broken path), I = 0
# otherwise"). The path after the end of the pulse is projected on u = V - 36 m (mV),
# w = (n - h)/2, and w is returned where it first crosses the asked u in the asked direction
# within t_window ms after the pulse (the crossing logic of ../hh_uw_shock_path).
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)
_spec2 = importlib.util.spec_from_file_location("shock", os.path.join(_here, "..", "hh_uw_shock_path", "model.py"))
shock = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(shock)


def run(inputs, settings):
    tp = float(inputs["tp"])
    s = hh.resting_state()
    if tp > 0:
        sol = hh.simulate(s, inputs["I"], inputs["T"], tp, settings["max_step"])
        s = list(sol.y[:, -1])
    t_end = float(settings["t_window"])
    t_eval = np.arange(0.0, t_end, min(settings["max_step"], 0.02))
    sol = hh.simulate(s, 0.0, inputs["T"], t_end, settings["max_step"], t_eval=t_eval)
    V, m, h, n = sol.y
    return {"w": shock.first_crossing(V - 36.0 * m, (n - h) / 2.0, inputs["u"], settings["branch"])}
