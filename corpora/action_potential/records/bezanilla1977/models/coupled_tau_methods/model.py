# Time constants of inactivation of the coupled model by the paper's two methods, each a straight
# line through logarithms with every point weighted by the square of its value (reference 12's weights).
import importlib.util
import os

import numpy as np

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_channel", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_channel", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def _tau(t, y):
    keep = y > 0
    # polyfit multiplies residuals by w, so w = y weights the squared residual by y^2
    slope = np.polyfit(t[keep], np.log(y[keep]), 1, w=y[keep])[0]
    return float(-1.0 / slope) if slope < 0 else None


def run(inputs, settings):
    t, x = _base.course(inputs, settings["t_end"], settings["dt"])
    x1 = x[:, 3]
    i = int(x1.argmax())
    tau_h = _tau(t[i:], x1[i:]) if i < len(t) - 2 else None
    j = i if settings["skip_lag"] else 0  # first pulses shorter than the time to peak left out, or kept
    tau_c = _tau(t[j:], x[j:, :4].sum(axis=1))
    if tau_h is None or tau_c is None:
        return {"tau_h": tau_h, "tau_c": tau_c, "agree": None}
    same = abs(tau_h - tau_c) <= settings["tolerance"] * max(tau_h, tau_c)
    return {"tau_h": tau_h, "tau_c": tau_c, "agree": "same" if same else "different"}
