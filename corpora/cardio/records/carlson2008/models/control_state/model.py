# Control state of one arteriolar segment (large or small arteriole), as the paper defines it:
# input arterial pressure P_art, control pressure drops across the upstream artery, large and
# small arterioles; the segment's pressure is its midpoint pressure; activation A_c (0.5);
# wall shear stress tau_c (55 dyn/cm^2). The diameter solves Laplace T = P D/2 = Tpass + A Tmax_act
# (Eqs. 1-3). With Stone = 0 at A = 0.5 (Eq. 4), Eq. 7 fixes the control metabolic term:
#   Cmeta S_CR = Cmyo T - Cshear tau + C''tone - Stone_c,  Stone_c = ln(A_c/(1 - A_c)).
# Units: pressures mmHg, D and D0 um, tensions dyn/cm, tau dyn/cm^2.
import math

MMHG = 1333.224


def _f(D, P, A, p):
    x = D / p["D0"]
    tp = p["Cpass"] * math.exp(min(p["Cpass1"] * (x - 1.0), 60.0))
    tm = p["Cact"] * math.exp(-(((x - p["Cact1"]) / p["Cact2"]) ** 2))
    return P * MMHG * D * 1e-4 / 2.0 - tp - A * tm


def stable_diameter(P, A, p):
    """The smallest stable equilibrium (f changes from + to - with increasing D)."""
    n = 6000
    grid = [p["D0"] * (0.01 + 3.0 * i / n) for i in range(n + 1)]
    vals = [_f(D, P, A, p) for D in grid]
    for i in range(n):
        if vals[i] > 0 >= vals[i + 1]:
            a, b = grid[i], grid[i + 1]
            for _ in range(80):
                mid = 0.5 * (a + b)
                if _f(mid, P, A, p) > 0:
                    a = mid
                else:
                    b = mid
            return 0.5 * (a + b)
    raise ValueError("no stable equilibrium diameter")


def run(inputs, settings):
    p = inputs
    seg = (settings or {}).get("segment", "LA")
    if seg == "LA":
        P = p["P_art"] - p["dP_art"] - p["dP_LA"] / 2.0
    elif seg == "SA":
        P = p["P_art"] - p["dP_art"] - p["dP_LA"] - p["dP_SA"] / 2.0
    else:
        raise ValueError("segment must be LA or SA")
    A = p["A_c"]
    D = stable_diameter(P, A, p)
    T = P * MMHG * D * 1e-4 / 2.0
    myo = p["Cmyo"] * T
    shear = p["Cshear"] * p["tau_c"]
    meta = myo - shear + p["Ctone2"] - math.log(A / (1.0 - A))
    return {"D": D, "A": A, "myo_term": myo, "shear_term": shear, "meta_term": meta}
