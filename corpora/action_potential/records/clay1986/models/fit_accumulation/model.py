# Least squares of an exponential rise from K_start; for a given tau the best rise is a linear coefficient.
import numpy as np
from scipy.optimize import minimize_scalar


def run(inputs, settings):
    t = np.array(inputs["Ko"]["x"], dtype=float)
    rise = np.array(inputs["Ko"]["y"], dtype=float) - inputs["K_start"]

    def best(log_tau):
        g = 1 - np.exp(-t / np.exp(log_tau))
        a = float(g @ rise / (g @ g))
        return a, float(np.sum((rise - a * g) ** 2))

    r = minimize_scalar(lambda u: best(u)[1], bounds=(np.log(1.0), np.log(1e3)), method="bounded",
                        options={"xatol": 1e-10})
    return {"tau": float(np.exp(r.x)), "K_inf": inputs["K_start"] + best(r.x)[0]}
