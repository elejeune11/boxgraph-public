"""The slow current ramps ("Ramp") of one released Allen cell: the current and the time at the first spike, and
the spikes before the recording was stopped. One run reads one cell's NWB file once.

Our own processing, with the reader, the cut of the zero filling and the spike times of long_square_features.
The stimulus array holds the whole ramp, but each recording was stopped a few spikes in: the spike count is that
of the recorded part, whose length is given beside it.
"""

import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "allen_long_square_features", Path(__file__).parent.parent / "long_square_features" / "model.py")
_ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ls)


def run(inputs, settings):
    rows = []
    for n, v, i, rate in _ls.sweeps_of(inputs["specimen"], inputs["sweeps"]["x"]):
        a, b = max(_ls.stretches(i), key=lambda s: s[1] - s[0])  # the ramp: the longest run of non-zero stimulus
        ms = rate / 1e3
        times = [x for x in _ls.spikes_ms(v, rate, settings) if x >= a / ms]
        r = {"sweep": n, "amp": float(i[a:b + 1].max()), "n": float(len(times)), "recorded": (v.size - a) / rate,
             "slope": float(np.polyfit(np.arange(a, b + 1) / rate, i[a:b + 1], 1)[0]),
             "t": None, "i": None, "t_peak": None}
        if times:
            k = int(np.ceil(times[0] * ms))  # the first sample at or above the threshold
            down = np.flatnonzero(v[k:] < settings["threshold_mV"])
            end = k + (int(down[0]) if down.size else v.size - k)
            r["t"], r["i"] = (times[0] - a / ms) / 1e3, float(i[k])
            r["t_peak"] = (k + int(np.argmax(v[k:end]))) / rate  # from the first sample of the sweep
        rows.append(r)

    def by_sweep(key):
        return {"x": [r["sweep"] for r in rows], "y": [r[key] for r in rows]}

    return {"amp": by_sweep("amp"), "n_spikes": by_sweep("n"), "t_recorded": by_sweep("recorded"),
            "t_first": by_sweep("t"), "i_first": by_sweep("i"),
            "i_first_mean": _ls.mean_sd([r["i"] for r in rows])[0],
            "t_first_mean": _ls.mean_sd([r["t"] for r in rows])[0],
            "t_peak_mean": _ls.mean_sd([r["t_peak"] for r in rows])[0],
            "ramp_rate": _ls.mean_sd([r["slope"] for r in rows])[0]}
