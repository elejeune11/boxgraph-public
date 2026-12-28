# Fig. 4 (p. 67): Ks from the current at the end of a step to V and the first tail current at Vh. The open channels are the same
# at both moments, so with the GHK equation, I = P V (Ki exp(V/kTq) - Ks)/(exp(V/kTq) - 1), their number and P cancel in the
# ratio of the two currents, which is linear in Ks. Any common unit of current does.
import math


def run(inputs, settings):
    k, Ki, Vh = inputs["kTq"], inputs["Ki"], inputs["Vh"]

    def terms(V):                     # G(V, Ks) = a - b Ks
        e = math.exp(V / k)
        return V * Ki * e / (e - 1), V / (e - 1)

    tail = dict(zip(inputs["I_tail"]["x"], inputs["I_tail"]["y"]))
    ah, bh = terms(Vh)
    xs, ys = [], []
    for V, end in zip(inputs["I_end"]["x"], inputs["I_end"]["y"]):
        if V in tail:
            a, b = terms(V)
            r = tail[V] / end
            xs.append(V)
            ys.append((ah - r * a) / (bh - r * b))
    return {"Ks": {"x": xs, "y": ys}}
