# Rheobase of GLIF1 from its own f-I sweep, row by row of a table of R, C, E_L, Theta_inf.
# Each step is simulated by glif1's own integrator (forward Euler at dt); the count of spikes at each current
# feeds the corpus's shared spikes.rheobase. Units: pA, Mohm, pF, mV, ms.
import importlib.util
from pathlib import Path

from spikes import rheobase


def _load(name):
    spec = importlib.util.spec_from_file_location(f"teeter2018_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_g1 = _load("glif1")


def _count(R, C, EL, th, I, s):
    p = {"I_e": I, "R": R, "C": C, "EL": EL, "theta_inf": th, "delta_t": float(s.get("delta_t", 2.0))}
    return int(_g1._simulate(p, {"dt": s.get("dt", 0.2), "t_max": s.get("t_max", 1000.0)}, 1)["n_spikes"])


def _rheo(R, C, EL, th, s):
    coarse = sorted(float(c) for c in s["coarse"])
    counts = [_count(R, C, EL, th, I, s) for I in coarse]
    currents = list(coarse)
    first = rheobase(coarse, counts)
    if first is None:
        return None
    k = coarse.index(first)
    lo = coarse[k - 1] if k else 0.0
    step = float(s.get("fine_step", 1.0))
    I = lo + step
    while I < first - 1e-9:
        currents.append(I)
        counts.append(_count(R, C, EL, th, I, s))
        I += step
    return rheobase(currents, counts)


def run(inputs, settings):
    by = {k: dict(zip(inputs[k]["x"], inputs[k]["y"])) for k in ("C", "EL", "theta_inf")}
    xs, ys = [], []
    for x, R in zip(inputs["R"]["x"], inputs["R"]["y"]):
        if all(x in by[k] for k in by):
            r = _rheo(R, by["C"][x], by["EL"][x], by["theta_inf"][x], settings)
            if r is not None:
                xs.append(x)
                ys.append(r)
    return {"I_rheo": {"x": xs, "y": ys}}
