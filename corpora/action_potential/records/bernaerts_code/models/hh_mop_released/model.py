"""Adapter: the released MOp simulator (class EphysModel of code/simulator.py) and its 23 summary
statistics, run from the code in BOXGRAPH_SOURCE for one parameter vector theta (13 parameters).
See hh_core.py for how the Brian2 model is executed without Brian2."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hh_core  # noqa: E402

THETA = ["C", "Rinput", "tau", "gNat", "gNa", "gKd", "gM", "gKv31", "gL", "Eleak", "tau_max", "VT", "rSS"]


def run(inputs, settings):
    return hh_core.run_model("EphysModel", inputs, settings, THETA)
