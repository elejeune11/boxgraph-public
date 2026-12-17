# Adapter (our code): RMSE between an observation xo and a second sample, both made by the released code.
#
# Each of n_obs observations is a model drawn by the code's own prior sampler
# (additivemodel.sample_model, graph_model.py lines 343-348: random walk, parameter draws, sympy
# compilation) and run by the code's CompiledAdditiveModel.run_model (additive_model_compiler.py
# lines 87-189) on its own grid.
#   gt:    the second sample is run_model(n=2)'s second trace: the same model and parameters, new noise
#          (Table S3, 'Reference': "samples x under the ground truth model and parameters").
#   prior: the second sample is a new model and parameters drawn from the prior (Table S3, 'Prior').
# RMSE(xo, x) = sqrt(mean_i (xo_i - x_i)^2); returned as the mean and SD (ddof = 1) over observations.
# The code has no RMSE evaluation of its own: the RMSE and the loop over observations are ours.
import importlib.util
import os

import numpy as np

_P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "additive_prior", "model.py")
_spec = importlib.util.spec_from_file_location("schroder_code_additive_prior", _P)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    am = _base.load_specs().additivemodel
    np.random.seed(int(settings["seed"]))
    mlt = int(settings["max_len_token"])
    n_obs = int(round(inputs["n_obs"]))
    rmse_gt, rmse_prior = [], []
    for _ in range(n_obs):
        m = am.sample_model(max_len_token=mlt)
        _, y = m.run_model(n=2)
        rmse_gt.append(np.sqrt(np.mean((y[0] - y[1]) ** 2)))
        _, y2 = am.sample_model(max_len_token=mlt).run_model(n=1)
        rmse_prior.append(np.sqrt(np.mean((y[0] - y2[0]) ** 2)))
    rmse_gt, rmse_prior = np.array(rmse_gt), np.array(rmse_prior)
    return {
        "gt_mean": float(rmse_gt.mean()), "gt_sd": float(rmse_gt.std(ddof=1)),
        "prior_mean": float(rmse_prior.mean()), "prior_sd": float(rmse_prior.std(ddof=1)),
    }
