# The steady-state (I, V) characteristics of the HH equations (Fig. 11, below left), in HH's
# convention: V the displacement from rest in mV (depolarization negative), I the membrane
# current density that holds V steady (inward current positive, so that a constant applied
# current I keeps the membrane at V). The HH equations and constants are those of
# ../hh_step_trace (HH 1952). The steady state does not depend on temperature.
# settings["system"]: "complete" sets m, h, n to their steady values at V; "reduced" (the (V, m)
# system of T&P) sets m to its steady value at V and keeps h and n at rest.
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    V = inputs["V"]
    am, bm, ah, bh, an, bn = hh.rates(V)
    m = am / (am + bm)
    if settings["system"] == "complete":
        h, n = ah / (ah + bh), an / (an + bn)
    elif settings["system"] == "reduced":
        _, _, h, n = hh.resting_state()
    else:
        raise ValueError(settings["system"])
    i_ion = hh.G_NA * m ** 3 * h * (V - hh.V_NA) + hh.G_K * n ** 4 * (V - hh.V_K) + hh.G_L * (V - hh.V_L)
    return {"I": i_ion / 1000.0}   # uA/cm2 -> mA/cm2
