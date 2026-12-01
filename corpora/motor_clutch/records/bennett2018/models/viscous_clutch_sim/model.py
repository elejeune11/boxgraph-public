# Stochastic molecular clutch on a purely viscous substrate (SI p. 2, Table S1), made runnable by the
# reader. Our code; the paper's MATLAB code is deposited elsewhere and was not read.
#
# Port units: mu N s/m, forces pN, speeds nm/s, densities 1/um^2, kont um^2/s, catch-bond coefficients
# 1/s and 1/pN.
#
# What the paper states (SI p. 2): the total force on the substrate is
#     Fsub = vu / (1/(neng mu) + vu/(nm Fm)),
# from v = vu (1 - Fsub/(nm Fm)) and Fsub = neng v mu; Fsub is shared evenly among the engaged clutches;
# clutch elasticity is neglected. Table S1 gives nm, nl, Fm, vu, dint, dintmax, kont, the koff scaling,
# Fthreshold and dadd.
# What the reader adds (the rest of "our previously described model", ref. 16): kon = kont dint per free
# ligand; koff(f) = scale (a exp(b f) + c exp(d f)) (the fibronectin-a5b1 catch bond of Kong et al. 2009);
# reinforcement: whenever the force per engaged clutch is at or above Fthreshold, every engaged clutch
# that has not yet reinforced does so, dint += dadd (at most dintmax); an engaged clutch that unbinds
# without having reinforced takes dadd away again (dint never below its initial value).
#
# Because the clutches carry no elasticity, the force per clutch f = Fsub/neng depends only on neng, so
# the model is a birth-death process in neng. It is simulated exactly (Gillespie), with no time step.
# Outputs are time averages over t_total of the actin speed v and of dint.
import math
import random


def _koff(f, p):
    return p["koff_scale"] * (p["koff_a"] * math.exp(p["koff_b"] * f) + p["koff_c"] * math.exp(p["koff_d"] * f))


def simulate(p, s):
    rng = random.Random(int(s.get("seed", 1) or 1))
    t_total = float(s["t_total"])
    nl = int(round(p["nl"]))
    stall = p["nm"] * p["Fm"]                  # pN
    vu = p["vu"]                               # nm/s
    a = vu * p["mu"] * 1e3                     # vu mu in pN: nm/s * N s/m = 1e-9 N = 1e3 pN
    d0 = p["dint"]
    dmax = p["dintmax"]
    dint = d0
    n = 0          # engaged clutches
    r = 0          # of which reinforced
    t = 0.0
    sum_v = sum_d = 0.0

    def force(n):
        return a / (1.0 + n * a / stall) if n else 0.0

    def speed(n):
        return vu / (1.0 + n * a / stall)

    while t < t_total:
        f = force(n)
        if n and f >= p["Fthr"] and r < n:
            dint = min(dmax, dint + p["dadd"] * (n - r))
            r = n
        kb = (nl - n) * p["kont"] * dint
        ku = n * _koff(f, p) if n else 0.0
        ktot = kb + ku
        dwell = rng.expovariate(ktot) if ktot > 0 else t_total - t
        dwell = min(dwell, t_total - t)
        sum_v += speed(n) * dwell
        sum_d += dint * dwell
        t += dwell
        if t >= t_total:
            break
        if rng.random() * ktot < kb:
            n += 1
        else:
            if rng.random() * n < r:
                r -= 1
            else:
                dint = max(d0, dint - p["dadd"])
            n -= 1
    return {"actin_flow": sum_v / t_total, "dint_mean": sum_d / t_total}


def run(inputs, settings):
    return simulate(dict(inputs), settings)
