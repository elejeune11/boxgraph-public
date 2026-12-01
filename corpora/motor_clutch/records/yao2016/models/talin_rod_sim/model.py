# Gillespie kinetic simulation of the talin rod under a prescribed extension (Methods, p. 10;
# Fig. 6b). The rod is a 1D lattice of units (R7-R8 as one unit). A folded unit is a rigid body
# of size d_rigid (freely-jointed: d coth(F d/kT) - kT/F); unfolded units and the flexible neck
# linker form one worm-like chain (Marko-Siggia, persistence A). The force at a given extension
# solves the force balance. Units unfold with Bell's rate and refold with the Arrhenius rate
# (exponent int dxf dF / kBT). Details the paper gives only in its released code (rigid size,
# linker, offset, step rules) are inputs and settings of this model.
# Extension protocol: X0 -> X1 linearly over t_ramp, then held at X1 for t_hold.
# Units: nm, pN, pN*nm, s, 1/s.
import math
import os
import random
import importlib.util

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "_arr_kT_sim", os.path.join(_here, "..", "arrhenius_refolding_kT", "model.py"))
_arr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_arr)

F_CAP = 100.0  # force reported when the extension exceeds the total contour (as in the code)


def _ms_rhs(r):
    return r + 0.25 / (1.0 - r) ** 2 - 0.25


def rigid_ext(F, d, kT):
    u = F * d / kT
    if u < 1e-4:
        return d * u / 3.0
    return d / math.tanh(u) - kT / F


def solve_force(X, n_folded, L_wlc, p):
    """Force at extension X with n_folded rigid units and a worm-like chain of contour L_wlc."""
    d, off, A, kT = p["d_rigid"], p["offset"], p["A"], p["kT"]
    if X > L_wlc + n_folded * d + off:
        return F_CAP

    def h(F):
        x = X - off - n_folded * rigid_ext(F, d, kT)
        r = x / L_wlc
        if r >= 1.0:
            return -1e30
        if r <= 0.0:
            return F * A / kT
        return F * A / kT - _ms_rhs(r)

    lo, hi = 1e-9, 1.0
    while h(hi) < 0:
        hi *= 2.0
        if hi > 1e7:
            return F_CAP
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if h(mid) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _refold_table(kf0, L0, Lc, A, kT):
    """ln kf on a force grid (as the code does, 0.01..10 by 0.1 and 10..100 by 1), for interpolation."""
    grid = [0.01 + 0.1 * i for i in range(100)] + [10.0 + i for i in range(91)]
    vals = [math.log(kf0) + _arr.exponent_integral(F, L0, Lc, A, kT) / kT for F in grid]
    return grid, vals


def _interp(grid, vals, F):
    if F <= grid[0]:
        return vals[0]
    if F >= grid[-1]:
        return vals[-1]
    lo, hi = 0, len(grid) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if grid[mid] <= F:
            lo = mid
        else:
            hi = mid
    t = (F - grid[lo]) / (grid[hi] - grid[lo])
    return vals[lo] + t * (vals[hi] - vals[lo])


def run(inputs, settings):
    kT = inputs["kT"]
    p = {"d_rigid": inputs["d_rigid"], "offset": inputs["offset"], "A": inputs["A"], "kT": kT}
    ku0 = inputs["ku0"]["y"]
    dxu = inputs["dxu"]["y"]
    kf0 = inputs["kf0"]["y"]
    L0 = inputs["L0"]["y"]
    Lc = inputs["Lc"]["y"]
    n = len(ku0)
    assert all(len(v) == n for v in (dxu, kf0, L0, Lc))
    linker = inputs["linker"]
    X0, X1, t_ramp, t_hold = inputs["X0"], inputs["X1"], inputs["t_ramp"], inputs["t_hold"]
    t_end = t_ramp + t_hold
    speed = (X1 - X0) / t_ramp

    def ext(t):
        return X0 + speed * t if t < t_ramp else X1

    def spd(t):
        return abs(speed) if t < t_ramp else 0.0

    tables = [_refold_table(kf0[i], L0[i], Lc[i], inputs["A"], kT) for i in range(n)]

    def rates(F, state):
        ku = [ku0[i] * math.exp(dxu[i] * F / kT) for i in range(n)]
        kf = [math.exp(_interp(*tables[i], F)) for i in range(n)]
        return ku, kf

    def force(t, state):
        nf = state.count(0)
        L = linker + sum(Lc[i] for i in range(n) if state[i] == 1)
        return solve_force(ext(t), nf, L, p)

    rng = random.Random(int(settings.get("seed", 1)))
    dt_min = settings.get("dt_max", 0.1)
    dx_up = settings.get("dx_update", 0.1)
    k_revert = settings.get("k_revert", 5000.0)
    t = settings.get("t_start", 0.5)
    state = [0] * n  # 0 folded, 1 unfolded
    samples = []  # (t, F, n_unfolded)
    while t <= t_end:
        F = force(t, state)
        samples.append((t, F, sum(state)))
        ku, kf = rates(F, state)
        w = [ku[i] if state[i] == 0 else kf[i] for i in range(n)]
        K = sum(w)
        v = spd(t)
        dt_move = dt_min if v == 0 else min(dt_min, dx_up / v)
        dt_event = rng.expovariate(K) if K > 0 else math.inf
        if dt_event > dt_move:
            t += dt_move
            continue
        u = rng.random() * K
        acc = 0.0
        j = n - 1
        for i in range(n):
            acc += w[i]
            if u < acc:
                j = i
                break
        old = list(state)
        state[j] = 1 - state[j]
        F_next = force(t + dt_event, state)
        if F_next == F_CAP:
            state = old
            t += dt_move
            continue
        ku_n, kf_n = rates(F_next, state)
        k_back = kf_n[j] if state[j] == 1 else ku_n[j]
        if k_back > k_revert:
            state = old
        t += dt_event

    def stats(rows):
        fs = [r[1] for r in rows]
        m = sum(fs) / len(fs)
        sd = math.sqrt(sum((f - m) ** 2 for f in fs) / (len(fs) - 1))
        nu = sum(r[2] for r in rows) / len(rows)
        return m, sd, nu

    m_all, sd_all, _ = stats(samples)
    hold = [r for r in samples if r[0] >= t_ramp]
    m_hold, sd_hold, nu_hold = stats(hold)
    return {"F_mean": m_all, "F_sd": sd_all, "F_mean_hold": m_hold, "F_sd_hold": sd_hold,
            "N_unfolded_hold": nu_hold}
