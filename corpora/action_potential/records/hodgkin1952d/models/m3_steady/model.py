# m_oo^3 at a steady potential V (mV, displacement from rest, depolarization negative): m_oo of hh_rates, cubed (eqn. 14).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "hodgkin1952d_hh_rates", Path(__file__).parent.parent / "hh_rates" / "model.py")
_rates = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rates)


def run(inputs, settings):
    return {"m3_inf": _rates.run({"V": inputs["V"]}, {})["m_inf"] ** 3}
