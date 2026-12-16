# Rheobase of the HH equations for a constant current step from rest (Fig. 8, "HH (u, w) plane
# near rheobase. Compare with Fig. 3"): the step I, applied at t = 0 to the resting system, just
# large enough in magnitude to give an impulse. HH sign convention (cathodal current negative,
# depolarization negative). The HH equations are those of ../hh_step_trace. An impulse is a
# depolarization past V_excited; the threshold is a sharp quasi-threshold, so the value hardly
# depends on V_excited. The step is found by bisection between I_lo (impulse) and I_hi (none).
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def fires(current, temp, settings):
    sol = hh.simulate(hh.resting_state(), current, temp, settings["t_max"], settings["max_step"])
    return float(sol.y[0].min()) < settings["V_excited"]


def run(inputs, settings):
    temp = inputs["T"]
    lo, hi = settings["I_lo"], settings["I_hi"]
    if not fires(lo, temp, settings) or fires(hi, temp, settings):
        raise ValueError("the bisection bracket does not contain the rheobase")
    while hi - lo > settings["tol"]:
        mid = 0.5 * (lo + hi)
        if fires(mid, temp, settings):
            lo = mid
        else:
            hi = mid
    return {"I_rh": 0.5 * (lo + hi)}
