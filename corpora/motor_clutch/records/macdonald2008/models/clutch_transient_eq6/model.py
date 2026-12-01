# The Eq. 6 kinetics of clutch_kinetics_eq6, integrated from the initial state to the time
# tau; returns every scaled species there (the transients of Fig. 2).
import math

from scipy.integrate import solve_ivp


def _force(F0, f1, AT, L):
    # Eq. 5, as in clutch_kinetics_eq6
    s = f1 * AT * L
    return F0 * (1.0 - s / (1.0 + s))


def run(inputs, settings):
    tAC, tact, tCB, tbase = inputs["theta_AC"], inputs["theta_actin"], inputs["theta_CB"], inputs["theta_base"]
    ka0, kCB, kb0 = inputs["kappa_actin0"], inputs["kappa_CB"], inputs["kappa_base0"]
    sTf, sigma = inputs["sigma_theta_f"], inputs["sigma"]
    F0, f1, n, AT = inputs["F0"], inputs["f1"], inputs["n"], inputs["AT"]
    gamma_m = inputs["gamma"] * 1e-9  # nm -> m
    kT = inputs["kT"]  # J

    def rhs(t, y):
        A, B, C, AC, CB, ACB, X = y
        x = gamma_m * _force(F0, f1, AT, ACB + X) / kT
        e = math.exp(x)
        ka, kb = ka0 * e, kb0 * e
        k2A, k2B = sigma * ka, sigma * kb
        Tf = sTf * ACB * x**n
        return [
            AC - tAC * A * C + ka * ACB - tact * CB * A + k2A * X,
            kCB * CB - tCB * C * B + kb * ACB - tbase * B * AC + k2B * X,
            AC - tAC * A * C + kCB * CB - tCB * C * B,
            tAC * A * C - AC - tbase * AC * B + kb * ACB + k2B * X,
            tCB * C * B - kCB * CB + ka * ACB - tact * CB * A + k2A * X,
            tbase * AC * B - kb * ACB + tact * CB * A - ka * ACB - Tf * ACB,
            Tf * ACB - k2A * X - k2B * X,
        ]

    y0 = [inputs["A0"], inputs["B0"], inputs["C0"], 0.0, 0.0, 0.0, 0.0]
    tau = float(inputs["tau"])
    sol = solve_ivp(rhs, (0.0, tau), y0, method="LSODA", rtol=float(settings["rtol"]), atol=float(settings["atol"]))
    if not sol.success:
        raise RuntimeError(sol.message)
    A, B, C, AC, CB, ACB, X = (float(v) for v in sol.y[:, -1])
    return {"A": A, "B": B, "C": C, "AC": AC, "CB": CB, "ACB": ACB, "ACsB": X}
