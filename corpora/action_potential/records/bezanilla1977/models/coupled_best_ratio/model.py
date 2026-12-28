# Which kappa/lambda gives 1 - x1z closest (root mean square) to h_inf over a range of potentials.
import importlib.util
import math
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "coupled_steady_state", "model.py")
_s = importlib.util.spec_from_file_location("bezanilla_coupled_steady_state", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)

_SHARED = ("V_rest", "am_coef", "am_offset", "am_scale", "bm_coef", "bm_scale")


def h_inf(inputs, V):
    dep = V - inputs["V_rest"]  # depolarization from rest, positive
    ah = inputs["ah_coef"] * math.exp(-dep / inputs["ah_scale"])
    bh = inputs["bh_max"] / (math.exp((inputs["bh_offset"] - dep) / inputs["bh_scale"]) + 1.0)
    return ah / (ah + bh)


def rms(inputs, settings, K):
    n = int(round((settings["V_to"] - settings["V_from"]) / settings["V_step"]))
    total = 0.0
    for i in range(n + 1):
        V = settings["V_from"] + i * settings["V_step"]
        point = {k: inputs[k] for k in _SHARED}
        point.update(V=V, K=K)
        total += (_base.run(point, {})["not_inactivated"] - h_inf(inputs, V)) ** 2
    return math.sqrt(total / (n + 1))


def run(inputs, settings):
    best = min((inputs[k] for k in ("K1", "K2", "K3")), key=lambda K: rms(inputs, settings, K))
    return {"best": str(int(round(best)))}
