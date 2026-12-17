# RMSE between an observation xo and a second sample x from the same ground-truth model and parameters
# (Table S3, 'Reference' RMSE; the red 'gt-samples' line of Fig. 4b), for the six-component additive model.
#
# x(t_i) = sum of the deterministic components + noise, on an equidistant grid of n_grid points on
# [t_lo, t_hi]. The deterministic part is the same in xo and x (same model and parameters) and cancels,
# so only the noise component matters (Table S1):
#   n1: n_ti ~ N(0, theta1),            theta1 ~ U(n1_lo, n1_hi)
#   n2: n_ti ~ (t_i + 1) N(0, theta1),  theta1 ~ U(n2_lo, n2_hi)
# Exactly one noise component is in every model; it is n1 with probability p_n1 (an input).
# One call draws n_obs ground-truth models and returns the mean and the standard deviation of the RMSE
# over them, as the table reports.
import numpy as np


def run(inputs, settings):
    rng = np.random.default_rng(int(settings["seed"]))
    n_obs = int(round(inputs["n_obs"]))
    n_grid = int(round(inputs["n_grid"]))
    t = np.linspace(inputs["t_lo"], inputs["t_hi"], n_grid)
    use_n1 = rng.random(n_obs) < inputs["p_n1"]
    th1 = rng.uniform(inputs["n1_lo"], inputs["n1_hi"], n_obs)
    th2 = rng.uniform(inputs["n2_lo"], inputs["n2_hi"], n_obs)
    scale = np.where(use_n1[:, None], th1[:, None] * np.ones_like(t)[None, :], th2[:, None] * (t[None, :] + 1.0))
    e1 = scale * rng.standard_normal((n_obs, n_grid))
    e2 = scale * rng.standard_normal((n_obs, n_grid))
    rmse = np.sqrt(np.mean((e1 - e2) ** 2, axis=1))
    return {"rmse_mean": float(rmse.mean()), "rmse_sd": float(rmse.std(ddof=1))}
