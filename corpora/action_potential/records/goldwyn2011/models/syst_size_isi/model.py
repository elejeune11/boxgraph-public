# ISI statistics under constant current (Fig. 2, Goldwyn & Shea-Brown 2011, p. 6) for the stochastic HH
# models of this record, with a freely evolving membrane potential:
#   C dV/dt = -gNa (m^3 h + xi_Na)(V - ENa) - gK (n^4 + xi_K)(V - EK) - gL (V - EL) + I_DC  (Eq. 1**)
# This file is Fox and Lu's system-size conductance noise model (Eqs. 6-9 with Eq. 1**): m, h, n follow the
# deterministic Eq. 2 and give the deterministic channel-state fractions; the fluctuations x_hat, y_hat
# follow Eq. 9 with A(V) and S = sqrtm(D(V, x_bar)) evaluated at the deterministic state (p. 4), and
# xi_K = x_hat_open, xi_Na = y_hat_open. The same simulator, with noise = "subunit" (Eq. 2*, 3 with Eq. 1)
# or noise = "current" (Eq. 1* with xi_V = sigma eta(t)), is loaded by the other ISI models.
#
# Numerics (p. 5): Euler-Maruyama with step dt = 0.01 ms. n_parallel independent membranes start at rest
# (V = 0, gating at steady state, no fluctuation) and run until each has given n_isi / n_parallel
# intervals after its first spike; those intervals (n_isi = 500 in all, the "500 spikes" of the Fig. 2
# caption) give the mean and the coefficient of variation (SD / mean, population SD). Spikes are found
# step by step with the definition of the corpus's shared spike_times (an upward crossing of `threshold`
# after the trace has been below threshold - hysteresis, time interpolated between samples); the intervals
# are taken with the shared interspike_intervals.
import importlib.util
from pathlib import Path

import numpy as np
from spikes import interspike_intervals

_spec = importlib.util.spec_from_file_location("core", Path(__file__).parent.parent / "binomial_open_stats" / "model.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)


def simulate(noise, inputs, settings):
    dt = float(settings["dt"])
    K = int(settings["n_parallel"])
    per = -(-int(settings["n_isi"]) // K)
    thr, hyst = float(settings["threshold"]), float(settings["hysteresis"])
    t_cap = float(settings["t_cap"])
    rng = np.random.default_rng(int(settings["seed"]))
    C, gNa, gK, gL = (float(inputs[k]) for k in ("C", "gNa", "gK", "gL"))
    ENa, EK, EL, I = (float(inputs[k]) for k in ("ENa", "EK", "EL", "I"))
    NNa = float(inputs.get("N_Na", 1.0))
    NK = float(inputs.get("N_K", 1.0))
    sigma = float(inputs.get("sigma", 0.0))
    V = np.zeros(K)
    m0, h0, n0 = core.steady(0.0)
    m, h, n = np.full(K, m0), np.full(K, h0), np.full(K, n0)
    xk = np.zeros((K, 5))
    yna = np.zeros((K, 8))
    tk = core.k_transitions(1.0, 1.0)
    tna = core.na_transitions(1.0, 1.0, 1.0, 1.0)
    src_k = np.array([s for s, _, _ in tk])
    src_na = np.array([s for s, _, _ in tna])
    vk = np.zeros((len(tk), 5))       # stoichiometric vectors v_r = e_dst - e_src
    for r, (s, d_, _) in enumerate(tk):
        vk[r, s], vk[r, d_] = -1.0, 1.0
    vna = np.zeros((len(tna), 8))
    for r, (s, d_, _) in enumerate(tna):
        vna[r, s], vna[r, d_] = -1.0, 1.0
    armed = V < thr - hyst
    times = [[] for _ in range(K)]
    sq = np.sqrt(dt)
    t = 0.0
    while True:
        an, bn, am, bm, ah, bh = core.rates(V)
        pna, pk = m ** 3 * h, n ** 4
        if noise == "syst":
            pna = pna + yna[:, 7]
            pk = pk + xk[:, 4]
        dV = (-gNa * pna * (V - ENa) - gK * pk * (V - EK) - gL * (V - EL) + I) / C * dt
        if noise == "current":
            dV = dV + sigma * sq * rng.standard_normal(K) / C
        if noise == "syst":
            # drift A x_hat and diffusion D = sum_r f_r v_r v_r^T, written reaction by reaction: the noise
            # sum_r sqrt(f_r) v_r dW_r has covariance D dt, the same Gaussian increment as S dW with S = sqrtm(D)
            kb = core.k_occupancy(n)
            nab = core.na_occupancy(m, h)
            rk = np.stack([r for _, _, r in core.k_transitions(an, bn)], axis=1)              # (K, Rk)
            rna = np.stack([r for _, _, r in core.na_transitions(am, bm, ah, bh)], axis=1)   # (K, Rna)
            fk = rk * kb[:, src_k] / NK
            fna = rna * nab[:, src_na] / NNa
            xk = xk + (rk * xk[:, src_k] * dt + np.sqrt(fk) * sq * rng.standard_normal(fk.shape)) @ vk
            yna = yna + (rna * yna[:, src_na] * dt + np.sqrt(fna) * sq * rng.standard_normal(fna.shape)) @ vna
        if noise == "subunit":
            z = rng.standard_normal((3, K))
            dm = (am * (1 - m) - bm * m) * dt + np.sqrt(np.abs(am * (1 - m) + bm * m) / NNa) * sq * z[0]
            dh = (ah * (1 - h) - bh * h) * dt + np.sqrt(np.abs(ah * (1 - h) + bh * h) / NNa) * sq * z[1]
            dn = (an * (1 - n) - bn * n) * dt + np.sqrt(np.abs(an * (1 - n) + bn * n) / NK) * sq * z[2]
            m, h, n = np.clip(m + dm, 0, 1), np.clip(h + dh, 0, 1), np.clip(n + dn, 0, 1)
        else:
            m = core.gate_step(m, am, bm, dt)
            h = core.gate_step(h, ah, bh, dt)
            n = core.gate_step(n, an, bn, dt)
        Vn = V + dV
        t += dt
        up = armed & (V < thr) & (Vn >= thr)
        for k in np.nonzero(up)[0]:
            times[k].append(t - dt + dt * (thr - V[k]) / (Vn[k] - V[k]))
        armed = (armed & ~up) | (Vn < thr - hyst)
        V = Vn
        if all(len(ts) >= per + 1 for ts in times) or t >= t_cap:
            break
    isis = []
    for ts in times:
        isis += interspike_intervals(ts)[:per]
    if len(isis) < 2:
        return {"mean_isi": None, "cv_isi": None}
    a = np.asarray(isis)
    return {"mean_isi": float(a.mean()), "cv_isi": float(a.std() / a.mean())}


def run(inputs, settings):
    return simulate("syst", inputs, settings)
