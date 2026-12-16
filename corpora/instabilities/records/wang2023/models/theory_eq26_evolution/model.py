# The same time-discretized Eq. (26) as theory_eq26, read at a time t:
#   p(t) from Eq. (26); lambda(t) = 2 pi (2B (t - t_c) / int_{t_c}^t p dtau)^(1/2) (Eq. 22),
# with t_c the time of the maximum of p (Eq. 28). lambda is None before t_c.
import importlib.util
import math
from pathlib import Path


def _theory():
    path = Path(__file__).resolve().parent.parent / "theory_eq26" / "model.py"
    spec = importlib.util.spec_from_file_location("wang2023_theory_eq26", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(inputs, settings):
    th = _theory()
    h, nu, K, eta, V, w0, t = (inputs[k] for k in ("h", "nu", "K", "eta", "V", "w0", "t"))
    dt = settings.get("dt_rel", 1e-3) * th.time_scale(h, nu, eta, V)
    ts, ps, Ps = th.solve_force(h, nu, K, eta, V, w0, t, dt)
    p_t = ps[-1]
    tc, pc, i = th.critical(ts, ps)
    lam = None
    if i < len(ps) - 3 and t > tc:
        B = th.bending(h, nu)
        # int_{t_c}^t p: trapezoid from the grid point i, corrected by the part between t_c and t_i
        integral = Ps[-1] - Ps[i] + (ts[i] - tc) * pc
        lam = 2.0 * math.pi * math.sqrt(2.0 * B * (t - tc) / integral)
    return {"p": p_t, "lam": lam}
