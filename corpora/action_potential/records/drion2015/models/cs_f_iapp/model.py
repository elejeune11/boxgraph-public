# Steady firing frequency of the Connor-Stevens model with ICa at one constant applied current, from the
# FI protocol of the Methods (start at V0, all gates at steady state). The simulation is cs_fi's.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("drion2015_cs_fi_for_f", Path(__file__).parent.parent / "cs_fi" / "model.py")
_fi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fi)


def run(inputs, settings):
    return {"f": _fi.freq_at(inputs, inputs["Iapp"], settings)}
