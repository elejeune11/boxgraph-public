# Extended 9-state model of Table 3, put through a two-pulse experiment: the quantity a two-pulse
# measurement of recovery from inactivation gives. ext_recovery (the paper's own Fig. 11 calculation)
# fits the decline of Itot = I4 + I5 + I instead; this model shows what the same scheme gives for the
# current in a second pulse.
#   1. equilibrium at the holding potential V_hold;
#   2. an inactivating pulse P1 of t_pulse at V_pulse;
#   3. a recovery interval of length ti at the recovery potential V;
#   4. a test pulse P2 to V_test, during which the open probability O(t) reaches a peak.
# The peak of O in P2 is found for a series of intervals ti. It rises towards the peak after an infinite
# interval (equilibrium at V before P2). The time constant of that rise is fitted as a single exponential
# to ln of the unrecovered fraction, over the same span of the normalised curve as ext_recovery fits Itot
# (settings y_hi, y_lo). The unrecovered fraction is taken relative to the lowest point of the curve, and
# the fit uses the points after it: after a short P1 the peak in P2 first falls (channels still open or
# activated at the end of P1 deactivate) before it recovers.
# The rates are those of Table 3, built by ext_recovery's own generator. The model is put at a
# temperature T other than the T_ref the rates were fitted at by multiplying every rate by
# Q10 ** ((T - T_ref) / 10), the factor with which the paper relates 8 degC recovery data to its 5 degC
# model (Fig. 11 legend); at T = T_ref the factor is 1 and the rates are Table 3's. RT_F is used as given.
# Rates in 1/s, potentials in mV, temperatures in degC, times in ms at the ports.
import importlib.util
import os

import numpy as np
from scipy.linalg import expm

_spec = importlib.util.spec_from_file_location(
    "vandenberg1991_ext_recovery_model",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ext_recovery", "model.py"))
_ext = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ext)

O = _ext.STATES.index("O")


def _scaled(inputs):
    k = inputs["Q10"] ** ((inputs["T"] - inputs["T_ref"]) / 10.0)
    inp = dict(inputs)
    for r in _ext.RATES:
        inp["A_" + r] = inputs["A_" + r] * k
    return inp


def recovery_curve(inputs, settings):
    """(intervals in s, peak O in P2 after each, peak O in P2 after an infinite interval)."""
    inp = _scaled(inputs)
    p0 = _ext.equilibrium(inp, inp["V_hold"])
    p1 = p0 @ expm(_ext.generator(inp, inp["V_pulse"]) * inp["t_pulse"] * 1e-3)
    # the open probability at each time of the test pulse, from each state at its start
    n_test = int(round(settings["t_test"] / settings["dt_test"]))
    step_test = expm(_ext.generator(inp, inp["V_test"]) * settings["dt_test"] * 1e-3)
    W = np.empty((9, n_test + 1))
    M = np.eye(9)
    for j in range(n_test + 1):
        W[:, j] = M[:, O]
        M = M @ step_test
    peak_inf = float((_ext.equilibrium(inp, inp["V"]) @ W).max())
    dt = settings["dt"] * 1e-3
    step = expm(_ext.generator(inp, inp["V"]) * dt)
    p = p1.copy()
    ts, rs = [0.0], [float((p @ W).max())]
    r_min = rs[0]
    while ts[-1] < settings["t_max"] * 1e-3:
        p = p @ step
        ts.append(ts[-1] + dt)
        rs.append(float((p @ W).max()))
        r_min = min(r_min, rs[-1])
        # stop once the curve is past its lowest point and has recovered to within y_lo of the full peak
        if rs[-1] > r_min and peak_inf - rs[-1] <= settings["y_lo"] * (peak_inf - r_min):
            break
    return np.array(ts), np.array(rs), peak_inf


def run(inputs, settings):
    ts, rs, peak_inf = recovery_curve(inputs, settings)
    k = int(np.argmin(rs))
    span = peak_inf - rs[k]
    if not span > 0:
        return {"tau": None}  # the peak in P2 does not recover towards a higher level: nothing to fit
    ys = (peak_inf - rs) / span
    sel = (np.arange(len(ts)) >= k) & (ys <= settings["y_hi"]) & (ys >= settings["y_lo"])
    if sel.sum() < 3:
        return {"tau": None}
    slope = np.polyfit(ts[sel], np.log(ys[sel]), 1)[0]
    return {"tau": -1e3 / slope}
