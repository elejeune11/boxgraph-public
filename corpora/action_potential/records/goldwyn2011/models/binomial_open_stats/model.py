# Eqs. 10-13 of Goldwyn & Shea-Brown (2011), p. 5: for a prescribed voltage trajectory V(t), the fraction of
# open channels in the Markov chain model is binomial, with
#   E[open Na] = m^3 h,  E[open K] = n^4                                  (10), (11)
#   Var[open Na] = m^3 h (1 - m^3 h) / N_Na,  Var[open K] = n^4 (1 - n^4) / N_K   (12), (13)
# where m, h, n solve the deterministic subunit equations dx/dt = a_x (1 - x) - b_x x (Eq. 2) along V(t).
#
# The rate functions a_x, b_x are the "standard" HH (1952) ones the paper cites ([20]); the paper plots V
# with rest at 0 mV and depolarization positive (Fig. 1A), so they are written here in that convention
# (HH's own V with its sign reversed), at HH's 6.3 degC, without temperature scaling.
#
# This file also holds the pieces the other models of this record load (built_from: [binomial_open_stats]):
# the rates, the HH current balance, the Markov-chain state structure for Fox and Lu's system-size model,
# and the resampling of a voltage curve onto a time grid.
import math

import numpy as np


def _lin(x, c):
    """c * x / (exp(x) - 1), finite at x = 0."""
    x = np.asarray(x, dtype=float)
    small = np.abs(x) < 1e-7
    xs = np.where(small, 1.0, x)
    return np.where(small, c * (1 - x / 2), c * xs / np.expm1(xs))


def rates(V):
    """HH (1952) rate constants, 1/ms, V in mV from rest, depolarization positive."""
    V = np.asarray(V, dtype=float)
    an = _lin((10 - V) / 10, 0.1)       # 0.01 (10 - V) / (exp((10 - V)/10) - 1)
    bn = 0.125 * np.exp(-V / 80)
    am = _lin((25 - V) / 10, 1.0)       # 0.1 (25 - V) / (exp((25 - V)/10) - 1)
    bm = 4 * np.exp(-V / 18)
    ah = 0.07 * np.exp(-V / 20)
    bh = 1 / (np.exp((30 - V) / 10) + 1)
    return an, bn, am, bm, ah, bh


def steady(V):
    an, bn, am, bm, ah, bh = rates(V)
    return am / (am + bm), ah / (ah + bh), an / (an + bn)


def gate_step(x, a, b, dt):
    """Exact step of dx/dt = a (1 - x) - b x over dt with a, b held."""
    s = a + b
    xinf = a / s
    return xinf + (x - xinf) * np.exp(-s * dt)


def curve_on_grid(curve, dt, t_burn):
    """The voltage curve resampled (linearly) on a grid of step dt from its first time, preceded by t_burn
    of its first value. Returns (t, V, index of the first curve time)."""
    x = np.asarray(curve["x"], float)
    y = np.asarray(curve["y"], float)
    order = np.argsort(x)
    x, y = x[order], y[order]
    nb = int(round(t_burn / dt))
    tg = x[0] + dt * np.arange(-nb, int(math.floor((x[-1] - x[0]) / dt + 1e-9)) + 1)
    Vg = np.interp(tg, x, y)
    return tg, Vg, nb


# ---- Markov chain structure of the HH channels (Fig. 3A), for the system-size model -----------------
def k_transitions(an, bn):
    """K channel: states k = 0..4 open n subunits; (src, dst, rate) with rates as arrays."""
    out = []
    for k in range(4):
        out.append((k, k + 1, (4 - k) * an))
        out.append((k + 1, k, (k + 1) * bn))
    return out


def na_transitions(am, bm, ah, bh):
    """Na channel: states (i, j), i = 0..3 open m subunits, j = 0/1 h subunit open; index i + 4 j.
    The open state is (3, 1) = 7."""
    out = []
    for j in (0, 1):
        for i in range(3):
            out.append((i + 4 * j, i + 1 + 4 * j, (3 - i) * am))
            out.append((i + 1 + 4 * j, i + 4 * j, (i + 1) * bm))
    for i in range(4):
        out.append((i, i + 4, ah))
        out.append((i + 4, i, bh))
    return out


def k_occupancy(n):
    n = np.asarray(n, float)
    return np.stack([math.comb(4, k) * n ** k * (1 - n) ** (4 - k) for k in range(5)], axis=-1)


def na_occupancy(m, h):
    m = np.asarray(m, float)
    h = np.asarray(h, float)
    cols = []
    for j in (0, 1):
        hj = h if j else 1 - h
        for i in range(4):
            cols.append(math.comb(3, i) * m ** i * (1 - m) ** (3 - i) * hj)
    return np.stack(cols, axis=-1)


def drift_and_diffusion(trans, xbar, nstate, N):
    """Drift matrix A (dx/dt = A x) and diffusion matrix D = (1/N) sum_r rate_r x_src v_r v_r^T of the
    system-size expansion, for one state or a batch (xbar shape (..., nstate), rates broadcast)."""
    batch = xbar.shape[:-1]
    A = np.zeros(batch + (nstate, nstate))
    D = np.zeros(batch + (nstate, nstate))
    for s, d, r in trans:
        r = np.broadcast_to(np.asarray(r, float), batch)
        A[..., d, s] += r
        A[..., s, s] -= r
        f = r * xbar[..., s] / N
        D[..., s, s] += f
        D[..., d, d] += f
        D[..., s, d] -= f
        D[..., d, s] -= f
    return A, D


def sqrtm_psd(D):
    """Symmetric square root of a (batch of) positive semi-definite matrix."""
    w, Q = np.linalg.eigh(D)
    w = np.clip(w, 0.0, None)
    return (Q * np.sqrt(w)[..., None, :]) @ np.swapaxes(Q, -1, -2)


# ---- this model -------------------------------------------------------------------------------------
def run(inputs, settings):
    curve = inputs["V"]
    dt = float(settings.get("dt", 0.001))
    tg, Vg, nb = curve_on_grid(curve, dt, 0.0)
    m, h, n = steady(Vg[0])
    an, bn, am, bm, ah, bh = rates(Vg)
    M = np.empty(len(tg))
    H = np.empty(len(tg))
    Nn = np.empty(len(tg))
    for i in range(len(tg)):
        M[i], H[i], Nn[i] = m, h, n
        m = gate_step(m, am[i], bm[i], dt)
        h = gate_step(h, ah[i], bh[i], dt)
        n = gate_step(n, an[i], bn[i], dt)
    xs = [float(x) for x in curve["x"]]
    mm, hh, nn = (np.interp(xs, tg, z) for z in (M, H, Nn))
    pna = mm ** 3 * hh
    pk = nn ** 4
    NNa, NK = float(inputs["N_Na"]), float(inputs["N_K"])
    return {"mean_na": {"x": xs, "y": pna.tolist()},
            "mean_k": {"x": xs, "y": pk.tolist()},
            "var_na": {"x": xs, "y": (pna * (1 - pna) / NNa).tolist()},
            "var_k": {"x": xs, "y": (pk * (1 - pk) / NK).tolist()}}
