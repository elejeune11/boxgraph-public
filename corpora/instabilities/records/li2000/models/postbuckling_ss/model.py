# Thermal post-buckling of an extensible rod with axially immovable ends (Li & Cheng 2000).
# Dimensionless governing equations as printed, Eqs. (8)-(12):
#   dS/dxi = R, dU/dxi = R cos(theta) - 1, dW/dxi = R sin(theta), dtheta/dxi = R (m - p W),
#   R = (-p cos(theta) + tau)/lambda^2 + 1,
#   S(0) = U(0) = W(0) = 0, theta(0) = beta;  U(1/2) = 0, theta(1/2) = 0.
# Simply supported: m = 0, beta given; clamped: beta = 0, m given. The unknown pair is found by
# shooting (Newton on the two end conditions at xi = 1/2), with continuation in the control
# parameter from the buckling point, as the paper describes (Section 3).
# This file is also the solver the other models of this record load (built_from).
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root


def _rhs(lam, tau, p, m):
    lam2 = lam * lam

    def f(xi, y):
        S, U, W, th = y
        R = (-p * math.cos(th) + tau) / lam2 + 1.0
        return [R, R * math.cos(th) - 1.0, R * math.sin(th), R * (m - p * W)]

    return f


def integrate(lam, tau, p, m, beta, rtol, dense=False):
    sol = solve_ivp(_rhs(lam, tau, p, m), (0.0, 0.5), [0.0, 0.0, 0.0, beta],
                    method="DOP853", rtol=rtol, atol=rtol * 1e-3, dense_output=dense)
    return sol


def _state(mode, lam, control, unk, rtol, dense=False):
    """mode: ss_beta, cl_m, ss_tau, cl_tau. unk: the two shooting unknowns."""
    if mode == "ss_beta":
        tau, p, m, beta = unk[0], unk[1], 0.0, control
    elif mode == "cl_m":
        tau, p, m, beta = unk[0], unk[1], control, 0.0
    elif mode == "ss_tau":
        tau, p, m, beta = control, unk[1], 0.0, unk[0]
    elif mode == "cl_tau":
        tau, p, m, beta = control, unk[1], unk[0], 0.0
    else:
        raise ValueError(mode)
    return tau, p, m, beta, integrate(lam, tau, p, m, beta, rtol, dense)


def _residual(mode, lam, control, rtol, amp):
    # the end conditions scaled to order one: U(1/2) ~ theta^2 and is lambda^2 times less
    # sensitive to tau than theta(1/2) is to p
    def g(unk):
        *_, sol = _state(mode, lam, control, unk, rtol)
        return [sol.y[1, -1] * lam * lam / amp ** 2, sol.y[3, -1] / amp]

    return g


def solve(mode, lam, control, rtol=1e-10, n_cont=10):
    """Solve the boundary value problem. control: beta in rad (ss_beta), m (cl_m) or tau (ss_tau,
    cl_tau). Returns tau, p, m, beta, f = W(1/2), delta = 2 S(1/2) - 1 and the dense solution."""
    clamped = mode.startswith("cl")
    pcr = (4.0 if clamped else 1.0) * math.pi ** 2  # linear buckling load, start of the branch
    # small-amplitude branch: theta ~ beta cos(2 pi xi) (ss) or (2 pi m/p) sin(2 pi xi) (cl);
    # compatibility of the axial stretch gives tau - p = lambda^2 <theta^2>/2
    def guess_from_amp(a):  # a = beta (ss) or m (cl)
        if clamped:
            return pcr + lam ** 2 * a ** 2 * math.pi ** 2 / pcr ** 2, pcr
        return pcr + lam ** 2 * a ** 2 / 4.0, pcr

    def amp_from_tau(tau):
        d = max(tau - pcr, 1e-9)
        if clamped:
            return pcr * math.sqrt(d) / (lam * math.pi)
        return 2.0 * math.sqrt(d) / lam

    if mode in ("ss_beta", "cl_m"):
        steps = [control * (k + 1) / n_cont for k in range(n_cont)]
        unk = np.array(guess_from_amp(steps[0]))
        prev = None
        for c in steps:
            if prev is not None and len(prev) == 2:
                unk = 2 * prev[1] - prev[0]  # linear extrapolation along the branch
            amp = c if mode == "ss_beta" else 2 * math.pi * c / pcr
            r = root(_residual(mode, lam, c, rtol, amp), unk, method="hybr", options={"xtol": 1e-11})
            if max(abs(v) for v in r.fun) > 1e-6:  # hybr may stop at the noise floor
                raise RuntimeError(f"shooting failed at control={c}: {r.message}")
            prev = [prev[-1], r.x] if prev else [r.x]
            unk = r.x
    else:
        if control <= pcr:
            raise ValueError("tau at or below the critical value: the rod is straight")
        # continuation in tau - tau_cr, geometric from a small fraction of it
        d_end = control - pcr
        steps = [pcr + d_end * (0.01 ** ((n_cont - 1 - k) / (n_cont - 1))) for k in range(n_cont)]
        unk = np.array([amp_from_tau(steps[0]), pcr])
        prev_tau = None
        for c in steps:
            if prev_tau is not None:
                scale = math.sqrt((c - pcr) / (prev_tau - pcr))
                unk = np.array([unk[0] * scale, unk[1]])
            amp = abs(unk[0]) if mode == "ss_tau" else 2 * math.pi * abs(unk[0]) / pcr
            r = root(_residual(mode, lam, c, rtol, amp), unk, method="hybr", options={"xtol": 1e-11})
            if max(abs(v) for v in r.fun) > 1e-6 or abs(r.x[0]) < 1e-9:
                raise RuntimeError(f"shooting failed at tau={c}: {r.message}")
            unk = r.x
            prev_tau = c
    tau, p, m, beta, sol = _state(mode, lam, control, unk, rtol, dense=True)
    return {"tau": tau, "p": p, "m": m, "beta": beta,
            "f": sol.y[2, -1], "delta": 2.0 * sol.y[0, -1] - 1.0, "sol": sol}


def run(inputs, settings):
    beta = math.radians(inputs["beta"])  # port in degrees, as the paper prints it
    r = solve("ss_beta", inputs["lam"], beta, rtol=settings.get("rtol", 1e-10),
              n_cont=int(settings.get("n_cont", 10)))
    return {"f": r["f"], "tau_ratio": r["tau"] / inputs["tau_cr"], "p_ratio": r["p"] / inputs["tau_cr"],
            "tau": r["tau"], "delta": r["delta"]}
