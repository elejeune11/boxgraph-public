# The HH equations of ../hh_step_trace (HH 1952 constants and convention) after an instantaneous
# shock that displaces V from rest by V0 (m, h, n at rest), with I = 0 afterwards, projected on
# FitzHugh's plane u = V - 36 m (mV), w = (n - h)/2 (Fig. 7 caption). Returns w where the path
# first crosses the asked u in the asked direction (upper: u increasing), within t_window ms.
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def first_crossing(u, w, uv, branch):
    want = 1.0 if branch == "upper" else -1.0
    for i in range(len(u) - 1):
        if (u[i] - uv) * (u[i + 1] - uv) <= 0 and u[i] != u[i + 1] and np.sign(u[i + 1] - u[i]) == want:
            f = (uv - u[i]) / (u[i + 1] - u[i])
            return float(w[i] + f * (w[i + 1] - w[i]))
    raise ValueError(f"the path does not cross u = {uv} on the {branch} branch")


def run(inputs, settings):
    s0 = hh.resting_state()
    s0[0] = inputs["V0"]
    t_end = float(settings["t_window"])
    t_eval = np.arange(0.0, t_end, min(settings["max_step"], 0.02))
    sol = hh.simulate(s0, 0.0, inputs["T"], t_end, settings["max_step"], t_eval=t_eval)
    V, m, h, n = sol.y
    return {"w": first_crossing(V - 36.0 * m, (n - h) / 2.0, inputs["u"], settings["branch"])}
