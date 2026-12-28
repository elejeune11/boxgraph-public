# Unweighted least squares of tau^-1 against K_o. For a given K_D the best tau_0^-1 is a linear
# coefficient, so only K_D is searched, on a logarithmic scale.
import numpy as np
from scipy.optimize import minimize_scalar


def run(inputs, settings):
    K = np.array([*inputs["tau"]["x"], inputs["Ko_bulk"]], dtype=float)
    y = 1 / np.array([*inputs["tau"]["y"], inputs["tau_bulk"]], dtype=float)

    def best(log_kd):
        g = 1 / (1 + K / np.exp(log_kd))
        a = float(g @ y / (g @ g))
        return a, float(np.sum((y - a * g) ** 2))

    r = minimize_scalar(lambda u: best(u)[1], bounds=(np.log(1.0), np.log(1e4)), method="bounded",
                        options={"xatol": 1e-10})
    return {"rate0": best(r.x)[0], "KD": float(np.exp(r.x))}
