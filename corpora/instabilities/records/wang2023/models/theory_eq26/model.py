# Eq. (26) of the paper, solved for p(t) by discretization in time (implicit trapezoid for the
# time integral P(t) = int_0^t p dtau, one scalar root per step), then
#   t_c = time of the maximum of p (Eq. 28), lambda_c = 2 pi (2B/p(t_c))^(1/2) (Eq. 23),
#   lambda(t) = 2 pi (2B (t - t_c) / int_{t_c}^t p dtau)^(1/2) (Eq. 22).
# Everything is dimensionless (Eqs. 8-9); B = h^3 / (12 (1 - nu^2)) with E normalized to 1.
import math

from scipy.optimize import brentq


def bending(h, nu):
    return h ** 3 / (12.0 * (1.0 - nu ** 2))


def time_scale(h, nu, eta, V):
    return (16.0 * eta * bending(h, nu) / (3.0 * h ** 2 * V ** 2)) ** (1.0 / 3.0)


def solve_force(h, nu, K, eta, V, w0, t_end, dt):
    """Return lists t, p, P (P = int_0^t p) from Eq. (26) on a uniform grid up to t_end."""
    B = bending(h, nu)
    lnA = math.log(w0 ** 2 / (16.0 * B) * math.sqrt(eta / math.pi))
    n = int(math.ceil(t_end / dt))
    ts, ps, Ps = [0.0], [0.0], [0.0]
    for i in range(1, n + 1):
        t = min(i * dt, t_end)
        h_step = t - ts[-1]
        p_prev, P_prev = ps[-1], Ps[-1]

        def P_of(p):
            return P_prev + 0.5 * h_step * (p_prev + p)

        def g(p):
            # ln(Vt - p/h) - ln(A sqrt(P)/t exp((2/eta)(P^2/(4Bt) - Kt))): decreasing in p
            P = P_of(p)
            if P <= 0.0:
                return math.inf
            L = lnA + 0.5 * math.log(P) - math.log(t) + (2.0 / eta) * (P * P / (4.0 * B * t) - K * t)
            return math.log(V * t - p / h) - L

        hi = h * V * t * (1.0 - 1e-15)
        # lowest p that keeps P positive
        p_min = -p_prev - 2.0 * P_prev / h_step
        lo = max(p_min, -hi)
        while g(lo) == math.inf:
            lo += 1e-9 * (hi - lo)
        base = max(p_min, -hi)
        for _ in range(60):
            if g(lo) >= 0.0:
                break
            lo = base + (lo - base) * 1e-3
        if g(hi) >= 0.0:
            p = hi
        else:
            p = brentq(g, lo, hi, xtol=1e-22, rtol=1e-13, maxiter=500)
        ts.append(t)
        ps.append(p)
        Ps.append(P_of(p))
    return ts, ps, Ps


def critical(ts, ps):
    """Index-refined time and value of the maximum of p (parabola through the three top points)."""
    i = max(range(len(ps)), key=lambda k: ps[k])
    if 0 < i < len(ps) - 1:
        y0, y1, y2 = ps[i - 1], ps[i], ps[i + 1]
        den = y0 - 2 * y1 + y2
        if den < 0:
            d = 0.5 * (y0 - y2) / den
            d = max(-1.0, min(1.0, d))
            dt = ts[i + 1] - ts[i]
            return ts[i] + d * dt, y1 - 0.25 * (y0 - y2) * d, i
    return ts[i], ps[i], i


def run(inputs, settings):
    h, nu, K, eta, V, w0 = (inputs[k] for k in ("h", "nu", "K", "eta", "V", "w0"))
    # time step as a fraction of the time scale of Eq. (33), t_s = (16 eta B / (3 h^2 V^2))^(1/3)
    dt_rel = settings.get("dt_rel", 1e-3)
    B = bending(h, nu)
    t_s = time_scale(h, nu, eta, V)
    dt = dt_rel * t_s
    t_end = settings.get("t_end_rel", 1000.0) * t_s
    # integrate in pieces until the maximum of p is passed
    span = 10.0 * t_s
    while True:
        T = min(span, t_end)
        ts, ps, _ = solve_force(h, nu, K, eta, V, w0, T, dt)
        tc, pc, i = critical(ts, ps)
        if i < len(ps) - 1 - 5 or T >= t_end:
            break
        span *= 3.0
    lam_c = 2.0 * math.pi * math.sqrt(2.0 * B / pc)
    return {"tc": tc, "pc": pc, "lam_c": lam_c}
