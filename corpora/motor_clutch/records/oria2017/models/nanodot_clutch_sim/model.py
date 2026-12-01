# Stochastic molecular-clutch model with ligands on a spring network and capped integrin recruitment
# (Oria et al. 2017, Methods pp. 8, 'Implementation of the molecular-clutch model'), made runnable from
# its words. Our code: the authors' MATLAB code is available only on request.
#
# Port units: E kPa; forces pN; speeds nm/s; lengths nm; integrin densities 1/um^2; kont um^2/s;
# catch-bond coefficients 1/s and 1/pN; traction Pa.
#
# Substrate (p. 8): nl ligands in a line, each tied to the substrate by k_sub and to its neighbours by
# k_link. The force on ligand i is the printed
#     F_i = k_sub x_i - k_link (x_i - x_{i-1}) + k_link (x_{i+1} - x_i)          (SIGN = -1)
# i.e. F = (k_sub I - k_link L) x with L the chain's graph Laplacian. The variant nanodot_clutch_sim_corrected
# uses F = (k_sub I + k_link L) x (SIGN = +1). Bound ligands have a known x_i (moved with actin each step),
# unbound ones have F_i = 0; the nl x nl system is solved for the forces of the bound ligands and the
# positions of the unbound ones (Schur complement on the unbound block).
# k_sub follows from E: E -> k_net = c E a (adhesion radius a, ksub_factor c), and k_net = k_sub g(r, nl)
# from the printed iteration for k_net with r = k_link/k_sub (model knet_iteration), so k_sub = c E a / g.
#
# One time step dt:
#  1. each unbound ligand binds with probability 1 - exp(-kont dint dt) (it binds at its current position);
#  2. each bound clutch unbinds with probability 1 - exp(-koff(|F_i|) dt), koff = scale (a e^{bF} + c e^{dF});
#  3. actin moves rearward at v = vu (1 - F_tot / (nm Fm)) (not below 0), the bound ligands move by v dt,
#     the system is solved; any bound clutch whose force first exceeds F_threshold during its binding
#     triggers a reinforcement event: dint += dadd, capped at dint_max (dint never decreases).
# Outputs: time averages over the run of F_tot / (pi a^2), of v, and of dint x (fraction of ligands bound).
# Disorder (setting disorder=True): each link gets its own k_link = k_sub X, X ~ Poisson(r) (the mode of a
# Poisson(r) is at r for integer r, with r-1), redrawn per run; k_sub from k_net with the mean r.
import importlib.util
import math
from pathlib import Path

import numpy as np
from scipy.linalg import solve_banded

SIGN = -1.0   # the printed force equation

_KP = Path(__file__).resolve().parent.parent / "knet_iteration" / "model.py"
_spec = importlib.util.spec_from_file_location("oria2017_knet_iteration", _KP)
_knet = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_knet)


def koff_of(f, p):
    """Catch bond (sum of two exponentials) plus the added low-force term g exp(-h f), times the scale."""
    f = np.abs(f)
    k = p["koff_a"] * np.exp(p["koff_b"] * f) + p["koff_c"] * np.exp(np.minimum(p["koff_d"] * f, 700.0))
    if p["koff_g"] > 0:
        h = -math.log(0.1 / p["koff_g"]) / p["koff_fend"]
        k = k + p["koff_g"] * np.exp(-h * f)
    return p["koff_scale"] * k


class Network:
    """F = (k_sub I + s Lap(k_link)) x on a chain; solve for the unbound positions given the bound ones."""

    def __init__(self, ksub, klinks, sign):
        self.n = len(klinks) + 1
        self.ksub = ksub
        self.kl = np.asarray(klinks, dtype=float)       # link i joins ligand i and i+1
        deg = np.zeros(self.n)
        deg[:-1] += self.kl
        deg[1:] += self.kl
        self.diag = ksub + sign * deg
        self.off = -sign * self.kl                       # K[i, i+1] = K[i+1, i]
        self.sign = sign

    def kx(self, x):
        y = self.diag * x
        y[:-1] += self.off * x[1:]
        y[1:] += self.off * x[:-1]
        return y

    def relax(self, x, bound):
        """Positions of the unbound ligands with zero force, given the bound ones (x is changed in place)."""
        U = np.flatnonzero(~bound)
        if U.size == 0:
            return x
        xb = np.where(bound, x, 0.0)
        rhs = -self.kx(xb)[U]          # K_UB x_B
        nu = U.size
        ab = np.zeros((3, nu))
        ab[1] = self.diag[U]
        if nu > 1:
            adj = (U[1:] - U[:-1]) == 1
            o = np.where(adj, self.off[U[:-1]], 0.0)
            ab[0, 1:] = o
            ab[2, :-1] = o
        try:
            xu = solve_banded((1, 1), ab, rhs, check_finite=False)
        except (np.linalg.LinAlgError, ValueError):
            xu = np.full(nu, np.nan)
        x[U] = xu
        return x


def simulate(p, s, sign=None):
    sign = SIGN if sign is None else sign
    rng = np.random.default_rng(int(s.get("seed", 1)))
    dt = float(s["dt"])
    n_steps = int(round(float(s["t_total"]) / dt))
    nl = int(round(p["nl"]))
    r = p["klink_ksub"]
    g = _knet.ratio(r, nl)                                 # k_net / k_sub
    knet = p["ksub_factor"] * p["E"] * 1e-3 * p["a"]       # kPa * nm = 1e-3 pN/nm
    ksub = knet / g
    if s.get("disorder", False):
        klinks = ksub * rng.poisson(r, nl - 1).astype(float)
    else:
        klinks = np.full(nl - 1, ksub * r)
    net = Network(ksub, klinks, sign)
    Fstall = p["nm"] * p["Fm"]
    vu = p["vu"]
    dint = p["dint"]
    dmax = p["dint_max"]
    Fthr = p["F_threshold"]
    kont = p["kont"]

    x = np.zeros(nl)
    bound = np.zeros(nl, dtype=bool)
    reinforced = np.zeros(nl, dtype=bool)   # this binding has already triggered recruitment
    F = np.zeros(nl)                          # forces on the ligands (zero on unbound ones)
    step_u = None                             # dx per unit actin displacement, for the current bound set
    Ftot = 0.0
    sumF = sumV = sumA = 0.0
    for _ in range(n_steps):
        changed = False
        # 1. binding
        nu = nl - int(bound.sum())
        if nu:
            pb = 1.0 - math.exp(-kont * dint * dt)
            newb = (~bound) & (rng.random(nl) < pb)
            if newb.any():
                bound |= newb
                reinforced[newb] = False
                changed = True
        # 2. unbinding (force from the previous step)
        if bound.any():
            pu = 1.0 - np.exp(-koff_of(F, p) * dt)
            off = bound & (rng.random(nl) < pu)
            if off.any():
                bound &= ~off
                changed = True
        # 3. actin moves, force balance
        v = vu * max(0.0, 1.0 - Ftot / Fstall)
        if changed:
            if bound.any():
                one = bound.astype(float)
                u = net.relax(one.copy(), bound)      # displacement pattern for a unit move of the bound set
                step_u = u
                net.relax(x, bound)                    # unbound ligands relax to zero force
            else:
                step_u = None
                x[:] = 0.0
        if step_u is not None:
            x += v * dt * step_u
            F = np.where(bound, net.kx(x), 0.0)
            Ftot = float(F.sum())
            if not math.isfinite(Ftot):
                return {"traction": float("nan"), "actin_flow": float("nan"), "adhesion": float("nan")}
            hit = bound & ~reinforced & (np.abs(F) > Fthr)
            if hit.any():
                reinforced |= hit
                dint = min(dmax, dint + p["dadd"] * int(hit.sum()))
        else:
            F[:] = 0.0
            Ftot = 0.0
        sumF += Ftot
        sumV += v
        sumA += dint * bound.sum() / nl
    traction = (sumF / n_steps) / (math.pi * p["a"] ** 2) * 1e6   # pN/nm^2 -> Pa
    return {"traction": traction, "actin_flow": sumV / n_steps, "adhesion": sumA / n_steps}


def run(inputs, settings):
    return simulate(dict(inputs), settings)
