# The FitzHugh-Nagumo model of Eq. 11 (p. 79) under a train of pulses (Fig. 16C):
#   dV/dt = -V (V - 1)(V - a) - W - I_stim,   dW/dt = c (V - b W)
# A pulse that excites is a negative I_stim here; the port I is its printed amplitude (question q_stim_sign).
# Starts at the resting state V = W = 0. An action potential is an upward crossing of V = `level`, re-armed below `rearm`.
# Runge-Kutta with step dt.
def run(inputs, settings):
    a, b, c = inputs["a"], inputs["b"], inputs["c"]
    V = W = 0.0
    n, up, tops = 0, False, []
    f = lambda V, W, I: (-V * (V - 1) * (V - a) - W + I, c * (V - b * W))
    for _ in range(int(settings["n_pulses"])):
        t = 0.0                       # since this pulse
        tops.append(-1e9)             # highest V in the first settings.window of the interval
        for span, I in ((inputs["dur"], inputs["I"]), (inputs["interval"] - inputs["dur"], 0.0)):
            m = max(1, int(round(span / settings["dt"])))
            h = span / m
            for _ in range(m):
                k1 = f(V, W, I)
                k2 = f(V + h / 2 * k1[0], W + h / 2 * k1[1], I)
                k3 = f(V + h / 2 * k2[0], W + h / 2 * k2[1], I)
                k4 = f(V + h * k3[0], W + h * k3[1], I)
                V += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
                W += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
                t += h
                if t <= settings["window"] * inputs["interval"]:
                    tops[-1] = max(tops[-1], V)
                if not up and V >= settings["level"]:
                    n, up = n + 1, True
                elif up and V < settings["rearm"]:
                    up = False
    return {"n_spikes": float(n), "heights": {"x": [float(i + 1) for i in range(len(tops))], "y": [v / tops[0] for v in tops]}}
