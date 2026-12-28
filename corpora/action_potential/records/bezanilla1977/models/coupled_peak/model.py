# Peak and late level of the open fraction (x1 + h2) of the coupled model.
import importlib.util
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_channel", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_channel", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    _, x = _base.course(inputs, settings["t_end"], settings["dt"])
    is_open = x[:, 3] + x[:, 5]
    peak = float(is_open.max())
    # with inactivation removed the activation chain settles at its equilibrium: x1 = a^3 / (a^3 + a^2 b + a b^2 + b^3)
    a, b = inputs["a"], inputs["b"]
    final = a ** 3 / (a ** 3 + a ** 2 * b + a * b ** 2 + b ** 3)
    return {"open_peak": peak, "ratio": peak / final, "steady_ratio": float(is_open[-1]) / peak, "h2_end": float(x[-1, 5])}
