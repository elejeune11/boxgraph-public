"""Adapter: the released V1 simulator (class EphysModel_Gouwens of code/simulator.py, 1 s current step
of amplitude theta[13]) and its 23 summary statistics, run from the code in BOXGRAPH_SOURCE. It uses the
same execution core as hh_mop_released (hh_core.py there)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "hh_mop_released"))
import hh_core  # noqa: E402

THETA = ["C", "Rinput", "tau", "gNat", "gNa", "gKd", "gM", "gKv31", "gL", "Eleak", "tau_max", "VT", "rSS", "I"]


def run(inputs, settings):
    return hh_core.run_model("EphysModel_Gouwens", inputs, settings, THETA)
