# The paper's population of model neurons (p. 1-2): maximal conductances drawn independently from
# uniform distributions over 0..g_hi for gNa, gKd, gCa (fast component), gA and gKCa, gLeak fixed;
# each model neuron simulated and classified (stg_liu_burster); the one-spike bursters collected.
#
# Outputs, from the n_samples neurons of one call (the paper simulated N_models = 2000; one call here
# is n_samples, a setting chosen to keep a call near a minute, and the build repeats it over seeds):
#   n_one_spike   the expected number of one-spike bursters among N_models neurons,
#                 N_models * (one-spike bursters / n_samples);
#   mean_* / sd_* the mean and the sample SD (n - 1) of each maximal conductance over the one-spike
#                 bursters of the call (None with fewer than two).
# Draw order (the reader's): for each neuron, gNa, gKd, gCa, gA, gKCa from random.Random(seed).
import importlib.util
import math
import os
import random

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_stg_liu_core", os.path.join(_here, "..", "stg_liu_burster", "model.py"))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)

KEYS = ["gNa", "gKd", "gCaT", "gA", "gKCa"]
HI = {"gNa": "gNa_hi", "gKd": "gKd_hi", "gCaT": "gCa_hi", "gA": "gA_hi", "gKCa": "gKCa_hi"}
OUT = {"gNa": "Na", "gKd": "Kd", "gCaT": "Ca", "gA": "A", "gKCa": "KCa"}


def _stats(rows):
    out = {}
    for k in KEYS:
        xs = [r[k] for r in rows]
        if len(xs) < 2:
            out["mean_" + OUT[k]] = None
            out["sd_" + OUT[k]] = None
            continue
        m = sum(xs) / len(xs)
        out["mean_" + OUT[k]] = m
        out["sd_" + OUT[k]] = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    return out


def run(inputs, settings):
    rng = random.Random(int(settings.get("seed", 1)))
    n = int(settings.get("n_samples", 60))
    fixed = {k: v for k, v in inputs.items() if k not in HI.values() and k != "N_models"}
    ones = []
    for _ in range(n):
        g = {k: rng.uniform(0.0, inputs[HI[k]]) for k in KEYS}
        ts, vs = N.simulate({**fixed, **g}, settings)
        label, _, _ = N.classify(ts, vs, settings, inputs["area_limit"])
        if label == "one-spike burster":
            ones.append(g)
    out = {"n_one_spike": inputs["N_models"] * len(ones) / n}
    out.update(_stats(ones))
    return out
