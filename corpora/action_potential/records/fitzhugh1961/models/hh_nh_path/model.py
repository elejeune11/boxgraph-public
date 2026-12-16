# The path of an HH action potential in the (n, h) plane (Fig. 6, left), as the figure reading
# takes it: a narrow loop whose outgoing and returning branches lie close together, read as one
# band. The HH equations are those of ../hh_step_trace (HH 1952 constants and convention); the
# action potential follows an instantaneous shock displacing V from rest by V0 (m, h, n at rest),
# with no applied current afterwards, followed for t_max ms (as in ../hh_hn_line).
# Returns the centre of the band at n: the midpoint of the lowest and highest h among all the
# points where the path crosses that n.
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    s0 = hh.resting_state()
    s0[0] = inputs["V0"]
    t_eval = np.arange(0.0, settings["t_max"], settings["max_step"])
    sol = hh.simulate(s0, 0.0, inputs["T"], settings["t_max"], settings["max_step"], t_eval=t_eval)
    if sol.y[0].min() > -60.0:
        raise ValueError("the shock gives no action potential")
    h, n = sol.y[2], sol.y[3]
    nv = inputs["n"]
    hs = []
    for i in range(len(n) - 1):
        if (n[i] - nv) * (n[i + 1] - nv) <= 0 and n[i] != n[i + 1]:
            f = (nv - n[i]) / (n[i + 1] - n[i])
            hs.append(h[i] + f * (h[i + 1] - h[i]))
    if not hs:
        raise ValueError(f"the path does not reach n = {nv}")
    return {"h": float((min(hs) + max(hs)) / 2.0)}
