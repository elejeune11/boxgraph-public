# The HH membrane of hh_membrane under a train of `n_pulses` pulses of duration dur at frequency f (Fig. 16B).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_hh", Path(__file__).parent.parent / "hh_membrane" / "model.py")
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)


def train(m, inputs, settings):
    period = 1000.0 / inputs["f"]
    n = int(settings["n_pulses"])
    pulses = [(k * period, k * period + inputs["dur"], inputs["I"]) for k in range(n)]
    V0, ts, vs, ks = m.run(pulses, n * period, settings["dt"])
    pk = [H.M.refine(ts, vs, i) for i in H.M.spike_peaks(ts, vs)]
    # the highest point in the first settings.window of the interval after each pulse, above rest, over that after the first
    tops, i = [], 0
    for k in range(n):
        a, b = k * period, (k + settings["window"]) * period
        while ts[i] < a - 1e-9:
            i += 1
        j, top = i, -1e9
        while j < len(ts) and ts[j] <= b:
            top = max(top, vs[j])
            j += 1
        tops.append(top - V0)
    return {"heights": {"x": [float(k + 1) for k in range(n)], "y": [h / tops[0] for h in tops]}, "n_spikes": float(len(pk)),
            "peak_times": {"x": [float(k + 1) for k in range(1, len(pk))], "y": [p[0] - pk[0][0] for p in pk[1:]]}}


def run(inputs, settings):
    return train(H.membrane(inputs), inputs, settings)
