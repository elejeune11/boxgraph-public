# The propagated action potential from eqn. (29) itself (p. 522), the partial differential equation
#   (a / 2 R2) d2V/dx2 = C_M dV/dt + gK n^4 (V - V_K) + gNa m^3 h (V - V_Na) + gl (V - V_l),
# with the subsidiary eqns. (7), (15), (16), solved on a finite fibre. The paper solves the same
# equation in the travelling-wave form (31); here it is integrated in time and space instead, so
# that the whole impulse including its falling and positive phases can be measured at one point.
# Numerical scheme (the reader's, not the paper's): Crank-Nicolson for the axial term, the ionic
# current taken explicitly, n, m, h advanced exactly over each step at fixed V (exponential
# integrator); sealed ends; the impulse is started by depolarizing the first 0.3 cm by 40 mV.
# Setting dx (cm); the time step is dt = dt_per_dx * dx (msec). The velocity is measured between
# x_rec and x_rec2 from the times -V crosses 50 mV; the impulse is measured at x_rec as in Tables 4
# and 5 (Table 5: integration begun when V = 0.1 mV, ended at the 3rd intersection with the base line
# after the spike).
import importlib.util
from pathlib import Path

import numpy as np
from scipy.linalg import solve_banded

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    p = dict(inputs)
    q = hh.phi(p)
    dx = float(settings.get("dx", 0.005))
    dt = float(settings.get("dt_per_dx", 0.5)) * dx
    L = float(settings.get("length", 6.0))
    tmax = float(settings.get("t_max", 20.0))
    xr, xr2 = float(settings.get("x_rec", 2.0)), float(settings.get("x_rec2", 4.0))
    a_cm = p["a"] * 1e-4                     # um -> cm
    D = 1000.0 * a_cm / (2 * p["R2"])        # S -> mS: (mS)(mV/cm2) = uA/cm2 after dividing by cm2
    N = int(round(L / dx)) + 1
    V = np.zeros(N)
    n0, m0, h0 = (float(x) for x in hh.steady(0.0))
    n, m, h = np.full(N, n0), np.full(N, m0), np.full(N, h0)
    V[: int(round(0.3 / dx))] = -40.0
    r = D * dt / (2 * p["CM"] * dx * dx)
    ab = np.zeros((3, N))
    ab[0, 1:] = -r
    ab[1, :] = 1 + 2 * r
    ab[2, :-1] = -r
    ab[1, 0] = ab[1, -1] = 1 + r
    i1, i2 = int(round(xr / dx)), int(round(xr2 / dx))
    nst = int(round(tmax / dt))
    rec = np.empty((5, nst + 1))
    rec2 = np.empty(nst + 1)
    rec[:, 0] = (V[i1], n[i1], m[i1], h[i1], 0.0)
    rec2[0] = V[i2]
    for k in range(1, nst + 1):
        an, bn, am, bm, ah, bh = hh.rates(V)
        for name, a_, b_ in (("n", an, bn), ("m", am, bm), ("h", ah, bh)):
            s = a_ + b_
            inf = a_ / s
            e = np.exp(-q * s * dt)
            if name == "n":
                n = inf + (n - inf) * e
            elif name == "m":
                m = inf + (m - inf) * e
            else:
                h = inf + (h - inf) * e
        INa, IK, Il = hh.currents(p, V, n, m, h)
        lap = np.empty(N)
        lap[1:-1] = V[2:] - 2 * V[1:-1] + V[:-2]
        lap[0] = V[1] - V[0]
        lap[-1] = V[-2] - V[-1]
        Vnew = solve_banded((1, 1), ab, V + r * lap - dt * (INa + IK + Il) / p["CM"])
        rec[:, k] = (Vnew[i1], n[i1], m[i1], h[i1], (Vnew[i1] - V[i1]) / dt)
        rec2[k] = Vnew[i2]
        V = Vnew
    t = np.arange(nst + 1) * dt

    def t50(y):
        j = int(np.where(-y > 50)[0][0])
        return float(np.interp(50, [-y[j - 1], -y[j]], [t[j - 1], t[j]]))

    theta = (xr2 - xr) / (t50(rec2) - t50(rec[0])) * 10.0   # cm/msec -> m/s
    out = hh.features(p, t, rec[0], rec[1], rec[2], rec[3], rec[4], "tenth_mV")
    out["theta"] = theta
    return out
