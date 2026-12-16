# The five-branch membrane of five_branch, run once from rest under a constant current switched on at
# t = 0, returning V at the times of a printed trajectory (Figs. 7, 9, 11). As five_branch: Heun
# (second-order modified Euler) at dt = 25 us, gates at steady state at the rest found by five_branch.rest;
# tau_B is multiplied by tB_factor (Fig. 11B multiplies it by three).
# Units: mV, ms, uF/cm^2, mmho/cm^2 (= mS/cm^2), uA/cm^2.
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_fb = _load("five_branch")
_hh = _load("hh_gates_shifted")
_ia = _load("ia_gates")


def _derivs(y, p, I, tB):
    V, m, h, n, A, B = y
    g = _hh.gates(V, p["MSHFT"], p["HSHFT"], p["NSHFT"], p["phi"], p["tn_factor"])
    a = _ia.ia(V, tB)
    Iion = (p["gL"] * (V - p["EL"]) + p["gNa"] * m ** 3 * h * (V - p["ENa"])
            + p["gK"] * n ** 4 * (V - p["EK"]) + p["gA"] * A ** 3 * B * (V - p["EA"]))
    return ((I - Iion) / p["C"], (g["m_inf"] - m) / g["tau_m"], (g["h_inf"] - h) / g["tau_h"],
            (g["n_inf"] - n) / g["tau_n"], (a["A_inf"] - A) / a["tau_A"], (a["B_inf"] - B) / a["tau_B"])


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS}
    tB = inputs["tB_factor"]
    I = inputs["I"]
    dt = settings.get("dt", 0.025)
    times = sorted(inputs["Vref"]["x"])
    V0 = _fb.rest(p)  # the steady state does not depend on tau_B
    g, a = _fb.steady(V0, p)
    y = (V0, g["m_inf"], g["h_inf"], g["n_inf"], a["A_inf"], a["B_inf"])
    out, ti, k = {}, 0, 0
    while ti < len(times) and times[ti] <= 0.0:
        out[times[ti]] = V0
        ti += 1
    while ti < len(times):
        t = k * dt
        k1 = _derivs(y, p, I, tB)
        yp = tuple(yi + dt * di for yi, di in zip(y, k1))
        k2 = _derivs(yp, p, I, tB)
        yn = tuple(yi + 0.5 * dt * (d1 + d2) for yi, d1, d2 in zip(y, k1, k2))
        while ti < len(times) and times[ti] <= t + dt + 1e-12:
            tt = times[ti]
            out[tt] = y[0] + (yn[0] - y[0]) * (tt - t) / dt
            ti += 1
        y = yn
        k += 1
    xs = list(inputs["Vref"]["x"])
    return {"V": {"x": xs, "y": [out[x] for x in xs]}}
