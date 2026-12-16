# Equilibrium of the Fig. 7 model (Table I constants): four independent subunits R1 - R2 - A, the
# all-A configuration is the open state O, stabilized by theta (its first closing is 4 delta/theta
# while opening stays gamma), and O <-> Cf. Mean equivalent charge, relative to a holding and a
# normalizing voltage.
import math


def _states(p, V):
    VT = p["VT"]
    a = p["alpha0"] * math.exp(p["za"] * V / VT)
    b = p["beta0"] * math.exp(-p["zb"] * V / VT)
    g = p["gamma0"] * math.exp(p["zg"] * V / VT)
    d = p["delta0"] * math.exp(-p["zd"] * V / VT)
    K1, K2 = a / b, g / d
    q2 = p["za"] + p["zb"]
    qA = q2 + p["zg"] + p["zd"]
    out = []  # (weight, charge, is_open)
    for nA in range(5):
        for n2 in range(5 - nA):
            n1 = 4 - nA - n2
            mult = math.factorial(4) / (math.factorial(n1) * math.factorial(n2) * math.factorial(nA))
            w = mult * K1 ** (n2 + nA) * K2 ** nA
            q = n2 * q2 + nA * qA
            if nA == 4:
                w *= p["theta"]
                kCfO = p["kCfO0"] * math.exp(p["zCfO"] * V / VT)
                out.append((w, q, True))
                out.append((w * p["kOCf"] / kCfO, q - p["zCfO"], False))
            else:
                out.append((w, q, False))
    return out


def mean_charge(p, V):
    s = _states(p, V)
    return sum(w * q for w, q, _ in s) / sum(w for w, _, _ in s)


def po(p, V):
    s = _states(p, V)
    return sum(w for w, _, o in s if o) / sum(w for w, _, _ in s)


def run(inputs, settings):
    qh = mean_charge(inputs, inputs["V_hold"])
    qn = mean_charge(inputs, inputs["V_norm"])
    return {"Q": (mean_charge(inputs, inputs["V"]) - qh) / (qn - qh)}
