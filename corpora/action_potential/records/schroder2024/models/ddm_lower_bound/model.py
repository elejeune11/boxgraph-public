# The 'lower bound' column of Table 1: posterior-predictive measures computed between an observation xo
# and a resample of 400 trials from the same ground-truth model and parameters, averaged over 1k test
# points drawn from the prior. DDM as printed in Appendix A7.3:
#   dz = d(z, t) dt + dW,  z0 = 0, noise SD 1;  decision when |z| >= b(t); decision time = time + ndt
#   drift:    constant d = theta1;  leaky d = theta1 + theta2 z
#   boundary: constant b = theta1;  exponentially collapsing b(t) = theta1 - exp(-t/theta2)   (as printed)
# Model prior: the graph of Fig. 5b (see ddm_model_prior), sampled by the same rules; parameters from
# the uniform priors of Table S7 (the inputs). A trial with no decision by t_max (10 s) is undecided; a
# test point whose first 400 trials have more than max_undecided (300) undecided is excluded and drawn
# again (A7.3). The SDE is integrated by Euler-Maruyama with step dt (setting), the boundary checked at
# the end of each step; the upper boundary (the sign of the drift, theta1 > 0) is the correct choice.
# Measures, for each test point (xo = first 400 trials, x = second 400):
#   |mu - mu_hat| and |sigma - sigma_hat| of the decision times of decided trials (SD with ddof 1),
#   |%correct - %correct_hat| with %correct = 100 x (upper-boundary decisions) / 400.
# Outputs: the mean and the SD of each measure over the test points, and the number of datapoints kept
# out of n_train simulated (n_train x the fraction of prior draws not excluded).
import importlib.util
from pathlib import Path

import numpy as np


def _load(name):
    path = Path(__file__).resolve().parent.parent / name / "model.py"
    spec = importlib.util.spec_from_file_location(f"_schroder_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_prior = _load("ddm_model_prior")


def boundary(t, th1, th2):
    """As printed: b(t) = theta1 - exp(-t/theta2)."""
    return th1 - np.exp(-t / th2)


def _draw_models(rng, k, c_leak_bc):
    probs = _prior.model_probabilities(c_leak_bc)
    keys = sorted(probs, key=lambda s: sorted(s))
    p = np.array([probs[s] for s in keys])
    idx = rng.choice(len(keys), size=k, p=p / p.sum())
    leaky = np.array(["dl" in keys[i] for i in idx])
    expb = np.array(["bexp" in keys[i] for i in idx])
    return leaky, expb


def simulate(rng, inp, settings, k, bfun):
    """k prior draws, 2 x n_trials trials each. Returns dict of arrays."""
    nt = int(round(inp["n_trials"]))
    dt = float(settings["dt"])
    t_max = inp["t_max"]
    leaky, expb = _draw_models(rng, k, float(settings["c_leak_bc"]))
    d1 = np.where(leaky, rng.uniform(inp["dl1_lo"], inp["dl1_hi"], k), rng.uniform(inp["dc1_lo"], inp["dc1_hi"], k))
    d2 = np.where(leaky, rng.uniform(inp["dl2_lo"], inp["dl2_hi"], k), 0.0)
    b1 = np.where(expb, rng.uniform(inp["be1_lo"], inp["be1_hi"], k), rng.uniform(inp["bc1_lo"], inp["bc1_hi"], k))
    b2 = rng.uniform(inp["be2_lo"], inp["be2_hi"], k)
    ndt = rng.uniform(inp["ndt_lo"], inp["ndt_hi"], k)
    n = k * 2 * nt
    owner = np.repeat(np.arange(k), 2 * nt)
    z = np.zeros(n)
    rt = np.full(n, np.nan)
    up = np.zeros(n, dtype=bool)
    act = np.arange(n)
    nsteps = int(round(t_max / dt))
    sq = np.sqrt(dt)
    for i in range(1, nsteps + 1):
        if act.size == 0:
            break
        o = owner[act]
        za = z[act]
        za = za + (d1[o] + d2[o] * za) * dt + sq * rng.standard_normal(act.size)
        t = i * dt
        b = np.where(expb[o], bfun(t, b1[o], b2[o]), b1[o])
        hit = np.abs(za) >= b
        z[act] = za
        hi = act[hit]
        rt[hi] = t + ndt[owner[hi]]
        up[hi] = za[hit] >= 0
        act = act[~hit]
    return {"rt": rt.reshape(k, 2, nt), "up": up.reshape(k, 2, nt)}


def run_with(inputs, settings, bfun):
    rng = np.random.default_rng(int(settings["seed"]))
    n_test = int(round(inputs["n_test"]))
    nt = int(round(inputs["n_trials"]))
    batch = int(settings["batch"])
    mu, sd, pc = [], [], []
    drawn = kept = 0
    while len(mu) < n_test:
        s = simulate(rng, inputs, settings, batch, bfun)
        for j in range(batch):
            drawn += 1
            rt0, rt1 = s["rt"][j, 0], s["rt"][j, 1]
            if np.isnan(rt0).sum() > inputs["max_undecided"]:
                continue
            kept += 1
            if len(mu) >= n_test:
                continue
            a, b = rt0[~np.isnan(rt0)], rt1[~np.isnan(rt1)]
            if a.size < 2 or b.size < 2:
                continue
            mu.append(abs(a.mean() - b.mean()))
            sd.append(abs(a.std(ddof=1) - b.std(ddof=1)))
            pc.append(abs(100.0 * s["up"][j, 0].sum() / nt - 100.0 * s["up"][j, 1].sum() / nt))
    mu, sd, pc = np.array(mu), np.array(sd), np.array(pc)
    return {
        "dmu_mean": float(mu.mean()), "dmu_sd": float(mu.std(ddof=1)),
        "dsigma_mean": float(sd.mean()), "dsigma_sd": float(sd.std(ddof=1)),
        "dcorrect_mean": float(pc.mean()), "dcorrect_sd": float(pc.std(ddof=1)),
        "n_kept": inputs["n_train"] * kept / drawn,
    }


def run(inputs, settings):
    return run_with(inputs, settings, boundary)
