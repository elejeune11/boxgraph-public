"""The period of the Eq. S7 limit cycle (oscillation_period_s7) as a function of v_p bar instead of r_p:
r_p is the root of r_p log r_p = v_p bar."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "sens2020_oscillation_period_s7",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "oscillation_period_s7", "model.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)


def run(inputs, settings):
    vp = inputs["vpbar"]
    return _m.period(inputs["ron"], inputs["a1bar"], inputs["ksbar"], vp, _m.rp_of(vp), settings)
