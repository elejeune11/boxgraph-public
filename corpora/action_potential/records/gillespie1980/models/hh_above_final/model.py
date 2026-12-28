# Two peaks of hh_two_pulse, after conditioning pulses of dt_cond and dt_final: their difference is the ordinate of Fig. 3.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hh_two_pulse", "model.py")
_s = importlib.util.spec_from_file_location("gillespie_hh_two_pulse", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "dt_final"}
    final = _base.run({**p, "dt_cond": inputs["dt_final"]}, settings)["I_peak"]
    return {"D": _base.run(p, settings)["I_peak"] - final}
