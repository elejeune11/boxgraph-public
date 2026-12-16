# Single cannulated vessel with myogenic and shear-dependent responses (Eqs. 1-4 and 6):
#   Ttotal = Tpass + A Tmax_act                                     (1)
#   Tpass = Cpass exp[C'pass (D/D0 - 1)]                            (2)
#   Tmax_act = Cact exp[-((D/D0 - C'act)/C''act)^2]                 (3)
#   A_total = 1/(1 + exp(-Stone))                                   (4)
#   Stone = Cmyo T - Cshear tau_wall + C'tone                       (6)
# with the wall tension from the law of Laplace, T = P D/2, and the wall shear stress of
# Poiseuille flow, tau = 32 mu Q/(pi D^3). The steady state is approached dynamically with
# time constants tau_d (diameter) and tau_a (activation), both 1 s in the paper, by raising
# the pressure in steps from p_start, each step starting from the previous steady state.
# Units: P mmHg, Q ul/min, mu poise, D and D0 um, tensions dyn/cm, Cmyo cm/dyn, Cshear cm^2/dyn.
import math

from scipy.integrate import solve_ivp

MMHG = 1333.224  # dyn/cm^2 per mmHg


def _tensions(D, p):
    x = D / p["D0"]
    tp = p["Cpass"] * math.exp(min(p["Cpass1"] * (x - 1.0), 60.0))
    tm = p["Cact"] * math.exp(-(((x - p["Cact1"]) / p["Cact2"]) ** 2))
    return tp, tm


def _stone(D, P, Q, p):
    Dcm = D * 1e-4
    T = P * MMHG * Dcm / 2.0
    tau = 32.0 * p["mu"] * Q / (math.pi * Dcm**3)
    return p["Cmyo"] * T - p["Cshear"] * tau + p["Ctone1"], T


def _settle(D, A, P, Q, p, s):
    def rhs(t, y):
        d, a = max(y[0], 1e-3), y[1]
        S, T = _stone(d, P, Q, p)
        tp, tm = _tensions(d, p)
        Atot = 1.0 / (1.0 + math.exp(-max(min(S, 50.0), -50.0)))
        return [p["D0"] / (s["tau_d"] * p["Cpass"]) * (T - tp - a * tm), (Atot - a) / s["tau_a"]]

    sol = solve_ivp(rhs, (0.0, s["t_settle"]), [D, A], method="LSODA", rtol=1e-9, atol=1e-10)
    return float(sol.y[0, -1]), float(sol.y[1, -1])


def run(inputs, settings):
    s = {"tau_d": 1.0, "tau_a": 1.0, "t_settle": 100.0, "p_start": 10.0, "dp": 5.0}
    s.update(settings or {})
    p = dict(inputs)
    Q = inputs["Q"] * 1e-3 / 60.0  # ul/min -> cm^3/s
    P_target = inputs["P"]
    P = s["p_start"]
    D, A = p["D0"], 0.0
    D, A = _settle(D, A, P, Q, p, s)
    step = s["dp"] if P_target >= P else -s["dp"]
    while abs(P_target - P) > 1e-12:
        P = P + step if abs(P_target - P) > abs(step) else P_target
        D, A = _settle(D, A, P, Q, p, s)
    return {"D": D, "A": A}
