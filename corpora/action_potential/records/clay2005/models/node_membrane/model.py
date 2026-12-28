# The human node of Ranvier of Schwarz et al. (1995) as Clay (2005) gives it, Eq. 12 (p. 84). pA, pF, mV, ms:
#   dV/dt = -(I_Na + I_Ks + I_L + I_stim)/C,  I_L = gL (V - EL),  I_Ks = gKs s (V - EL)
#   I_Na = m^3 h F P_Na (V/u) (Na_o - Na_i exp(V/u))/(1 - exp(V/u))
# with every constant of the rates of p. 84 an input: a = A (V + V0)/(1 - exp(-(V + V0)/S)) for s and m opening, and so on (rates). A depolarizing stimulus is a negative I_stim; the ports I1, I2 are amplitudes.
# Two pulses of duration dur are given to the resting node, one of each amplitude; `heights` are the peaks above rest
# by order, `trace1` the first response above rest. Runge-Kutta with step dt; the resting state by bisection.
import math


def r(x, k):
    """x/(1 - exp(-x/k))"""
    return k if abs(x) < 1e-9 else x / (1.0 - math.exp(-x / k))


def rates(p, V):
    """a_s, b_s, a_m, b_m, a_h, b_h. b_s, b_m and a_h are printed as A (V + V0)/(exp((V + V0)/S) - 1), which is A r(-(V + V0), S)."""
    up = lambda n: p[n + "_A"] * r(V + p[n + "_V"], p[n + "_S"])
    down = lambda n: p[n + "_A"] * r(-(V + p[n + "_V"]), p[n + "_S"])
    return (up("as"), down("bs"), up("am"), down("bm"), down("ah"),
            p["bh_A"] / (math.exp(-(V + p["bh_V"]) / p["bh_S"]) + 1.0))


def ion(p, V, s, m, h):
    v = V / p["u"]
    f = -1.0 if abs(v) < 1e-9 else v / (1.0 - math.exp(v))
    # C/mol cm^3/s mM = 1e-6 A = 1e6 pA
    na = m ** 3 * h * p["F"] * p["PNa"] * f * (p["Nao"] - p["Nai"] * math.exp(v)) * 1e6
    return na + p["gKs"] * s * (V - p["EL"]) + p["gL"] * (V - p["EL"])


def steady(p, V):
    a, b, c, d, e, g = rates(p, V)
    return a / (a + b), c / (c + d), e / (e + g)


def respond(p, V0, I, T, dt):
    y = [V0, *steady(p, V0)]

    def f(y, I):
        a, b, c, d, e, g = rates(p, y[0])
        return [(-ion(p, *y) + I) / p["C"], a - (a + b) * y[1], c - (c + d) * y[2], e - (e + g) * y[3]]

    ts, vs = [0.0], [V0]
    for t0, t1, I_ in ((0.0, p["dur"], I), (p["dur"], T, 0.0)):
        n = int(round((t1 - t0) / dt))
        h = (t1 - t0) / n
        for i in range(n):
            k1 = f(y, I_)
            k2 = f([u + h / 2 * v for u, v in zip(y, k1)], I_)
            k3 = f([u + h / 2 * v for u, v in zip(y, k2)], I_)
            k4 = f([u + h * v for u, v in zip(y, k3)], I_)
            y = [u + h / 6 * (a + 2 * b + 2 * c + d) for u, a, b, c, d in zip(y, k1, k2, k3, k4)]
            ts.append(t0 + (i + 1) * h)
            vs.append(y[0])
    return ts, vs


def run(inputs, settings):
    lo, hi = -96.0, -72.0
    for _ in range(70):
        m = 0.5 * (lo + hi)
        if ion(inputs, m, *steady(inputs, m)) < 0:
            lo = m
        else:
            hi = m
    V0 = 0.5 * (lo + hi)
    hs, first = [], None
    for I in (inputs["I1"], inputs["I2"]):
        ts, vs = respond(inputs, V0, I, settings["T"], settings["dt"])
        hs.append(max(vs) - V0)
        if first is None:
            n = lambda t: min(range(len(ts)), key=lambda i: abs(ts[i] - t))
            first = {"x": list(settings["t_out"]), "y": [vs[n(t)] - V0 for t in settings["t_out"]]}
    return {"V_rest": V0, "heights": {"x": [1.0, 2.0], "y": hs}, "trace1": first}
