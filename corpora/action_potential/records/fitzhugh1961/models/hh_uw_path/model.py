# The HH equations of ../hh_step_trace (HH 1952 constants and convention), run from rest with a
# constant applied current I (uA/cm2) at temperature T, projected on FitzHugh's plane
# u = V - 36 m (mV), w = (n - h)/2 (Fig. 7 caption). Returns w where the path crosses the asked u
# in the asked direction:
#   part "cycle": on the limit cycle, between t_settle and t_settle + t_window (mean of crossings);
#   part "first": the first crossing within t_window after the step (the first impulse from rest).
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    uv = inputs["u"]
    t0 = float(settings["t_settle"]) if settings["part"] == "cycle" else 0.0
    t_end = t0 + float(settings["t_window"])
    t_eval = np.arange(t0, t_end, min(settings["max_step"], 0.02))
    sol = hh.simulate(hh.resting_state(), inputs["I"], inputs["T"], t_end, settings["max_step"], t_eval=t_eval)
    V, m, h, n = sol.y
    u = V - 36.0 * m
    w = (n - h) / 2.0
    want = 1.0 if settings["branch"] == "upper" else -1.0
    ws = []
    for i in range(len(u) - 1):
        if (u[i] - uv) * (u[i + 1] - uv) <= 0 and u[i] != u[i + 1] and np.sign(u[i + 1] - u[i]) == want:
            f = (uv - u[i]) / (u[i + 1] - u[i])
            ws.append(w[i] + f * (w[i + 1] - w[i]))
            if settings["part"] == "first":
                break
    if not ws:
        raise ValueError(f"the path does not cross u = {uv} on the {settings['branch']} branch")
    return {"w": float(np.mean(ws))}
