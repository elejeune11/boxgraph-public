# The path of an HH action potential in the (n, h) plane against the line h + n = k (Fig. 6,
# left): the largest distance, measured in h + n, of the path from the line. The HH equations are
# those of ../hh_step_trace (HH 1952 constants, HH sign convention). The action potential follows
# an instantaneous shock that displaces V from rest by V0 (m, h, n at rest), with no applied
# current afterwards; the path is followed for t_max ms.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    s0 = hh.resting_state()
    s0[0] = inputs["V0"]
    sol = hh.simulate(s0, 0.0, inputs["T"], settings["t_max"], settings["max_step"])
    if sol.y[0].min() > -60.0:
        raise ValueError("the shock gives no action potential")
    hn = sol.y[2] + sol.y[3]
    return {"dev": float(abs(hn - inputs["k"]).max())}
