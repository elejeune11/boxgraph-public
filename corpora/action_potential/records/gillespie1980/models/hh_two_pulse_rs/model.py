# The two-pulse programme of hh_two_pulse with a resistance Rs in series with the membrane: the membrane is at
#   V = V_command - I_Na Rs,   I_Na = gbar_Na m^3 h (V - V_Na),
# so V = (V_command + g Rs V_Na)/(1 + g Rs) with g = gbar_Na m^3 h (only the sodium current flows through Rs;
# no capacity or leakage current: the paper does not say how it was done, see q_rs_circuit).
# m and h (1952 rates, v = V - E0) are integrated with the classical fourth-order Runge-Kutta method at a
# fixed step dt; the paper used Gill's variant of it. Peak refined by a parabola through three samples.
import math


def _lin(x):
    return 1 - x / 2 if abs(x) < 1e-9 else x / math.expm1(x)


def run(inputs, settings):
    p = inputs
    x = (p["T"] - p["T_ref"]) / 10
    phi_m, phi_h = p["q10_m"] ** x, p["q10_h"] ** x / p["divisor"]
    gbar, V_Na, E0 = p["gbar_Na"], p["V_Na"], p["E0"]
    k = gbar * p["Rs"] * 1e-3  # mS/cm2 * ohm cm2 = 1e-3

    def rates(V):
        v = V - E0
        return (phi_m * _lin((25 - v) / 10), phi_m * 4 * math.exp(-v / 18),
                phi_h * 0.07 * math.exp(-v / 20), phi_h / (math.exp((30 - v) / 10) + 1))

    def membrane(Vc, m, h):
        q = k * m ** 3 * h
        return (Vc + q * V_Na) / (1 + q)

    def deriv(Vc, m, h):
        am, bm, ah, bh = rates(membrane(Vc, m, h))
        return am - (am + bm) * m, ah - (ah + bh) * h

    def step(Vc, m, h, d):
        a1, b1 = deriv(Vc, m, h)
        a2, b2 = deriv(Vc, m + d / 2 * a1, h + d / 2 * b1)
        a3, b3 = deriv(Vc, m + d / 2 * a2, h + d / 2 * b2)
        a4, b4 = deriv(Vc, m + d * a3, h + d * b3)
        return m + d / 6 * (a1 + 2 * a2 + 2 * a3 + a4), h + d / 6 * (b1 + 2 * b2 + 2 * b3 + b4)

    def inward(Vc, m, h):
        return -gbar * m ** 3 * h * (membrane(Vc, m, h) - V_Na) * 1e-3  # uA/cm2 -> mA/cm2

    # steady state at the holding potential, with the (minute) steady current's own drop across Rs
    m, h = 0.0, 1.0
    for _ in range(200):
        am, bm, ah, bh = rates(membrane(p["E_hold"], m, h))
        m, h = am / (am + bm), ah / (ah + bh)

    for V, t in ((p["V_cond"], p["dt_cond"]), (p["E_hold"], p["gap"])):
        n = int(math.ceil(t / settings["dt"] - 1e-9))
        for _ in range(n):
            m, h = step(V, m, h, t / n)

    n = int(round(settings["t_test"] / settings["dt"]))
    I = [inward(p["V_test"], m, h)]
    for _ in range(n):
        m, h = step(p["V_test"], m, h, settings["dt"])
        I.append(inward(p["V_test"], m, h))
    j = max(range(len(I)), key=I.__getitem__)
    peak = I[j]
    if 0 < j < len(I) - 1:
        a, b, c = I[j - 1], I[j], I[j + 1]
        if a - 2 * b + c < 0:
            peak = b - (a - c) ** 2 / (8 * (a - 2 * b + c))
    return {"I_peak": float(peak)}
