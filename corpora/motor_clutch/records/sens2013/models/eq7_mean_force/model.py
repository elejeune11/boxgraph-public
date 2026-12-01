import math

from scipy.integrate import solve_ivp


def run(inputs, settings):
    """Eq. 7 in reduced form. With phi = F/(N f*), tau = koff0 t and v_beta = koff0 f*/k_b:
        dphi/dtau = kappa (v0/v_beta - r log r),  dn/dtau = r_on - (r_on + r) n,
    and F = N f* n (v/v_beta)/r = N f* n log r gives log r = phi/n.
    Start unloaded (phi = 0, n at its zero-force value r_on/(r_on + 1), as Fig. 3c starts at F = 0);
    the third state integrates phi, so that its mean over [t_avg_from, t_max] is exact for the
    computed trajectory (the window spans many stick-slip periods)."""
    v0t, kappa, ron = inputs["v0t"], inputs["kappa"], inputs["ron"]
    t_max = settings.get("t_max", 300.0)
    t_a = settings.get("t_avg_from", 100.0)

    def rhs(t, y):
        phi, n, _ = y
        n = max(n, 1e-300)
        L = min(phi / n, 700.0)
        r = math.exp(L)
        return [kappa * (v0t - r * L), ron - (ron + r) * n, phi]

    y0 = [0.0, ron / (ron + 1.0), 0.0]
    sol = solve_ivp(rhs, (0.0, t_max), y0, method="LSODA", t_eval=[t_a, t_max],
                    rtol=settings.get("rtol", 1e-9), atol=settings.get("atol", 1e-11))
    if not sol.success:
        raise RuntimeError(sol.message)
    I_a, I_b = sol.y[2][0], sol.y[2][1]
    return {"Fbar": float((I_b - I_a) / (t_max - t_a))}
