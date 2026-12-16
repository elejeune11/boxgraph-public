import numpy as np


def run(inputs, settings):
    rng = np.random.default_rng(int(settings.get("seed", 0)))
    n = int(settings["n_samples"])
    dp = inputs["dp"]                         # Pa
    mu = inputs["mu"]                         # Pa s
    length = inputs["l"] * 1e-6               # m
    r = rng.normal(inputs["r0"], inputs["dr"], n) * 1e-6   # m
    v = dp * r ** 2 / (8.0 * mu * length)     # m/s
    wss = 4.0 * mu * v / r * 1e3              # mPa
    return {"wss_mean": float(np.mean(wss)), "wss_sd": float(np.std(wss, ddof=1))}
