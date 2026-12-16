# Lengthening elastica (Eq. 2) driven by resistive-force theory (Eqs. 3-5), as in Sec. III.
# Dimensionless throughout: lengths by the bending length l = (B/(zeta_par U))^(1/3) (Eq. 1),
# time by l/U, forces by B/l^2, so that B = zeta_par = U = 1 and zeta_perp = zeta_ratio.
#
# Unknowns along the arc length s in [0, L(t)], L = t:
#   theta (tangent angle), kappa = theta', m = kappa', C (axial compression), x, y.
# Force balance (Eq. 2) d/ds(B kappa' e_n + C e_s) = F, written in the e_s, e_n components:
#   C' = F_s + B m kappa,   B m' = F_n - C kappa.
# Fluid force (Eq. 3) F = -zeta_par v_s e_s - zeta_perp v_n e_n with v_s, v_n from Eqs. 4-5,
# the Eulerian time derivatives taken by backward Euler at fixed s (the paper's scheme).
# Boundary conditions: clamped base theta = x = y = 0 at s = 0; free tip kappa = C = 0 and
# shear kappa' = 0 at s = L (the paper prints kappa = C = 0; zero shear completes a free end).
# Before t0 the beam is straight (C = L - s). At t0 a uniform curvature kappa0 is imposed.
# Each step's spatial problem is solved with scipy's solve_bvp (collocation, adaptive mesh),
# standing for MATLAB's bvp4c with its default adaptive mesh.
import numpy as np
from scipy.integrate import solve_bvp


def _shape_from_theta(s, theta):
    ds = np.diff(s)
    c, sn = np.cos(theta), np.sin(theta)
    x = np.concatenate([[0.0], np.cumsum(0.5 * (c[1:] + c[:-1]) * ds)])
    y = np.concatenate([[0.0], np.cumsum(0.5 * (sn[1:] + sn[:-1]) * ds)])
    return x, y


def _old_position(s, s_old, x_old, y_old, th_old):
    """Position at the previous time at fixed s; beyond the old tip, continue straight along the old tip tangent."""
    L_old = s_old[-1]
    xo = np.interp(s, s_old, x_old)
    yo = np.interp(s, s_old, y_old)
    beyond = s > L_old
    if np.any(beyond):
        d = s[beyond] - L_old
        xo[beyond] = x_old[-1] + d * np.cos(th_old[-1])
        yo[beyond] = y_old[-1] + d * np.sin(th_old[-1])
    return xo, yo


def simulate(kappa0, zeta_ratio, dt, t0, t_max, tol, n_init):
    zr = zeta_ratio
    # state at t0: uniform curvature kappa0 on [0, t0]
    s = np.linspace(0.0, t0, n_init)
    theta = kappa0 * s
    x, y = _shape_from_theta(s, theta)
    Y = np.vstack([theta, np.full_like(s, kappa0), np.zeros_like(s), t0 - s, x, y])
    Y[1, -1] = kappa0  # the imposed shape; the first solve restores the free-end conditions
    times, forces, energies = [t0], [t0], [0.5 * kappa0**2 * t0]
    s_old, x_old, y_old, th_old = s, x, y, theta
    nsteps = int(round((t_max - t0) / dt))
    for k in range(1, nsteps + 1):
        t = t0 + k * dt
        L = t
        sg = np.concatenate([s_old * (L / s_old[-1])])
        # initial guess: previous solution stretched onto the new length
        guess = np.vstack([np.interp(sg * s_old[-1] / L, s_old, Y[i]) for i in range(6)])
        guess[3] = guess[3] + (L - s_old[-1]) * (1 - sg / L)

        def f(sv, Yv, so=s_old, xo_=x_old, yo_=y_old, tho=th_old):
            th, ka, m, C, xx, yy = Yv
            xo, yo = _old_position(sv, so, xo_, yo_, tho)
            xt = (xx - xo) / dt
            yt = (yy - yo) / dt
            ct, st = np.cos(th), np.sin(th)
            vs = xt * ct + yt * st + 1.0
            vn = -xt * st + yt * ct
            Fs = -vs
            Fn = -zr * vn
            return np.vstack([ka, m, Fn - C * ka, Fs + m * ka, ct, st])

        def bc(ya, yb):
            return np.array([ya[0], ya[4], ya[5], yb[1], yb[2], yb[3]])

        sol = solve_bvp(f, bc, sg, guess, tol=tol, max_nodes=20000)
        if not sol.success:
            sol = solve_bvp(f, bc, sg, guess, tol=tol * 10, max_nodes=50000)
            if not sol.success:
                raise RuntimeError(f"solve_bvp failed at t = {t:.3f}: {sol.message}")
        s_new = sol.x
        Y = sol.y
        times.append(t)
        forces.append(float(Y[3, 0]))
        energies.append(float(0.5 * np.trapezoid(Y[1] ** 2, s_new)))
        s_old, x_old, y_old, th_old = s_new, Y[4].copy(), Y[5].copy(), Y[0].copy()
    return np.array(times), np.array(forces), np.array(energies)


def run(inputs, settings):
    dt = float(settings.get("dt", 0.1))
    t0 = float(settings.get("t0", 1.0))
    t_max = float(settings.get("t_max", 20.0))
    tol = float(settings.get("tol", 1e-4))
    n_init = int(settings.get("n_init", 41))
    w0, w1 = settings.get("plateau_window", [13.0, 20.0])
    times, forces, energies = simulate(float(inputs["kappa0"]), float(inputs["zeta_ratio"]),
                                       dt, t0, t_max, tol, n_init)
    # add the straight phase before t0 (force = t, no bending energy)
    pre = np.arange(0.0, t0, dt)
    T = np.concatenate([pre, times])
    Fc = np.concatenate([pre, forces])
    i =int(np.argmax(Fc))
    # refine the peak by a parabola through the three samples around it
    tp, Fp = T[i], Fc[i]
    if 0 < i < len(T) - 1:
        f0, f1, f2 = Fc[i - 1], Fc[i], Fc[i + 1]
        den = f0 - 2 * f1 + f2
        if den < 0:
            d = 0.5 * (f0 - f2) / den
            tp = T[i] + d * dt
            Fp = f1 - 0.25 * (f0 - f2) * d
    win = (T >= w0) & (T <= w1)
    return {"F_peak": float(Fp), "t_peak": float(tp), "F_plateau": float(np.mean(Fc[win]))}
