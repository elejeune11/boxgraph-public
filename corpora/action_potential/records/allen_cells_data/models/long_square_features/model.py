"""All one-second current steps ("Long Square") of one released Allen cell: firing against step amplitude,
rheobase, latency, rest, input resistance and membrane time constant. One run reads one cell's NWB file once.

Our own processing of the released recordings. The file is read by the record's own reader
(allen_sweep_features: its HDF5 parser and the same paths and conversions), and spikes, rates, the rheobase and
the f-I slope are the corpus's shared definitions (spikes.py; `sustained` in excitability.py). The sweeps to read are those of the input curve
`sweeps` (sweep number against the sweep table's amplitude); the amplitudes used are measured from the stimulus.
"""

import importlib.util
import os
from pathlib import Path

import numpy as np
from excitability import sustained
from spikes import adaptation_index, fi_slope, first_rate, interspike_intervals, rheobase, spike_times, steady_rate


def _load(name):
    spec = importlib.util.spec_from_file_location(f"allen_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_reader = _load("allen_sweep_features")


# ---- used by ramp_features and noise_features too

def sweeps_of(specimen, numbers):
    """(sweep number, V in mV, I in pA, sampling rate in Hz) of each sweep, from one opening of the cell's file.
    A recording stopped before its stimulus ended is filled with exact zeros in the file; V is cut there."""
    path = os.path.join(os.environ["BOXGRAPH_SOURCE"], "full_sweeps", f"specimen_{int(round(specimen))}_ephys.nwb")
    h = _reader._H5(path)
    try:
        for number in numbers:
            n = int(round(number))
            vp, ip = f"/acquisition/timeseries/Sweep_{n}", f"/stimulus/presentation/Sweep_{n}"
            va, ia = h.resolve(vp + "/data"), h.resolve(ip + "/data")
            v = h.dataset(va).astype(float) * float(h.attrs(va)["conversion"]) * 1e3
            i = h.dataset(ia).astype(float) * float(h.attrs(ia)["conversion"]) * 1e12
            rate = float(h.attrs(h.resolve(vp + "/starting_time"))["rate"])
            yield n, v[:np.flatnonzero(v != 0)[-1] + 1], i, rate
    finally:
        h.close()


def stretches(i_pA, min_samples=2):
    """[first, last] sample of each run of consecutive non-zero stimulus samples, at least min_samples long."""
    nz = np.flatnonzero(i_pA != 0)
    gaps = np.flatnonzero(np.diff(nz) > 1)
    first, last = np.r_[nz[0], nz[gaps + 1]], np.r_[nz[gaps], nz[-1]]
    return [(int(a), int(b)) for a, b in zip(first, last) if b - a + 1 >= min_samples]


def spikes_ms(v, rate, settings):
    """The shared spike_times of a whole trace, in ms from its first sample. Only the samples that decide it are
    passed on (the shared code takes lists): both sides of every crossing of the threshold and of the re-arming
    level, and the largest sample of each stretch above the threshold. The times are the same."""
    thr, hyst = settings["threshold_mV"], settings["hysteresis_mV"]
    above, low = v >= thr, v < thr - hyst
    change = np.flatnonzero((above[1:] != above[:-1]) | (low[1:] != low[:-1]))
    keep = [np.array([0, 1, v.size - 2, v.size - 1]), change, change + 1]
    edge = np.flatnonzero(np.diff(np.r_[False, above, False].astype(int)))
    keep.append(np.array([a + int(np.argmax(v[a:b])) for a, b in zip(edge[::2], edge[1::2])], dtype=int))
    k = np.unique(np.concatenate(keep))
    return spike_times(k * (1e3 / rate), v[k], threshold=thr, hysteresis=hyst)


def mean_sd(values):
    """Mean of the values that exist, and their sample standard deviation (None with fewer than two)."""
    x = [y for y in values if y is not None]
    if not x:
        return None, None
    return float(np.mean(x)), float(np.std(x, ddof=1)) if len(x) > 1 else None


# ---- the passive response

def exp_fit_tau(t, v):
    """Time constant of the least-squares single exponential a + b exp(-t/tau) through (t, v), or None where the
    fit has no interior optimum. a and b are solved for at each tau; tau is searched on a log grid, then refined."""
    t = t - t[0]

    def misfit(tau):
        e = np.exp(-t / tau)
        ec, vc = e - e.mean(), v - v.mean()
        see = float(ec @ ec)
        return float(vc @ vc) - (float(ec @ vc) ** 2 / see if see > 0 else 0.0)

    grid = np.geomspace(0.5, 1000.0, 60)
    for _ in range(6):
        m = [misfit(x) for x in grid]
        k = int(np.argmin(m))
        if k in (0, len(grid) - 1):
            return None
        grid = np.geomspace(grid[k - 1], grid[k + 1], 15)
    return float(grid[len(grid) // 2])


def run(inputs, settings):
    dt_base, dt_steady = settings["baseline_ms"], settings["steady_ms"]
    lo, hi = settings["passive_min_pA"], settings["passive_max_pA"]
    rows = []
    for n, v, i, rate in sweeps_of(inputs["specimen"], inputs["sweeps"]["x"]):
        a, b = max(stretches(i), key=lambda s: s[1] - s[0])  # the step: the longest run of non-zero stimulus
        ms = rate / 1e3
        on, off = a / ms, (b + 1) / ms
        amp = float(np.median(i[a:b + 1]))
        step = v[a:b + 1]
        times = [x - on for x in spikes_ms(v, rate, settings) if on <= x < off]
        r = {"sweep": n, "amp": amp, "dur": off - on, "times": times,
             "v_pre": float(v[a - int(round(dt_base * ms)):a].mean()),
             "v_end": float(step[-int(round(dt_steady * ms)):].mean()),
             "v_peak": None, "tau": None}
        if not times:  # the peak deflection: the extreme of V during the step, on the side of the current
            k = int(np.argmin(step) if amp < 0 else np.argmax(step))
            r["v_peak"] = float(step[k])
            if lo <= amp <= hi:
                part = (step[:k + 1] - r["v_pre"]) / (r["v_peak"] - r["v_pre"])
                j = int(np.argmax(part >= 0.1))
                r["tau"] = exp_fit_tau(np.arange(j, k + 1) / ms, step[j:k + 1])
        rows.append(r)

    def by_sweep(f):
        return {"x": [r["sweep"] for r in rows], "y": [f(r) for r in rows]}

    # sweeps of one amplitude (to 0.1 pA) are repeats
    levels = sorted({round(r["amp"], 1) for r in rows})
    groups = [[r for r in rows if round(r["amp"], 1) == x] for x in levels]
    amps = [float(np.mean([r["amp"] for r in g])) for g in groups]

    def by_amp(f):
        got = [mean_sd([f(r) for r in g]) for g in groups]
        return {"x": amps, "y": [m for m, _ in got], "spread": [s for _, s in got]}

    def average_rate(r):  # spikes per second over the step
        return 1e3 * len(r["times"]) / r["dur"]

    def per_second(x):
        return None if x is None else 1e3 * x

    def mean_isi(r):
        isi = interspike_intervals(r["times"])
        return sum(isi) / len(isi) if isi else None

    fired = [r for r in rows if r["times"]]
    fi = by_amp(average_rate)
    counts = by_amp(lambda r: float(len(r["times"])))
    lasting = [r["amp"] for r in rows if sustained(r["times"], r["dur"])]
    passive = [r for r in rows if not r["times"] and lo <= r["amp"] <= hi]
    x = [r["amp"] for r in passive]

    def megaohm(key):  # mV/pA = GOhm
        return 1e3 * float(np.polyfit(x, [r[key] - r["v_pre"] for r in passive], 1)[0]) if len(set(x)) > 1 else None

    return {
        "amp": by_sweep(lambda r: r["amp"]),
        "n_spikes": by_sweep(lambda r: float(len(r["times"]))),
        "v_pre": by_sweep(lambda r: r["v_pre"]),
        "v_peak": by_sweep(lambda r: r["v_peak"]),
        "isi_mean": by_sweep(mean_isi),
        "adaptation": by_sweep(lambda r: adaptation_index(r["times"])),
        "n_fired": {"x": [r["amp"] for r in fired], "y": [float(len(r["times"])) for r in fired]},
        "count": counts,
        "repeats": {"x": amps, "y": [float(len(g)) for g in groups]},
        "rate": fi,
        "latency": by_amp(lambda r: r["times"][0] if r["times"] else None),
        "rate_first": by_amp(lambda r: per_second(first_rate(r["times"]))),
        "rate_steady": by_amp(lambda r: per_second(steady_rate(r["times"]))),
        "rheobase": rheobase([r["amp"] for r in rows], [len(r["times"]) for r in rows]),
        "onset_sustained": min(lasting) if lasting else None,
        "slope": fi_slope(fi["x"], [y if y else None for y in fi["y"]]),
        "v_rest": float(np.mean([r["v_pre"] for r in rows])),
        "r_in": megaohm("v_peak"),
        "r_in_steady": megaohm("v_end"),
        "tau": mean_sd([r["tau"] for r in passive])[0],
    }
