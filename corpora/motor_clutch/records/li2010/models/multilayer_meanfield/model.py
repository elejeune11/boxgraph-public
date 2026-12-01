# Reader's stand-in for the N-layer simulation (p. 8-9): equal sharing of v0 among the N-1 interfaces while
# the two-layer stress-speed curve still rises at v0/(N-1); otherwise one interface slips at the full v0.
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "li2010_traction_twopath", os.path.join(_HERE, "..", "traction_twopath", "model.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


def run(inputs, settings):
    i = dict(inputs)
    v0, N, ratio = i.pop("v0"), int(round(i.pop("N"))), i.pop("ratio")
    sim = {"dx": settings["dx"], "x_max": settings["x_max"]}
    v = v0 / (N - 1)
    h = settings["slope_step"]
    up = T.run({**i, "v0": v * (1 + h)}, sim)["F"]
    dn = T.run({**i, "v0": v * (1 - h)}, sim)["F"]
    if N == 2 or up >= dn:
        F = T.run({**i, "v0": v}, sim)["F"]
    else:
        F = T.run({**i, "v0": v0}, sim)["F"]
    return {"F": F / (1.0 + ratio)}
