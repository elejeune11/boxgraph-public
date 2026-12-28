# Largest value of m^3 h during a step, searched on a grid of the closed form.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hh_m3h", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_hh_m3h", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    dt = settings["dt"]
    n = int(round(settings["t_end"] / dt))
    return {"open_peak": max(_base.open_fraction(inputs, i * dt) for i in range(n + 1))}
