# For each tau the best D (and P) are linear; tau minimizes the remaining sum of squares.
import numpy as np
from scipy.optimize import minimize_scalar


def run(inputs, settings):
    t = np.asarray(inputs["y"]["x"], float)
    y = np.asarray(inputs["y"]["y"], float)

    def rss(log_tau):
        A = -np.exp(-t / np.exp(log_tau))[:, None]
        z = y - 1.0
        if settings["level_free"]:
            A, z = np.column_stack([A, np.ones_like(t)]), y
        coef = np.linalg.lstsq(A, z, rcond=None)[0]
        return float(((A @ coef - z) ** 2).sum())

    grid = np.linspace(np.log(settings["tau_min"]), np.log(settings["tau_max"]), 200)
    i = int(np.argmin([rss(g) for g in grid]))
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    return {"tau": float(np.exp(minimize_scalar(rss, bounds=(lo, hi), method="bounded", options={"xatol": 1e-8}).x))}
