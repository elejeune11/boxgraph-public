# The paper's test of the 1 SD ellipse (p. 2): model neurons "constructed from randomly sampled
# points within the 1 SD ellipse defined by the covariances of the sampled one-spike bursters";
# the percentage of them that are one-spike bursters (stg_liu_burster's classification).
#
# The paper prints the means and SDs of the five maximal conductances but not their covariances
# or how points were drawn within the ellipse. The reader's reconstruction:
#   - no correlation between conductances (the ellipse's axes are the printed SDs);
#   - points uniform inside the 5-dimensional ellipsoid sum_k ((g_k - mean_k) / sd_k)^2 <= 1
#     (a direction uniform on the sphere, a radius u^(1/5));
#   - a conductance below zero is set to zero (`negative: clip`) or the point is drawn again
#     (`negative: redraw`); gKd can fall below zero (38.0 - 50.6).
import importlib.util
import math
import os
import random

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_stg_liu_core", os.path.join(_here, "..", "stg_liu_burster", "model.py"))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)

KEYS = ["gNa", "gKd", "gCaT", "gA", "gKCa"]
NAMES = {"gNa": "Na", "gKd": "Kd", "gCaT": "Ca", "gA": "A", "gKCa": "KCa"}


def _point(rng, mean, sd):
    z = [rng.gauss(0.0, 1.0) for _ in KEYS]
    norm = math.sqrt(sum(x * x for x in z))
    r = rng.random() ** (1.0 / len(KEYS))
    return {k: mean[k] + sd[k] * r * x / norm for k, x in zip(KEYS, z)}


def run(inputs, settings):
    rng = random.Random(int(settings.get("seed", 1)))
    n = int(settings.get("n_samples", 60))
    negative = settings.get("negative", "clip")
    mean = {k: inputs["mean_" + NAMES[k]] for k in KEYS}
    sd = {k: inputs["sd_" + NAMES[k]] for k in KEYS}
    skip = set("mean_" + v for v in NAMES.values()) | set("sd_" + v for v in NAMES.values())
    fixed = {k: v for k, v in inputs.items() if k not in skip}
    hits = 0
    for _ in range(n):
        g = _point(rng, mean, sd)
        while negative == "redraw" and min(g.values()) < 0:
            g = _point(rng, mean, sd)
        g = {k: max(0.0, v) for k, v in g.items()}
        ts, vs = N.simulate({**fixed, **g}, settings)
        label, _, _ = N.classify(ts, vs, settings, inputs["area_limit"])
        hits += label == "one-spike burster"
    return {"percent_one_spike": 100.0 * hits / n}
