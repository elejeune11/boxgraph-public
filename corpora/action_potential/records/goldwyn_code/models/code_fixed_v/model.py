# Adapter (our code) that runs the released Neuron.solveStochasticModel (StochasticHH_ObjectOriented.py, read
# from $BOXGRAPH_SOURCE by the loader of ../code_isi) on a prescribed voltage trajectory, as Fig. 1 of
# goldwyn2011 does with the Markov chain's voltage trace.
#
# The released class has no voltage-clamp mode: its voltage always follows
#   V += dt*(-gNa*NaFraction*(V - ENa) - gK*KFraction*(V - EK) - gL*(V - EL) + I)/C   (lines 284-285).
# The adapter sets the module's gNa, gK and gL to 0 for the call (restored after) and gives an input current
# I[i-1] = C*(V*(t_i) - V*(t_{i-1}))/dt, so that the code's own voltage steps onto the prescribed V* at every
# sample; everything else (the subunit, conductance-noise and Markov chain updates, the bounds on the open
# fractions) is the code's, unchanged. V* is the curve given (linear interpolation between its points), held
# at its first value for t_burn ms before it starts; the code's own first sample is always V = 0 (line 112).
#
# n_trials independent membranes (numpy's global generator, which the code uses, seeded once with `seed`)
# give, at each time in `at` (on the curve's time axis), the mean and the variance (ddof 1) across trials of
# the code's NaFractionArray and KFractionArray (the open fractions after the code's bounds to [0, 1], lines
# 280-281). The *_unbounded outputs are the variance before those bounds: for the conductance noise models
# (VClamp, FoxLuSystemSize) the deterministic part m^3 h (n^4) is the same in every trial, so it is the
# variance of the code's NaFluctuationArray (KFluctuationArray); for the other models the fractions are
# m^3 h and n^4 of bounded subunits and the code's bounds do nothing, so it is the same as the bounded one.
# Each variance carries its sampling standard error var*sqrt(2/(n-1)) as the curve's spread.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("code_isi_adapter", Path(__file__).resolve().parent.parent / "code_isi" / "model.py")
_isi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_isi)

CONDUCTANCE_NOISE = ("VClamp", "FoxLuSystemSize")


def run(inputs, settings):
    s = settings
    mod = _isi.load(tuple(s.get("fixes", ())))
    dt = float(s["dt"])
    t_burn = float(s["t_burn"])
    at = [float(a) for a in s["at"]]
    n = int(s["n_trials"])
    nm = s["noise_model"]
    x = np.asarray(inputs["V"]["x"], float)
    y = np.asarray(inputs["V"]["y"], float)
    order = np.argsort(x)
    x, y = x[order], y[order]
    t0 = x[0] - t_burn                                   # curve time of the code's first sample
    nt = int(round((max(at) - t0) / dt)) + 1
    t_code = np.arange(nt) * dt                          # the code's timeArray, from 0
    target = np.interp(t0 + t_code, x, y)                # held at y[0] before x[0]
    target[0] = 0.0                                      # the code starts at V = 0 whatever is given
    current = np.zeros(nt)
    current[:-1] = mod.C * np.diff(target) / dt          # I[i-1] steps V from target[i-1] onto target[i]
    idx = [int(round((a - t0) / dt)) for a in at]
    na = np.empty((n, len(at)))
    k = np.empty((n, len(at)))
    na_f = np.empty((n, len(at)))
    k_f = np.empty((n, len(at)))
    saved = (mod.gNa, mod.gK, mod.gL)
    np.random.seed(int(s["seed"]))
    try:
        mod.gNa, mod.gK, mod.gL = 0, 0, 0
        for j in range(n):
            neuron = mod.Neuron(timeArray=t_code, inputCurrent=current, area=float(inputs["area"]),
                                noiseSTD=0, noiseModel=nm)
            neuron.solveStochasticModel()
            na[j] = neuron.NaFractionArray[idx]
            k[j] = neuron.KFractionArray[idx]
            na_f[j] = neuron.NaFluctuationArray[idx]
            k_f[j] = neuron.KFluctuationArray[idx]
    finally:
        mod.gNa, mod.gK, mod.gL = saved

    def curve(vals, var=True):
        if not var:
            return {"x": at, "y": [float(v) for v in vals.mean(axis=0)]}
        if n < 2:  # one trial (the noise-free model): no spread across trials
            return {"x": at, "y": [0.0] * len(at)}
        v = vals.var(axis=0, ddof=1)
        return {"x": at, "y": [float(u) for u in v], "spread": [float(u * np.sqrt(2.0 / (n - 1))) for u in v]}

    out = {"mean_na": curve(na, False), "mean_k": curve(k, False), "var_na": curve(na), "var_k": curve(k)}
    if nm in CONDUCTANCE_NOISE:
        out["var_na_unbounded"], out["var_k_unbounded"] = curve(na_f), curve(k_f)
    else:
        out["var_na_unbounded"], out["var_k_unbounded"] = out["var_na"], out["var_k"]
    return out
