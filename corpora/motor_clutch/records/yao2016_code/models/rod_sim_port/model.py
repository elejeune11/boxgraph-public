# Python port of kinetic_simulation_si.m lines 7-106 (and line 128 and lines 130-133 for the outputs)
# with force_vs_contour_states.m lines 1-16, of the yao2016 released code. The refolding rates come
# from talin_domain_kf_f1.m, ported in ../kf_port.
#
# The rod is 11 units (R7-R8 one unit), state 1 folded / 2 unfolded (here 0 / 1). The extension is a
# not-a-knot cubic spline through the time-extension trajectory (lines 33-36). Refolding rates are
# computed on the force grid ff (line 38) and splined in force (lines 39-46, used with abs(), line 67).
# Loop (lines 61-104): record (t, F, state); Bell unfolding rates k0 exp(F/4.1 * D); total rate K;
# dt_move = min(dx_update / |dX/dt|, dt_min); dt_event ~ Exp(K); if dt_event > dt_move the clock moves
# by dt_move; otherwise one transition is drawn with probabilities proportional to the 22 rates
# (gendist: inverse CDF on [0 P]/sum P), the force is recomputed at t + dt_event, and the transition
# is undone (clock + dt_move) if that force is the cap of 100 pN, or undone (clock + dt_event) if
# the reverse rate of the changed unit there exceeds 5000 /s; else the clock moves by dt_event.
# Force (force_vs_contour_states.m): if X > L_unfolded + linker + N_folded d + offset the force is 100
# pN; otherwise F_kT solves A F_kT = 1/4 (1 - x/L)^-2 + x/L - 1/4 with
# x = X - offset - N_folded (d coth(F_kT d) - 1/F_kT), and F = 4.1 F_kT. MATLAB's vpasolve returns one
# root; here the root with x < L (the physical branch, where the right side increases with x) is found
# by bisection, which is unique there.
# Outputs: mean and sample s.d. of the recorded forces (the title of the code's figure, line 128),
# mean number of unfolded units (column 3 of 'trajectory'), mean number of exposed VBS (lines 130-133).
# Random numbers are numpy's, seeded; MATLAB's stream cannot be reproduced.
# Units: nm, pN, pN nm, s, 1/s.
import importlib.util
import math
import os

import numpy as np
from scipy.interpolate import CubicSpline

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_yao_code_kf_port", os.path.join(_here, "..", "kf_port", "model.py"))
_kf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kf)

FF = [0.01 + 0.1 * i for i in range(100)] + [10.0 + i for i in range(91)]  # line 38: [0.01:0.1:10 10:1:100]


def make_force(Lc_force, linker, d, offset, A, kT, F_cap):
    """force_vs_contour_states.m."""
    def force(X, state):
        L = sum(Lc_force[i] for i in range(len(state)) if state[i] == 1) + linker
        N = sum(1 for s in state if s == 0)
        if X > L + N * d + offset:
            return F_cap

        def h(F):  # A F - MS(x/L), increasing in F where x < L
            u = F * d
            rig = d * u / 3.0 if u < 1e-6 else d / math.tanh(u) - 1.0 / F
            r = (X - offset - N * rig) / L
            if r >= 1.0:
                return -math.inf
            return A * F - (0.25 * (1.0 - r) ** -2 + r - 0.25)

        lo, hi = 1e-12, 1.0
        while h(hi) < 0:
            lo, hi = hi, hi * 2.0
        if h(lo) > 0:
            raise ValueError(f"no positive force at extension {X} nm")
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if h(mid) < 0:
                lo = mid
            else:
                hi = mid
            if hi - lo <= 1e-13 * hi:
                break
        return 0.5 * (lo + hi) * kT
    return force


def simulate(time, ext, p, settings):
    n = len(p["ku0"])
    rng = np.random.default_rng(int(settings.get("seed", 1)))
    kT_bell = p["kT_bell"]
    n_tmp = int(settings.get("n_tmp", 10000))
    F_cap = float(settings.get("F_cap", 100.0))

    # lines 39-46: refolding rates on the force grid, splined in force
    kf_spl = []
    for j in range(n):
        sp = _kf.xf2_spline(p["Lc"][j], p["kT_kf"], p["A_kf"], n_tmp)
        vals = [_kf.refold_rate(f, p["kf0"][j], p["dxf"][j], p["Lc"][j], p["kT_kf"], p["A_kf"], p["f0"], n_tmp, sp)
                for f in FF]
        kf_spl.append(CubicSpline(FF, vals))

    def k_refold(F):
        return np.abs(np.array([s(F) for s in kf_spl], dtype=float))

    ku0 = np.array(p["ku0"], dtype=float)
    dxu = np.array(p["dxu"], dtype=float)

    def k_unfold(F):
        # exponent capped at 690 so that rates stay finite (< 1e300) when the force diverges near full
        # extension; MATLAB gives Inf there and gendist then fails (port difference, see model.yaml)
        return ku0 * np.exp(np.minimum(F / kT_bell * dxu, 690.0))

    force = make_force(p["Lc_force"], p["linker"], p["d_rigid"], p["offset"], p["A_force"], p["kT_force"], F_cap)

    # lines 33-36
    xs = CubicSpline(time, ext)
    vs = xs.derivative()

    def X(t):
        return float(xs(t))

    def V(t):
        return abs(float(vs(t)))

    dx_up = float(settings.get("dx_update", 0.1))   # line 48
    dt_min = float(settings.get("dt_min", 0.1))     # line 58
    k_revert = float(settings.get("k_revert", 5000.0))  # line 98
    t = min(time) + float(settings.get("t_start", 0.5))  # line 57
    t_end = max(time)
    state = [0] * n
    rows = []
    while t <= t_end:
        F = force(X(t), state)
        rows.append((t, F, tuple(state)))
        ku = k_unfold(F)
        kf = k_refold(F)
        folded = np.array([s == 0 for s in state])
        K = float(ku[folded].sum() + kf[~folded].sum())
        v = V(t)
        dt_move = dx_up / v if v > 0 else math.inf
        if dt_move > dt_min:
            dt_move = dt_min
        dt_event = rng.exponential(1.0 / K)
        if dt_event > dt_move:
            t += dt_move
            continue
        P = np.concatenate([ku * folded, kf * (~folded)]) / K
        cum = np.cumsum(np.concatenate([[0.0], P]))
        u = rng.random()
        ev = int(np.searchsorted(cum, u, side="right"))  # histc: cum[k-1] <= u < cum[k], 1-based
        ev = min(max(ev, 1), 2 * n)
        old = list(state)
        if ev <= n:
            state[ev - 1] = 1
        else:
            state[ev - n - 1] = 0
        F_next = force(X(t + dt_event), state)
        if ev <= n:
            k_next = float(k_refold(F_next)[ev - 1])
        else:
            k_next = float(k_unfold(F_next)[ev - n - 1])
        if F_next == F_cap:
            state = old
            t += dt_move
        else:
            if k_next > k_revert:
                state = old
            t += dt_event
    return rows


def stats(rows, vbs):
    fs = np.array([r[1] for r in rows])
    nu = np.array([sum(r[2]) for r in rows])
    nv = np.array([sum(vbs[j] * r[2][min(j, 6) if j <= 7 else j - 1] for j in range(len(vbs))) for r in rows])
    return {"F_mean": float(fs.mean()), "F_sd": float(fs.std(ddof=1)),
            "N_unfolded_mean": float(nu.mean()), "N_vbs_mean": float(nv.mean())}


def params(inputs):
    p = {k: inputs[k]["y"] for k in ("ku0", "dxu", "kf0", "dxf", "Lc", "Lc_force")}
    n = len(p["ku0"])
    assert all(len(v) == n for v in p.values())
    for k in ("kT_bell", "kT_kf", "A_kf", "f0", "linker", "d_rigid", "offset", "A_force", "kT_force"):
        p[k] = inputs[k]
    return p


def run(inputs, settings):
    p = params(inputs)
    rows = simulate(inputs["X"]["x"], inputs["X"]["y"], p, settings)
    return stats(rows, inputs["vbs"]["y"])
