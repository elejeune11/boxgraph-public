# The K+ concentration in the space at the end of a voltage-clamp step (Eq. 6, Fig. 4), for a step that moves the charge Q.
# The paper integrates each recorded current; only the outline of one of them is drawn large enough to read, so every
# step's current is Q times that outline, scaled to unit area (reconstructed). uptake = False leaves out the last term of Eq. 6
# (the straight line of Fig. 4). Runge-Kutta with step dt. Q in uC/cm^2, theta in nm, times in ms, concentrations in mM.
FARADAY = 96485.33212


def run(inputs, settings):
    x, y = inputs["shape"]["x"], inputs["shape"]["y"]
    T = inputs["dur"]
    if x[0] > 0:
        x, y = [0.0, *x], [0.0, *y]
    if x[-1] < T:
        x, y = [*x, T], [*y, y[-1] + (y[-1] - y[-2]) * (T - x[-1]) / (x[-1] - x[-2])]
    area = sum(0.5 * (y[i] + y[i + 1]) * (x[i + 1] - x[i]) for i in range(len(x) - 1))

    def cur(t):                       # uC/cm^2/ms
        for i in range(len(x) - 1):
            if t <= x[i + 1]:
                return inputs["Q"] / area * (y[i] + (y[i + 1] - y[i]) * (t - x[i]) / (x[i + 1] - x[i]))
        return inputs["Q"] / area * y[-1]

    def f(t, K):
        d = K - inputs["Ko"]
        up = d / (inputs["tau2"] * (1 + d / inputs["Kd"]) ** 3) if settings["uptake"] else 0.0
        # uC/cm^2/ms over nm and C/mol: 1e-6 / (1e-7 F) mol/cm^3/ms = 10/F mol/cm^3/ms = 1e7/F mM/ms
        return cur(t) * 1e7 / (inputs["theta"] * FARADAY) - d / inputs["tau1"] - up

    n = int(round(T / settings["dt"]))
    h, K = T / n, inputs["Ko"]
    for i in range(n):
        t = i * h
        a = f(t, K)
        b = f(t + h / 2, K + h / 2 * a)
        c = f(t + h / 2, K + h / 2 * b)
        K += h / 6 * (a + 2 * b + 2 * c + f(t + h, K + h * c))
    return {"Ks": K}
