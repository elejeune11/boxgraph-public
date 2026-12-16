# The HH ionic current after a voltage-clamp step from rest (V1 = 0) to V2 at t = 0, in HH's
# convention (V depolarization negative, inward current positive), mA/cm2. With V fixed the
# gating variables relax exponentially from their resting values: x(t) = x_inf + (x0 - x_inf)
# exp(-t phi (alpha + beta)), phi = 3**((T - 6.3)/10). The constants are those of
# ../hh_step_trace (HH 1952). The capacitive surge at t = 0 is not included (as in Fig. 11).
import importlib.util
import math
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hh_core", os.path.join(_here, "..", "hh_step_trace", "model.py"))
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    V = inputs["V2"]
    phi = 3.0 ** ((inputs["T"] - 6.3) / 10.0)
    _, m0, h0, n0 = hh.resting_state()
    am, bm, ah, bh, an, bn = hh.rates(V)
    ts = list(inputs["grid"]["x"])
    out = []
    for t in ts:
        t = max(t, 0.0)
        m = am / (am + bm) + (m0 - am / (am + bm)) * math.exp(-t * phi * (am + bm))
        h = ah / (ah + bh) + (h0 - ah / (ah + bh)) * math.exp(-t * phi * (ah + bh))
        n = an / (an + bn) + (n0 - an / (an + bn)) * math.exp(-t * phi * (an + bn))
        i_ion = hh.G_NA * m ** 3 * h * (V - hh.V_NA) + hh.G_K * n ** 4 * (V - hh.V_K) + hh.G_L * (V - hh.V_L)
        out.append(i_ion / 1000.0)
    return {"I": {"x": ts, "y": out}}
