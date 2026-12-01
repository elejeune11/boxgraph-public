"""Stochastic slider model (section 2), dimensionless: time 1/k-, length 1/r, force kappa/r.

Force balance (Eq. 1): F_D = xi v(t) + sum_i q_i x_i(t). Closed bonds are stretched at the
slider speed v; between events, with n closed bonds (p. 3),
    x_i(t + tau) = x_i(t) + [1 - exp(-n tau/xi)] [F_D - sum_j q_j x_j(t)]/n .
Open bonds close at rate k+* with x = 0; closed bonds rupture at rate exp(x_i) (Bell-Evans,
k- e^{r x}). With all bonds open the slider moves at v = F_D/xi.

Events are drawn exactly (a Gillespie scheme with time-dependent rates): with A = (F_D -
sum x)/n and lambda = n/xi, every closed bond's rate is exp(x_i0) exp(A(1 - e^{-lambda s})),
so the total hazard is H(tau) = S g(tau) + n_open k+* tau, S = sum exp(x_i0), and
    g(tau) = int_0^tau exp(A(1 - e^{-lambda s})) ds = e^A/lambda [E1(A e^{-lambda tau}) - E1(A)].
H is convex and increasing, so Newton's method from tau0 = E/H'(0) converges from above.
The event is a rupture with probability S e^{Delta}/(S e^{Delta} + n_open k+*), the bond
chosen in proportion to exp(x_i) at the event, otherwise a binding of a random open bond.

Time averages over t_max after a burn-in t_burn: <v> = displacement/time and, by Eq. 1,
<f> = F_D - xi <v> (the total elastic bond force). v_rel = <v>/(F_D/xi) is the mean speed
relative to free sliding.
"""
import math

import numpy as np
from scipy import special


def _g(tau, A, lam):
    lt = lam * tau
    if A <= 1e-12:
        return tau
    if lt < 1e-6:
        return tau * (1.0 + 0.5 * A * lt)
    w = A * math.exp(-lt)
    return math.exp(A) / lam * (float(special.exp1(w)) - float(special.exp1(A)))


def simulate(FD, kp, N, xi, t_max, t_burn, seed):
    rng = np.random.default_rng(seed)
    x = np.zeros(N)
    bound = np.zeros(N, dtype=bool)
    t, T, D = 0.0, 0.0, 0.0
    t_end = t_burn + t_max
    while t < t_end:
        n = int(bound.sum())
        nu = N - n
        E = -math.log(1.0 - rng.random())
        if n == 0:
            tau = E / (nu * kp)
            disp = FD / xi * tau
            delta = 0.0
            rupture = False
        else:
            xb = x[bound]
            A = (FD - float(xb.sum())) / n
            if A < 0.0:
                A = 0.0
            lam = n / xi
            S = float(np.exp(xb).sum())
            Rb = nu * kp
            tau = E / (S + Rb)
            for _ in range(100):
                H = S * _g(tau, A, lam) + Rb * tau - E
                dH = S * math.exp(A * (1.0 - math.exp(-lam * tau))) + Rb
                step = H / dH
                tau -= step
                if abs(step) <= 1e-13 * tau + 1e-300:
                    break
            delta = A * (1.0 - math.exp(-lam * tau))
            disp = delta
            Rr = S * math.exp(delta)
            rupture = rng.random() * (Rr + Rb) < Rr
        if t >= t_burn:
            T += tau
            D += disp
        t += tau
        if n > 0:
            x[bound] += delta
        if rupture:
            idx = np.nonzero(bound)[0]
            w = np.exp(x[idx] - x[idx].max())
            i = idx[int(np.searchsorted(np.cumsum(w), rng.random() * w.sum()))]
            bound[i] = False
            x[i] = 0.0
        else:
            idx = np.nonzero(~bound)[0]
            i = idx[int(rng.integers(len(idx)))]
            bound[i] = True
            x[i] = 0.0
    v = D / T
    return v, FD - xi * v


def run(inputs, settings):
    v, f = simulate(inputs["FD"], inputs["kp"], int(round(inputs["N"])), inputs["xi"],
                    float(settings["t_max"]), float(settings["t_burn"]), int(settings["seed"]))
    return {"v": v, "f_total": f, "v_rel": v / (inputs["FD"] / inputs["xi"])}
