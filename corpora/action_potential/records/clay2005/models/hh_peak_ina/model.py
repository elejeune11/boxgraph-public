# The peak of I_Na = gNa' m^3 h (V - E_Na) (Eq. 5) in a voltage step from the steady state at Vh; m and h in closed form.
# The inward amplitude is given as a positive number in mA/cm^2, as the paper prints it.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


def run(inputs, settings):
    na = M.NaHH(inputs)
    V = inputs["V"]
    am, bm, ah, bh = na.rates(V)
    m0, h0 = na.steady(inputs["Vh"])
    m1, h1 = na.steady(V)
    f = lambda t: na.current(V, [m1 + (m0 - m1) * M.math.exp(-(am + bm) * t), h1 + (h0 - h1) * M.math.exp(-(ah + bh) * t)])
    n = int(round(settings["T"] / settings["dt"]))
    return {"Ipeak": -1e-3 * min(f(i * settings["dt"]) for i in range(n + 1))}
