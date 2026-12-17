# Subunit noise model (Eq. 2* with the covariance of Eq. 3, Goldwyn & Shea-Brown 2011, pp. 2-3), driven by a
# prescribed voltage trajectory (Fig. 1): each gating variable x = m, h, n obeys
#   dx = [a_x (1 - x) - b_x x] dt + sqrt((a_x (1 - x) + b_x x) / N) dW_x,
# N = N_Na for m and h, N_K for n, three independent Wiener processes; the fractions of open channels are
# m^3 h and n^4 (Table 1). Euler-Maruyama with step dt (0.01 ms, p. 5), n_trials repeated simulations
# (5,000, Fig. 1 caption); the variance across trials of m^3 h and n^4 is returned at the curve's times.
# Before the first time of the curve the voltage is held at its first value for t_burn, starting from the
# deterministic steady state, so that the fluctuations are stationary when the curve begins.
# The paper does not say what is done when a noisy x leaves [0, 1]; with clip = true it is put back at the
# nearest bound (a common choice), otherwise it is left free and the noise amplitude uses |.|.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("core", Path(__file__).parent.parent / "binomial_open_stats" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def run(inputs, settings):
    dt = float(settings["dt"])
    ntr = int(settings["n_trials"])
    clip = bool(settings.get("clip", True))
    rng = np.random.default_rng(int(settings["seed"]))
    tg, Vg, nb = core.curve_on_grid(inputs["V"], dt, float(settings["t_burn"]))
    NNa, NK = float(inputs["N_Na"]), float(inputs["N_K"])
    m0, h0, n0 = core.steady(Vg[0])
    m = np.full(ntr, m0)
    h = np.full(ntr, h0)
    n = np.full(ntr, n0)
    an, bn, am, bm, ah, bh = core.rates(Vg)
    vna = np.empty(len(tg))
    vk = np.empty(len(tg))
    sq = np.sqrt(dt)
    for i in range(len(tg)):
        vna[i] = np.var(m ** 3 * h)
        vk[i] = np.var(n ** 4)
        z = rng.standard_normal((3, ntr))
        dm = (am[i] * (1 - m) - bm[i] * m) * dt + np.sqrt(np.abs(am[i] * (1 - m) + bm[i] * m) / NNa) * sq * z[0]
        dh = (ah[i] * (1 - h) - bh[i] * h) * dt + np.sqrt(np.abs(ah[i] * (1 - h) + bh[i] * h) / NNa) * sq * z[1]
        dn = (an[i] * (1 - n) - bn[i] * n) * dt + np.sqrt(np.abs(an[i] * (1 - n) + bn[i] * n) / NK) * sq * z[2]
        m, h, n = m + dm, h + dh, n + dn
        if clip:
            m, h, n = np.clip(m, 0, 1), np.clip(h, 0, 1), np.clip(n, 0, 1)
    xs = [float(x) for x in inputs["V"]["x"]]
    return {"var_na": {"x": xs, "y": np.interp(xs, tg, vna).tolist()},
            "var_k": {"x": xs, "y": np.interp(xs, tg, vk).tolist()}}
