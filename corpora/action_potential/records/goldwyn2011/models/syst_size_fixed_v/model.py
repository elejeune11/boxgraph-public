# Fox and Lu's system-size conductance noise model in the form of Goldwyn & Shea-Brown (2011), Eqs. 6-9
# (p. 4), driven by a prescribed voltage trajectory (Fig. 1). The channel-state fractions split into a
# deterministic part, solved by the HH gating variables (x_bar from n, y_bar from m and h, binomially), and
# a fluctuation part
#   dx_hat = A_K(V) x_hat dt + S_K(V, x_bar) dW,    dy_hat = A_Na(V) y_hat dt + S_Na(V, y_bar) dW   (Eq. 9)
# with x_hat(0) = 0; A is the transition matrix of the Markov chain (Fig. 3A for Na; 5 states for K), S the
# matrix square root of the system-size diffusion matrix, evaluated at the deterministic state as the
# paper says it does (end of p. 4). The open-fraction fluctuations are xi_K = x_hat_open (all four n
# subunits open) and xi_Na = y_hat_open (state (3,1)). Euler-Maruyama with step dt (0.01 ms, p. 5),
# n_trials repeated simulations (5,000, Fig. 1 caption); the variance across trials of the open fractions
# n^4 + xi_K and m^3 h + xi_Na is returned at the curve's times. Before the curve begins the voltage is
# held at its first value for t_burn, so that the fluctuations are stationary at the start.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("core", Path(__file__).parent.parent / "binomial_open_stats" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def run(inputs, settings):
    dt = float(settings["dt"])
    ntr = int(settings["n_trials"])
    rng = np.random.default_rng(int(settings["seed"]))
    tg, Vg, nb = core.curve_on_grid(inputs["V"], dt, float(settings["t_burn"]))
    NNa, NK = float(inputs["N_Na"]), float(inputs["N_K"])
    m, h, n = core.steady(Vg[0])
    an, bn, am, bm, ah, bh = core.rates(Vg)
    xk = np.zeros((ntr, 5))
    yna = np.zeros((ntr, 8))
    vna = np.empty(len(tg))
    vk = np.empty(len(tg))
    sq = np.sqrt(dt)
    for i in range(len(tg)):
        vna[i] = np.var(yna[:, 7])
        vk[i] = np.var(xk[:, 4])
        kb = core.k_occupancy(n)
        nab = core.na_occupancy(m, h)
        Ak, Dk = core.drift_and_diffusion(core.k_transitions(an[i], bn[i]), kb, 5, NK)
        Ana, Dna = core.drift_and_diffusion(core.na_transitions(am[i], bm[i], ah[i], bh[i]), nab, 8, NNa)
        Sk, Sna = core.sqrtm_psd(Dk), core.sqrtm_psd(Dna)
        xk = xk + xk @ Ak.T * dt + rng.standard_normal((ntr, 5)) @ Sk.T * sq
        yna = yna + yna @ Ana.T * dt + rng.standard_normal((ntr, 8)) @ Sna.T * sq
        m = core.gate_step(m, am[i], bm[i], dt)
        h = core.gate_step(h, ah[i], bh[i], dt)
        n = core.gate_step(n, an[i], bn[i], dt)
    xs = [float(x) for x in inputs["V"]["x"]]
    return {"var_na": {"x": xs, "y": np.interp(xs, tg, vna).tolist()},
            "var_k": {"x": xs, "y": np.interp(xs, tg, vk).tolist()}}
