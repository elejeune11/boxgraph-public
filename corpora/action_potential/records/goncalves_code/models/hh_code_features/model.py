"""Adapter: runs the released HH simulator of goncalves2020 (HodgkinHuxley.py, pure-Python
HodgkinHuxleyBioPhys.py) and its summary statistics (HodgkinHuxleyStatsMoments.py) on the step
current of utils.syn_current, and returns the features normalized as in Fig. 4c:
mean over n_reps simulations at the given parameters, divided by the SD of the same feature over
n_prior simulations with parameters drawn uniformly between the code's own prior bounds
(utils.prior with prior_extent=True).

The released code imports the delfi toolbox for two base classes and a distribution only. delfi is not
installed; the stubs below are ours and restate what those classes do (store the seed; a RandomState
from it; gen_newseed draws rng.randint(0, 2**31); Uniform holds lower/upper). The prior draws are made
here with numpy from the bounds the code's prior() returns. No part of the released code is copied.
"""
import contextlib
import os
import sys
import types

import numpy as np


@contextlib.contextmanager
def _released():
    src = os.environ["BOXGRAPH_SOURCE"]
    names = ["model", "model.HodgkinHuxley", "model.HodgkinHuxleyBioPhys", "model.HodgkinHuxleyStatsMoments",
             "model.utils", "delfi", "delfi.simulator", "delfi.simulator.BaseSimulator", "delfi.summarystats",
             "delfi.summarystats.BaseSummaryStats", "delfi.distribution"]
    saved = {n: sys.modules.get(n) for n in names}

    class BaseSimulator:
        def __init__(self, dim_param, seed=None):
            self.dim_param = dim_param
            self.seed = seed
            self.rng = np.random.RandomState(seed=seed) if seed is not None else np.random.RandomState()

        def gen_newseed(self):
            return None if self.seed is None else self.rng.randint(0, 2**31)

    class BaseSummaryStats:
        def __init__(self, seed=None):
            self.seed = seed
            self.rng = np.random.RandomState(seed=seed) if seed is not None else np.random.RandomState()

    class Uniform:
        def __init__(self, lower, upper, seed=None):
            self.lower, self.upper = np.asarray(lower, float), np.asarray(upper, float)

    def mod(name, **attrs):
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        return m

    sys.modules["delfi"] = mod("delfi")
    sys.modules["delfi.simulator"] = mod("delfi.simulator")
    sys.modules["delfi.simulator.BaseSimulator"] = mod("delfi.simulator.BaseSimulator", BaseSimulator=BaseSimulator)
    sys.modules["delfi.summarystats"] = mod("delfi.summarystats", Identity=None)
    sys.modules["delfi.summarystats.BaseSummaryStats"] = mod("delfi.summarystats.BaseSummaryStats",
                                                            BaseSummaryStats=BaseSummaryStats)
    sys.modules["delfi.distribution"] = mod("delfi.distribution", Uniform=Uniform, Gaussian=None)
    pkg = types.ModuleType("model")
    pkg.__path__ = [src]
    sys.modules["model"] = pkg
    for n in ["model.HodgkinHuxley", "model.HodgkinHuxleyBioPhys", "model.HodgkinHuxleyStatsMoments", "model.utils"]:
        sys.modules.pop(n, None)
    try:
        import importlib
        yield (importlib.import_module("model.utils"), importlib.import_module("model.HodgkinHuxley"),
               importlib.import_module("model.HodgkinHuxleyStatsMoments"))
    finally:
        for n, m in saved.items():
            if m is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = m


def _features(hh, st, ut, params, I, dt, t_on, t_off, V0, seed, n_xcorr, n_mom, n_summary):
    sim = hh.HodgkinHuxley(I=I, dt=dt, V0=V0, seed=seed)
    data = sim.gen_single(np.asarray(params, float))
    s = st.HodgkinHuxleyStatsMoments(t_on, t_off, n_xcorr=n_xcorr, n_mom=n_mom, n_summary=n_summary)
    out = s.calc([data])
    return None if out is None else np.asarray(out[0], float)


def run(inputs, settings):
    n_reps = int(settings.get("n_reps", 100))
    n_prior = int(settings.get("n_prior", 100))
    seed = int(settings.get("seed", 0))
    n_xcorr, n_mom = int(settings.get("n_xcorr", 0)), int(settings.get("n_mom", 4))
    n_summary = int(settings.get("n_summary", 7))
    params = [inputs[k] for k in ("gNa", "gK", "gl", "gM", "tau_max", "minus_VT", "noise", "minus_El")]
    with _released() as (ut, hh, st):
        I, t_on, t_off, dt = ut.syn_current(duration=inputs["duration"], dt=inputs["dt"], t_on=inputs["t_on"],
                                             curr_level=inputs["curr_level"])
        bounds = ut.prior(np.asarray(params, float), prior_extent=True)
        args = (I, dt, t_on, t_off, inputs["V0"])
        obs = [_features(hh, st, ut, params, *args, seed + 1 + k, n_xcorr, n_mom, n_summary) for k in range(n_reps)]
        rng = np.random.RandomState(seed)
        pri = []
        for k in range(n_prior):
            p = bounds.lower + (bounds.upper - bounds.lower) * rng.rand(len(params))
            pri.append(_features(hh, st, ut, p, *args, seed + 100000 + k, n_xcorr, n_mom, n_summary))
    obs = np.array([o for o in obs if o is not None])
    pri = np.array([p for p in pri if p is not None])
    sd = np.nanstd(pri, axis=0)
    mean = np.nanmean(obs, axis=0) / sd
    spread = np.nanstd(obs, axis=0) / sd
    x = [float(i + 1) for i in range(len(mean))]
    return {"f_norm": {"x": x, "y": [float(v) for v in mean], "spread": [float(v) for v in spread]},
            "f_norm_sd": {"x": x, "y": [float(v) for v in spread]},
            "n_spikes": float(np.mean(obs[:, 0])),
            "rest_pot": float(np.mean(obs[:, 1]))}
