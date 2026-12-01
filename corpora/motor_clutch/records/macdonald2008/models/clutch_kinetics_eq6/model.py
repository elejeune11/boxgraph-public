# Dimensionless actin-connector-integrin kinetics, Eq. 6, with the Bell off-rates of
# Eq. 2 (through the kappa groups), force-induced reinforcement Eq. 3 (through Theta_f)
# and the PAK-paxillin force feedback Eq. 5. Integrated to tau_end from the printed
# initial conditions; the state at tau_end is taken as the steady state, as the paper does.
import math

from scipy.integrate import solve_ivp


def _force(F0, f1, AT, L):
    # Eq. 5: F = F0 [1 - f1([ACB]+[AC*B]) / (1 + f1([ACB]+[AC*B]))], [ACB] = ACB' [A]T
    s = f1 * AT * L
    return F0 * (1.0 - s / (1.0 + s))


def solve(inputs, settings, B0=None, corrected_turnover=False):
    tAC = inputs["theta_AC"]
    tact = inputs["theta_actin"]
    tCB = inputs["theta_CB"]
    tbase = inputs["theta_base"]
    ka0 = inputs["kappa_actin0"]
    kCB = inputs["kappa_CB"]
    kb0 = inputs["kappa_base0"]
    sTf = inputs["sigma_theta_f"]
    sigma = inputs["sigma"]
    F0 = inputs["F0"]
    f1 = inputs["f1"]
    n = inputs["n"]
    gamma_m = inputs["gamma"] * 1e-9  # nm -> m
    kT = inputs["kT"]  # J
    AT = inputs["AT"]

    def rhs(t, y):
        A, B, C, AC, CB, ACB, X = y
        F = _force(F0, f1, AT, ACB + X)
        x = gamma_m * F / kT
        e = math.exp(x)
        ka = ka0 * e  # kappa_actin = k0_offactin/k_offAC exp(gamma F/kbT)
        kb = kb0 * e  # kappa_base
        k2A = sigma * ka  # kappa_2A = sigma k0_offactin/k_offAC exp(gamma F/kbT)
        k2B = sigma * kb  # kappa_2B
        Tf = sTf * ACB * x**n  # Theta_f = sigma_Theta_f [ACB'] (gamma F/kbT)^n
        return [
            AC - tAC * A * C + ka * ACB - tact * CB * A + k2A * X,
            kCB * CB - tCB * C * B + kb * ACB - tbase * B * AC + k2B * X,
            AC - tAC * A * C + kCB * CB - tCB * C * B,
            tAC * A * C - AC - tbase * AC * B + kb * ACB + k2B * X,
            tCB * C * B - kCB * CB + ka * ACB - tact * CB * A + k2A * X,
            tbase * AC * B - kb * ACB + tact * CB * A - ka * ACB - Tf * ACB,
            Tf * ACB - k2A * X - k2B * X,
        ]

    y0 = [inputs["A0"], inputs["B0"] if B0 is None else B0, inputs["C0"], 0.0, 0.0, 0.0, 0.0]
    sol = solve_ivp(
        rhs,
        (0.0, float(settings["tau_end"])),
        y0,
        method="LSODA",
        rtol=float(settings["rtol"]),
        atol=float(settings["atol"]),
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    A, B, C, AC, CB, ACB, X = (float(v) for v in sol.y[:, -1])
    L = ACB + X
    return {
        "AC_frac": AC / (C + AC + CB + ACB + X),
        "L": L,
        # p. 11 as printed: (Theta_base[AC'][B'] + Theta_actin[CB'][B']) / ([ACB'] + [AC*B']);
        # the corrected variant uses [CB'][A'], the CB + A -> ACB formation term of Eq. 6
        "turnover": (tbase * AC * B + tact * CB * (A if corrected_turnover else B)) / L,
        "F": _force(F0, f1, AT, L),
    }


def run(inputs, settings):
    return solve(inputs, settings)
